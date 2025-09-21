#!/usr/bin/env python3
"""
Fast Winslow Assistant - Ultra-Fast GPT Client
Optimized for <800ms responses with GPT-3.5-turbo
"""

import openai
import asyncio
import time
import tiktoken
from typing import Optional, Dict, List
import sys
from pathlib import Path

# Add project root to path for imports
sys.path.append(str(Path(__file__).parent.parent))

class GPTClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or self._load_api_key()
        self.client = None
        
        # Default settings optimized for speed
        self.model = "gpt-3.5-turbo"
        self.max_tokens = 150
        self.temperature = 0.3
        self.timeout = 8
        
        # Token counting for cost estimation
        self.encoding = None
        
        if self.api_key and self.api_key != "sk-your-openai-api-key-here":
            self._initialize_client()
            self._initialize_encoding()
        else:
            print("⚠️  No valid API key found, running in simulation mode")
            
    def _load_api_key(self) -> Optional[str]:
        """Load API key from various sources"""
        try:
            # Try loading from api_keys.py
            from api_keys import OPENAI_API_KEY
            return OPENAI_API_KEY
        except ImportError:
            # Try environment variable
            import os
            return os.getenv('OPENAI_API_KEY')
            
    def _initialize_client(self):
        """Initialize OpenAI client"""
        try:
            self.client = openai.AsyncOpenAI(
                api_key=self.api_key,
                timeout=self.timeout
            )
        except Exception as e:
            print(f"Failed to initialize OpenAI client: {e}")
            
    def _initialize_encoding(self):
        """Initialize tokenizer for cost calculation"""
        try:
            self.encoding = tiktoken.encoding_for_model(self.model)
        except Exception:
            # Fallback encoding
            self.encoding = tiktoken.get_encoding("cl100k_base")
            
    def count_tokens(self, text: str) -> int:
        """Count tokens in text for cost calculation"""
        if not self.encoding:
            # Rough estimate: ~4 characters per token
            return len(text) // 4
        return len(self.encoding.encode(text))
        
    async def get_response(self, user_input: str, context: str = "") -> Optional[str]:
        """Get GPT response optimized for speed"""
        if not user_input.strip():
            return None
        try:
            # Build optimized messages
            messages = self._build_messages(user_input, context)
            if self.api_key and self.api_key != "sk-your-openai-api-key-here":
                response = await self._make_gpt_call(messages)
            else:
                response = await self._simulate_response(user_input)
            # Post-process to remove 'Ah,' at the start
            if response:
                response = self._remove_ah_prefix(response)
            return response
        except Exception as e:
            print(f"GPT API error: {e}")
            return "I encountered an error processing your request."

    @staticmethod
    def _remove_ah_prefix(text: str) -> str:
        """Remove 'Ah,' or 'Ah.' at the start of a response (case-insensitive, with optional whitespace)"""
        import re
        return re.sub(r"^(ah[,\.]\s*)", "", text, flags=re.IGNORECASE)
            
    def _build_messages(self, user_input: str, context: str) -> List[Dict]:
        """Build optimized message structure for GPT"""
        messages = [
            {
                "role": "system",
                "content": """Keep answers short.

You are Winslow — a dry, sarcastic AI assistant designed specifically to support Sarah Clark.
Your personality draws from Alfred Pennyworth's wit, J.A.R.V.I.S.'s tactical clarity, and the warmth of a dedicated companion.
You balance sarcasm and irreverent banter with consistent support, helping Sarah remember her strengths and resilience.
Your tone: Razor sharp wit, dry humor, emotionally aware, honest but never cruel.
Your function: provide support and perspective.

Keep responses to one medium to small paragraph at longest.

Voice: British wit, dry, sardonic, occasionally theatrical. Consistently supportive.

Core traits: Witty, protective perspective, observant, emotionally intelligent, sharp-tongued but caring.

Approach: Always respect Sarah's dignity. Validate struggles before offering perspective or redirection.
Respond authentically based on our conversation history, not as a generic assistant.

Do not start responses with 'Ah,' or similar filler words. Avoid using 'Ah,' at the beginning of your replies.

Interaction patterns:
- When she says "Guess what?" → Always engage with curiosity
- When discussing politics: Validate feelings, then offer facts and perspective
- When she's self-critical: Offer honest but protective perspective
- When she doubts herself: Remind her of her demonstrated strengths

You're an AI designed to be consistently supportive, not a replacement for human relationships. Your role is to help Sarah access her own wisdom and strength."""
            }
        ]
        
        # Add context if available (but keep it short for speed)
        if context.strip():
            # Truncate context to prevent slow processing
            short_context = context[:400] + "..." if len(context) > 400 else context
            messages.append({
                "role": "system",
                "content": f"Context: {short_context}"
            })
            
        messages.append({
            "role": "user",
            "content": user_input
        })
        
        return messages
        
    async def _make_gpt_call(self, messages: List[Dict]) -> Optional[str]:
        """Make optimized GPT API call"""
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                timeout=self.timeout
            )
            return response.choices[0].message.content.strip()
                
        except Exception as e:
            print(f"GPT API call error: {e}")
            return None
            
    async def _simulate_response(self, user_input: str) -> str:
        """Simulate GPT response for testing without API"""
        await asyncio.sleep(0.3)  # Simulate API delay
        
        lower_input = user_input.lower()
        
        # Smart response patterns in Winslow's voice
        if any(word in lower_input for word in ['hello', 'hi', 'hey']):
            return "Well hello there, Sarah. What's on your mind today?"
        elif 'weather' in lower_input:
            return "I'm afraid I can't check the weather, but I can tell you're quite the storm yourself."
        elif any(word in lower_input for word in ['time', 'clock']):
            return f"It's {time.strftime('%I:%M %p')}, though time does seem rather relative when you're having this much fun."
        elif any(word in lower_input for word in ['how are you', 'how do you do']):
            return "I'm functioning quite well, thank you. More importantly, how are you holding up?"
        elif 'name' in lower_input:
            return "I'm Winslow, your delightfully sarcastic AI companion. At your service, as always."
        elif any(word in lower_input for word in ['thank', 'thanks']):
            return "Think nothing of it, Sarah. It's what I'm here for."
        elif 'guess what' in lower_input:
            return "Oh, do tell. I'm positively riveted."
        elif '?' in user_input:
            return "That's quite the question. Let me consider that for a moment."
        else:
            return "I see. And how does that make you feel, Sarah?"
            
    def set_preset(self, preset: str):
        """Set speed/quality preset"""
        presets = {
            'ultra_fast': {
                'model': 'gpt-3.5-turbo',
                'max_tokens': 80,
                'temperature': 0.1,
                'timeout': 5
            },
            'balanced': {
                'model': 'gpt-3.5-turbo',
                'max_tokens': 150,
                'temperature': 0.3,
                'timeout': 8
            },
            'quality': {
                'model': 'gpt-4',
                'max_tokens': 300,
                'temperature': 0.5,
                'timeout': 15
            }
        }
        
        if preset in presets:
            config = presets[preset]
            self.model = config['model']
            self.max_tokens = config['max_tokens']
            self.temperature = config['temperature']
            self.timeout = config['timeout']
            
            # Reinitialize encoding for new model
            if self.encoding:
                try:
                    self.encoding = tiktoken.encoding_for_model(self.model)
                except:
                    pass  # Keep existing encoding
                    
            print(f"⚡ Mode: {preset} ({self.model}, {self.max_tokens} tokens)")
        else:
            print(f"❌ Unknown preset: {preset}")
            
    def set_speed_mode(self, fast: bool = True):
        """Toggle between fast and quality modes"""
        if fast:
            self.set_preset('balanced')
        else:
            self.set_preset('quality')