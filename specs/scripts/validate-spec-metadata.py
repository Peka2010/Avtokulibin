#!/usr/bin/env python3
"""
Spec Metadata Validator — Open-Spec Framework

Validates that all spec.md files in the specs/ directory have valid
frontmatter metadata according to the open-spec.json schema.

Usage:
    python specs/scripts/validate-spec-metadata.py [specs_directory]

Defaults to specs/ in current working directory.

Exit codes:
    0 — All specs valid
    1 — Validation errors found
"""

import json
import sys
import yaml
from pathlib import Path
from typing import Any


REQUIRED_FIELDS = ["spec", "version", "status", "owner", "last_updated"]
VALID_STATUSES = {"draft", "review", "approved", "implemented", "deprecated"}


def load_open_spec_config(project_root: Path) -> dict:
    """Load open-spec.json configuration."""
    config_path = project_root / "open-spec.json"
    if not config_path.exists():
        print("⚠️  open-spec.json not found. Using default schema.")
        return {}
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_spec_file(spec_path: Path, config: dict) -> list[str]:
    """Validate a single spec file's frontmatter. Returns list of errors."""
    errors = []
    try:
        content = spec_path.read_text(encoding="utf-8")
    except Exception as e:
        return [f"{spec_path.name}: Cannot read file: {e}"]

    # Parse YAML frontmatter
    if not content.startswith("---"):
        errors.append(f"{spec_path.name}: Missing YAML frontmatter (must start with '---')")
        return errors

    try:
        yaml_content = content.split("---")[1]
        frontmatter = yaml.safe_load(yaml_content)
    except yaml.YAMLError as e:
        errors.append(f"{spec_path.name}: Invalid YAML frontmatter: {e}")
        return errors

    if not isinstance(frontmatter, dict):
        errors.append(f"{spec_path.name}: Frontmatter must be a YAML mapping")
        return errors

    # Check required fields
    config_schema = config.get("spec_structure", {}).get("frontmatter_required", {})
    # Handle case where frontmatter_required is boolean True (from open-spec.json)
    if config_schema is True:
        config_schema = {}
    required = config_schema.get("required_fields", REQUIRED_FIELDS) if isinstance(config_schema, dict) else REQUIRED_FIELDS
    for field in required:
        if field not in frontmatter:
            errors.append(f"{spec_path.name}: Missing required field '{field}'")

    # Validate status
    if "status" in frontmatter:
        if frontmatter["status"] not in VALID_STATUSES:
            errors.append(
                f"{spec_path.name}: Invalid status '{frontmatter['status']}' "
                f"(must be one of: {', '.join(sorted(VALID_STATUSES))})"
            )

    # Validate version format (semantic versioning)
    if "version" in frontmatter:
        version = frontmatter["version"]
        if not isinstance(version, str):
            errors.append(f"{spec_path.name}: version must be a string")
        elif not version.replace(".", "").replace("-", "").isdigit():
            errors.append(f"{spec_path.name}: Invalid version format '{version}' (expected semantic versioning)")

    # Validate scope (should be array of strings if present)
    if "scope" in frontmatter:
        if not isinstance(frontmatter["scope"], list):
            errors.append(f"{spec_path.name}: 'scope' must be an array of strings")
        else:
            for item in frontmatter["scope"]:
                if not isinstance(item, str):
                    errors.append(f"{spec_path.name}: 'scope' items must be strings")
                    break

    # Validate change_log (should be array of objects if present)
    if "change_log" in frontmatter:
        if not isinstance(frontmatter["change_log"], list):
            errors.append(f"{spec_path.name}: 'change_log' must be an array")
        else:
            for i, entry in enumerate(frontmatter["change_log"]):
                if not isinstance(entry, dict):
                    errors.append(f"{spec_path.name}: change_log[{i}] must be an object")
                    break
                if "date" not in entry:
                    errors.append(f"{spec_path.name}: change_log[{i}] missing 'date' field")
                if "version" not in entry:
                    errors.append(f"{spec_path.name}: change_log[{i}] missing 'version' field")
                if "description" not in entry:
                    errors.append(f"{spec_path.name}: change_log[{i}] missing 'description' field")

    return errors


def main():
    specs_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("specs")
    project_root = specs_dir.parent  # parent of specs/ is project root

    print("=" * 70)
    print("Open-Spec Framework — Metadata Validator")
    print("=" * 70)
    print(f"Specs directory: {specs_dir.absolute()}")
    print()

    config = load_open_spec_config(project_root)

    # Find all spec.md and .yaml files (excluding INDEX.md)
    spec_files = []
    for pattern in ["**/spec.md", "**/*.yaml", "**/*.yml"]:
        spec_files.extend(specs_dir.glob(pattern))

    # Remove INDEX.md files
    spec_files = [f for f in spec_files if f.name != "INDEX.md"]

    if not spec_files:
        print("❌ No spec files found.")
        sys.exit(1)

    print(f"Found {len(spec_files)} spec file(s)")
    print("-" * 70)

    total_errors = 0
    valid_specs = []
    invalid_specs = []

    for spec_file in sorted(spec_files):
        errors = validate_spec_file(spec_file, config)
        if errors:
            total_errors += len(errors)
            invalid_specs.append((spec_file, errors))
            for error in errors:
                print(f"  ❌ {error}")
        else:
            valid_specs.append(spec_file)
            print(f"  ✅ {spec_file.relative_to(specs_dir)}")

    print("-" * 70)
    print()

    # Summary
    print("Summary:")
    print(f"  Total specs: {len(spec_files)}")
    print(f"  Valid: {len(valid_specs)} ✅")
    print(f"  Invalid: {len(invalid_specs)} ❌")
    print(f"  Errors: {total_errors}")
    print()

    if invalid_specs:
        print("\nInvalid specs detail:")
        for spec_file, errors in invalid_specs:
            print(f"\n  {spec_file.relative_to(specs_dir)}:")
            for error in errors:
                print(f"    - {error}")

    sys.exit(1 if total_errors > 0 else 0)


if __name__ == "__main__":
    main()
