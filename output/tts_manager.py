#!/usr/bin/env python3
"""
Fast Winslow Assistant - Non-blocking TTS Manager
Asynchronous text-to-speech that doesn't block interaction - macOS robust version
"""

import threading
import time
import subprocess
import os
from queue import Queue, Empty
from typing import Optional, List

class TTSManager:
    def __init__(self):
        self.current_thread = None
        self.stop_flag = threading.Event()
        self.enabled = True
        self.use_system_say = True  # Use macOS 'say' command instead of pyttsx3
        
        print("TTS engine ready (using system 'say' command)")
        
    def speak_async(self, text: str):
        """Start TTS in background, return immediately"""
        print(f"TTS Debug: speak_async called with: '{text[:50]}...'")
        print(f"TTS Debug: enabled={self.enabled}")
        
        if not self.enabled or not text.strip():
            print("TTS Debug: Skipping - disabled or empty text")
            return
            
        # Stop any current speech
        self.stop_current_speech()
        
        # Clear stop flag
        self.stop_flag.clear()
        
        # Start new speech thread
        self.current_thread = threading.Thread(
            target=self._speak_worker, 
            args=(text,),
            daemon=True
        )
        self.current_thread.start()
        print("TTS Debug: Speech thread started")
        
    def _speak_worker(self, text: str):
        """Internal speech worker using macOS 'say' command"""
        print("TTS Debug: _speak_worker started")
        
        try:
            # Clean text for TTS
            clean_text = self._clean_text_for_tts(text)
            print(f"TTS Debug: Speaking: '{clean_text[:50]}...'")
            
            if self.use_system_say:
                # Use macOS 'say' command with system defaults
                # No voice or rate specified - uses system preferences
                process = subprocess.Popen([
                    'say', 
                    clean_text
                ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                # Wait for completion or stop signal
                while process.poll() is None:
                    if self.stop_flag.is_set():
                        print("TTS Debug: Stop flag set, terminating")
                        process.terminate()
                        process.wait()
                        break
                    time.sleep(0.1)
                
                print("TTS Debug: Speech completed")
            else:
                # Fallback to pyttsx3 if needed
                import pyttsx3
                engine = pyttsx3.init()
                engine.setProperty('rate', 200)
                engine.setProperty('volume', 0.9)
                engine.say(clean_text)
                engine.runAndWait()
                
        except Exception as e:
            print(f"TTS playback error: {e}")
            import traceback
            traceback.print_exc()
            
    def _clean_text_for_tts(self, text: str) -> str:
        """Clean text for better TTS pronunciation"""
        # Remove or replace problematic characters
        text = text.replace('*', '')
        text = text.replace('_', '')
        text = text.replace('#', '')
        text = text.replace('`', '')
        text = text.replace('"', '')
        text = text.replace("'", "'")  # Use proper apostrophe
        
        # Replace common abbreviations
        replacements = {
            'GPT': 'G P T',
            'API': 'A P I',
            'TTS': 'text to speech',
            'AI': 'A I',
            'URL': 'U R L',
            'HTTP': 'H T T P'
        }
        
        for abbrev, replacement in replacements.items():
            text = text.replace(abbrev, replacement)
            
        return text
            
    def stop_current_speech(self):
        """Interrupt current speech immediately"""
        print("TTS Debug: Stopping current speech")
        self.stop_flag.set()
        
        # Kill any running 'say' processes
        try:
            subprocess.run(['pkill', 'say'], check=False)
        except:
            pass
                    
    def toggle_enabled(self) -> bool:
        """Toggle TTS on/off"""
        self.enabled = not self.enabled
        if not self.enabled:
            self.stop_current_speech()
        status = "enabled" if self.enabled else "disabled"
        print(f"TTS {status}")
        return self.enabled
        
    def set_rate(self, rate: int):
        """Set speech rate (words per minute) - for compatibility"""
        rate = max(100, min(300, rate))
        print(f"TTS rate set to {rate} WPM")
        
    def set_volume(self, volume: float):
        """Set speech volume (0.0 to 1.0) - for compatibility"""
        volume = max(0.0, min(1.0, volume))
        print(f"TTS volume set to {volume}")
        
    def test_speech(self):
        """Test TTS functionality"""
        print("TTS Debug: Running test speech")
        self.speak_async("This is a test of the text to speech system.")