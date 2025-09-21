#!/usr/bin/env python3
"""
Fast Winslow Assistant - Optimized Audio Capture
Toggle recording for instant start/stop
"""

import pyaudio
import threading
import time
import numpy as np
from collections import deque
from typing import Optional

class AudioCapture:
    def __init__(self):
        self.chunk = 1024  # Small chunks for responsiveness
        self.format = pyaudio.paInt16
        self.channels = 1
        self.rate = 16000  # Whisper's preferred sample rate
        self.recording = False
        self.audio_data = deque()
        self.stream = None
        self.audio = None
        
        # Pre-initialize PyAudio to avoid startup delay
        self._initialize_audio()
        
    def _initialize_audio(self):
        """Pre-initialize audio system"""
        try:
            self.audio = pyaudio.PyAudio()
            # Test stream creation to catch issues early
            test_stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.rate,
                input=True,
                frames_per_buffer=self.chunk
            )
            test_stream.close()
            print("✅ Audio system initialized")
        except Exception as e:
            print(f"⚠️  Audio initialization warning: {e}")
            
    def toggle_recording(self) -> Optional[np.ndarray]:
        """Instant start/stop on call"""
        if not self.recording:
            return self.start_recording()
        else:
            return self.stop_recording()
            
    def start_recording(self) -> None:
        """Start recording immediately"""
        if self.recording:
            return None
            
        self.recording = True
        self.audio_data.clear()
        print("🎤 Recording... (press SPACE again to stop)")
        
        try:
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.rate,
                input=True,
                frames_per_buffer=self.chunk,
                stream_callback=self._audio_callback
            )
            self.stream.start_stream()
        except Exception as e:
            print(f"Recording start error: {e}")
            self.recording = False
            
        return None  # Still recording
        
    def stop_recording(self) -> Optional[np.ndarray]:
        """Stop recording and return audio buffer"""
        if not self.recording:
            return None
            
        self.recording = False
        print("⏸️  Processing...")
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
            
        # Convert audio data to numpy array for Whisper
        if self.audio_data:
            audio_bytes = b''.join(self.audio_data)
            audio_np = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
            return audio_np
        else:
            return None
            
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """High-performance audio callback"""
        if self.recording:
            self.audio_data.append(in_data)
        return (None, pyaudio.paContinue)
        
    def __del__(self):
        """Cleanup on destruction"""
        if self.stream:
            self.stream.close()
        if self.audio:
            self.audio.terminate()