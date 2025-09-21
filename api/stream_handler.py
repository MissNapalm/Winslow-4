#!/usr/bin/env python3
"""
Fast Winslow Assistant - Streaming Response Handler
For future implementation of streaming GPT responses
"""

import asyncio
from typing import AsyncIterator, Callable

class StreamHandler:
    def __init__(self, on_token_callback: Callable[[str], None] = None):
        self.on_token = on_token_callback or self._default_token_handler
        self.buffer = ""
        
    def _default_token_handler(self, token: str):
        """Default token handler - print immediately"""
        print(token, end='', flush=True)
        
    async def handle_stream(self, response_stream) -> str:
        """Handle streaming GPT response"""
        full_response = ""
        
        try:
            async for chunk in response_stream:
                if chunk.choices[0].delta.content:
                    token = chunk.choices[0].delta.content
                    full_response += token
                    self.on_token(token)
                    
                    # Small delay to prevent overwhelming display
                    await asyncio.sleep(0.01)
                    
        except Exception as e:
            print(f"\nStream error: {e}")
            
        return full_response
        
    def set_token_handler(self, handler: Callable[[str], None]):
        """Set custom token handler"""
        self.on_token = handler