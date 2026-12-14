#!/usr/bin/env python3
"""Тест GigaChat SDK API (0.2.3)."""

import asyncio
import traceback
from gigachat import GigaChat
from gigachat.models.chat_completions import ChatCompletionRequest

def main():
    # Test with fake credentials to see error type
    try:
        g = GigaChat(credentials="fake:fake", verify_ssl_certs=False)
        
        req = ChatCompletionRequest(
            messages=[{"role": "user", "content": "hi"}],
            max_tokens=5,
            model="GPT-3.5-Chat"
        )
        
        print("Calling g.achat.create()...")
        r = asyncio.get_event_loop().run_until_complete(g.achat.create(req))
        print("Success!")
        print("Type:", type(r))
        print("Has choices:", hasattr(r, 'choices'))
        print("Has usage:", hasattr(r, 'usage'))
        print("Result:", r)
        g.close()
        
    except Exception as e:
        print(f"\n--- Error: {type(e).__name__}: {e} ---")
        traceback.print_exc()


if __name__ == "__main__":
    main()
