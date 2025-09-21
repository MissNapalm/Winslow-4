#!/usr/bin/env python3
"""
Fast Winslow Assistant - Ultra-Fast Whisper Transcription
Optimized settings for <500ms transcription
"""

import whisper
import numpy as np
import time
from typing import Optional

class FastTranscriber:
    def __init__(self):
        print("🧠 Loading Whisper model...")
        start_time = time.time()
        
        # Use 'base' for best speed/accuracy balance
        # 'tiny' is faster but less accurate, 'small' is more accurate but slower
        self.model = whisper.load_model("base")
        
        load_time = time.time() - start_time
        print(f"✅ Whisper model ready ({load_time:.2f}s)")
        
    def transcribe(self, audio_data: np.ndarray) -> str:
        """Ultra-fast transcription with minimal quality loss"""
        if audio_data is None or len(audio_data) == 0:
            return ""
            
        try:
            # Ensure audio is properly formatted for Whisper
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)
                
            # Ensure audio is normalized to [-1, 1]
            if np.max(np.abs(audio_data)) > 1.0:
                audio_data = audio_data / np.max(np.abs(audio_data))
            
            # Ultra-fast transcription settings
            result = self.model.transcribe(
                audio_data,
                # SPEED OPTIMIZATIONS:
                beam_size=1,                    # Greedy decode (10x faster)
                best_of=1,                      # Single pass
                word_timestamps=False,          # Skip expensive alignment
                condition_on_previous_text=False,  # Don't use context
                temperature=0.0,                # Deterministic output
                no_speech_threshold=0.3,        # Slightly less sensitive
                logprob_threshold=-1.0,         # Less strict quality filter
                compression_ratio_threshold=2.4, # Allow more compression
                language="en",                  # Skip language detection
                fp16=True                       # Use half precision if available
            )
            
            return result["text"].strip()
            
        except Exception as e:
            print(f"Transcription error: {e}")
            return ""
            
    def set_model_size(self, size: str):
        """Change Whisper model size"""
        valid_sizes = ['tiny', 'base', 'small', 'medium', 'large']
        if size in valid_sizes:
            print(f"🔄 Loading {size} model...")
            self.model = whisper.load_model(size)
            print(f"✅ Switched to {size} model")
        else:
            print(f"❌ Invalid model size. Choose from: {valid_sizes}")