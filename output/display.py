#!/usr/bin/env python3
"""
Fast Winslow Assistant - Minimal Display Delay
Optimized text display with minimal typewriter effect
"""

import time
import sys
from typing import Optional

class FastDisplay:
    def __init__(self):
        # Minimal delay for smooth but fast typing effect
        self.typewriter_delay = 0.002  # 2ms per character
        self.enable_typewriter = True
        self.max_typewriter_length = 200  # Instant for longer text
        
    def print_response(self, text: str):
        """Fast display with minimal typewriter effect"""
        if not text:
            return
            
        if (self.enable_typewriter and 
            len(text) <= self.max_typewriter_length):
            # Typewriter effect for shorter responses
            for char in text:
                print(char, end='', flush=True)
                time.sleep(self.typewriter_delay)
            print()  # Newline at end
        else:
            # Instant display for long responses
            print(text, flush=True)
            
    def print_instant(self, text: str):
        """Instant display bypass"""
        print(text, flush=True)
        
    def print_colored(self, text: str, color: Optional[str] = None):
        """Print with color if colorama is available"""
        try:
            import colorama
            from colorama import Fore, Style
            colorama.init()
            
            color_map = {
                'red': Fore.RED,
                'green': Fore.GREEN,
                'blue': Fore.BLUE,
                'yellow': Fore.YELLOW,
                'cyan': Fore.CYAN,
                'magenta': Fore.MAGENTA
            }
            
            if color and color in color_map:
                print(f"{color_map[color]}{text}{Style.RESET_ALL}", flush=True)
            else:
                print(text, flush=True)
                
        except ImportError:
            # Fallback to regular print if colorama not available
            print(text, flush=True)
            
    def set_typewriter_speed(self, delay: float):
        """Adjust typewriter speed (in seconds per character)"""
        self.typewriter_delay = max(0.001, min(0.01, delay))
        
    def disable_typewriter(self):
        """Disable typewriter effect for maximum speed"""
        self.enable_typewriter = False
        
    def enable_typewriter_effect(self):
        """Enable typewriter effect"""
        self.enable_typewriter = True
        
    def set_instant_threshold(self, length: int):
        """Set character count threshold for instant display"""
        self.max_typewriter_length = length