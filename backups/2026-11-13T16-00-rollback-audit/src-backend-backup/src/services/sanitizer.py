"""Input Sanitization & Moderation

Sanitizes user input for:
1. Prompt injection detection (via prompt_templates)
2. XSS/HTML stripping
3. Excessive length prevention
4. Special character normalization

Moderates KB entry content:
1. HTML stripping (admin-created content)
2. Content length validation
3. profanity/abuse detection (basic)
"""

from __future__ import annotations

import html
import logging
import re
from typing import Optional

logger = logging.getLogger(__name__)


# ─── User Input Sanitization ──────────────────────────────────────

# Max query lengths
MAX_QUERY_LENGTH = 2000
MIN_QUERY_LENGTH = 10  # Aligned with m014 CHECK constraint (diagnoses.query >= 10)

# Allowed characters in queries (Cyrillic, Latin, digits, punctuation, spaces)
_ALLOWED_REGEX = re.compile(r'^[\w\s\u0400-\u04FF\u0450-\u04ff\-\.\,\!\?\:\;\(\)\[\]\{\}]+$', re.UNICODE)


def sanitize_query(text: str) -> tuple[str, str | None]:
    """
    Sanitize a user query for diagnosis or search.

    Args:
        text: Raw user input

    Returns:
        (sanitized_text, error_message) — error is None if valid
    """
    if not text or not text.strip():
        return "", "Query cannot be empty"

    # Trim whitespace
    text = text.strip()

    # Check length
    if len(text) < MIN_QUERY_LENGTH:
        return "", f"Query too short (minimum {MIN_QUERY_LENGTH} characters)"
    if len(text) > MAX_QUERY_LENGTH:
        return "", f"Query too long (maximum {MAX_QUERY_LENGTH} characters)"

    # Check allowed characters
    if not _ALLOWED_REGEX.match(text):
        return "", "Query contains invalid characters"

    # Strip HTML entities
    text = html.unescape(text)

    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)

    return text, None


def is_safe_input(text: str) -> tuple[bool, str | None]:
    """
    Check if input is safe (no injection, XSS, etc.).

    Args:
        text: Raw input text

    Returns:
        (is_safe, error_message)
    """
    # Check prompt injection
    from src.services.prompt_templates import is_prompt_injected
    if is_prompt_injected(text):
        return False, "Input contains suspicious patterns"

    # Check for script tags (XSS)
    if re.search(r'<\s*script', text, re.IGNORECASE):
        return False, "Input contains forbidden content"

    # Check for data URIs
    if re.search(r'data:', text, re.IGNORECASE):
        return False, "Input contains forbidden content"

    return True, None


# ─── KB Entry Moderation ──────────────────────────────────────────

MAX_KB_TITLE_LENGTH = 500
MAX_KB_CONTENT_LENGTH = 50000
MIN_KB_CONTENT_LENGTH = 10

# Basic profanity/abuse patterns (expand as needed)
_ABUSE_PATTERNS = [
    re.compile(r'(?i)(fuck|shit|ass|bitch)', re.UNICODE),  # English profanity
    re.compile(r'(?i)(сука|мудак|пидор|ебанат)', re.UNICODE),  # Russian profanity
]


def moderate_kb_entry(
    title: str,
    content: str,
) -> tuple[str, str, tuple[bool, str | None]]:
    """
    Moderate a KB entry before creation/update.

    Args:
        title: Entry title
        content: Entry body content

    Returns:
        (sanitized_title, sanitized_content, (is_valid, error_message))
    """
    # Strip HTML from title
    title = html.unescape(title)
    title = re.sub(r'<[^>]+>', '', title).strip()

    # Strip HTML from content, keep paragraphs
    content = html.unescape(content)
    content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
    content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL | re.IGNORECASE)
    content = re.sub(r'<[^>]+>', '\n', content)  # Replace tags with newlines
    content = re.sub(r'\n{3,}', '\n\n', content)  # Normalize multiple newlines
    content = content.strip()

    # Validate title
    if not title or len(title) < 1:
        return title, content, (False, "Title cannot be empty")
    if len(title) > MAX_KB_TITLE_LENGTH:
        title = title[:MAX_KB_TITLE_LENGTH]

    # Validate content
    if not content or len(content) < MIN_KB_CONTENT_LENGTH:
        return title, content, (False, f"Content too short (minimum {MIN_KB_CONTENT_LENGTH} characters)")
    if len(content) > MAX_KB_CONTENT_LENGTH:
        content = content[:MAX_KB_CONTENT_LENGTH]

    # Check for abuse/profanity
    for pattern in _ABUSE_PATTERNS:
        if pattern.search(content):
            logger.warning("Abuse detected in KB entry: %d chars", len(content))
            return title, content, (False, "Content contains abusive language")

    return title, content, (True, None)


# ─── Token Counting (for cost estimation) ──────────────────────────

def estimate_token_count(text: str) -> int:
    """
    Rough token count estimate.

    GigaChat uses SentencePiece — average ~1.3 chars per token for Russian.
    This is a conservative estimate.

    Args:
        text: Input text

    Returns:
        Estimated token count
    """
    # Russian/Latin characters
    return max(1, int(len(text) / 1.5))
