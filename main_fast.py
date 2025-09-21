#!/usr/bin/env python3
"""
Fast Winslow Voice Assistant - GPT Edition
Main application controller optimized for <1 second responses
"""

print("DEBUG: Starting main_fast.py")

import asyncio
import time
import threading
import sys
from pathlib import Path
from pynput import keyboard

print("DEBUG: Imports successful")

# Add project root to path
sys.path.append(str(Path(__file__).parent))

# Core Components
print("DEBUG: Starting component imports...")
from audio.capture import AudioCapture
print("DEBUG: AudioCapture imported")
from audio.transcriber import FastTranscriber
print("DEBUG: FastTranscriber imported")  
from memory.memory_cache import MemoryLoader
print("DEBUG: MemoryLoader imported")
from output.tts_manager import TTSManager
print("DEBUG: TTSManager imported")
from output.display import FastDisplay
print("DEBUG: FastDisplay imported")
from api.gpt_client import GPTClient
print("DEBUG: GPTClient imported")
from utils.performance_monitor import PerformanceMonitor
print("DEBUG: PerformanceMonitor imported")
from utils.cost_tracker import CostTracker
print("DEBUG: CostTracker imported")

print("DEBUG: All imports complete")

class FastWinslowGPT:
    def __init__(self):
        print("DEBUG: FastWinslowGPT.__init__ called")
        print("🚀 Initializing Fast Winslow Assistant (GPT Edition)...")
        
        # Initialize with performance monitoring
        self.perf_monitor = PerformanceMonitor()
        self.cost_tracker = CostTracker()
        
        with self.perf_monitor.time_operation("initialization"):
            self.audio_capture = AudioCapture()
            self.transcriber = FastTranscriber()
            self.memory_loader = MemoryLoader()
            self.tts_manager = TTSManager()
            self.display = FastDisplay()
            self.gpt_client = GPTClient()
        
        self.running = False
        self.recording_active = False
        self.current_mode = "balanced"
        self.listener = None
        
        # Show current configuration
        if hasattr(self.gpt_client, 'api_key') and self.gpt_client.api_key:
            print(f"✅ GPT API connected (Model: {self.gpt_client.model})")
            print(f"💰 Cost tracking enabled (Budget: ${self.cost_tracker.daily_budget:.2f}/day)")
        else:
            print("⚠️  Running in simulation mode (no API key)")
            
        print("✅ Fast Winslow GPT ready!")
        
    async def main_loop(self):
        """Ultra-responsive main loop"""
        print("DEBUG: main_loop started")
        self.running = True
        self.loop = asyncio.get_running_loop()  # Store loop reference
        self.show_help()
        
        # Start keyboard listener
        print("DEBUG: Starting keyboard listener")
        self.listener = keyboard.Listener(on_press=self.on_key_press)
        self.listener.start()
        print("DEBUG: Keyboard listener started")
        
        try:
            while self.running:
                await asyncio.sleep(0.01)
        except KeyboardInterrupt:
            print("\n👋 Shutting down...")
        finally:
            self.cleanup()
    
    def on_key_press(self, key):
        """Handle key press events"""
        try:
            if key == keyboard.Key.space and not self.recording_active:
                # Schedule the async task in the main event loop
                if hasattr(self, 'loop') and self.loop:
                    asyncio.run_coroutine_threadsafe(self._process_audio_toggle(), self.loop)
            elif key.char == 'f':
                self._cycle_speed_mode()
            elif key.char == 's':
                self.perf_monitor.print_stats()
            elif key.char == 'c':
                self.cost_tracker.print_summary()
            elif key.char == 'h':
                self.show_help()
            elif key.char == 'q':
                self.running = False
        except AttributeError:
            # Special keys (like space) don't have .char attribute
            pass
    
    def show_help(self):
        """Display control help"""
        print("\n🎯 Fast Winslow GPT Assistant Controls:")
        print("   SPACEBAR - Start/stop recording")
        print("   F        - Toggle speed modes") 
        print("   S        - Show performance stats")
        print("   C        - Show cost tracking")
        print("   H        - Show this help")
        print("   Q        - Quit")
        print(f"\n⚡ Current mode: {self.current_mode} ({self.gpt_client.model})")
        print("🎤 Press SPACEBAR to start...")
            
    def _cycle_speed_mode(self):
        """Cycle through speed modes"""
        modes = ['ultra_fast', 'balanced', 'quality']
        current_index = modes.index(self.current_mode) if self.current_mode in modes else 1
        next_index = (current_index + 1) % len(modes)
        self.current_mode = modes[next_index]
        
        self.gpt_client.set_preset(self.current_mode)
        print(f"🔄 Switched to {self.current_mode} mode ({self.gpt_client.model})")
            
    async def _process_audio_toggle(self):
        """Process audio with GPT optimization"""
        if self.recording_active:
            return
            
        self.recording_active = True
        total_start_time = time.time()
        
        try:
            # Toggle recording (instant)
            audio_buffer = self.audio_capture.toggle_recording()
            
            if audio_buffer is not None and len(audio_buffer) > 1024:
                # Fast transcription
                with self.perf_monitor.time_operation("transcription"):
                    text = self.transcriber.transcribe(audio_buffer)
                
                if text.strip():
                    print(f"🗣️  You: {text}")
                    
                    # Get cached memory (instant)
                    with self.perf_monitor.time_operation("memory_lookup"):
                        memory_context = self.memory_loader.get_memory_context()
                    
                    # GPT API call (optimized)
                    with self.perf_monitor.time_operation("gpt_request"):
                        response = await self.gpt_client.get_response(text, memory_context)
                    
                    if response:
                        # Fast display
                        print("🤖 Winslow: ", end="")
                        with self.perf_monitor.time_operation("display"):
                            self.display.print_response(response)
                        
                        # Track costs
                        cost = self.cost_tracker.estimate_cost(text, response, self.gpt_client.model)
                        self.cost_tracker.add_usage(cost, self.gpt_client.model)
                        
                        # Debug TTS call
                        print("DEBUG: About to call TTS")
                        print(f"DEBUG: TTS manager enabled: {self.tts_manager.enabled}")
                        print(f"DEBUG: Response text: '{response[:50]}...'")
                        
                        # Async TTS
                        self.tts_manager.speak_async(response)
                        print("DEBUG: TTS call completed")
                        
                        # Update memory
                        self.memory_loader.add_interaction(text, response)
                        
                        # Performance report
                        total_time = time.time() - total_start_time
                        stats = self.perf_monitor.get_stats()
                        
                        print(f"⚡ {total_time:.3f}s", end="")
                        if 'gpt_request' in stats:
                            gpt_time = stats['gpt_request']['recent']
                            print(f" (GPT: {gpt_time:.3f}s)", end="")
                        print(f" 💰 ${cost:.4f}")
                            
                else:
                    print("🔇 No speech detected")
                    
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.recording_active = False
                    
    def cleanup(self):
        """Clean shutdown"""
        print("🧹 Shutting down...")
        if self.listener:
            self.listener.stop()
        self.tts_manager.stop_current_speech()
        
        # Final reports
        self.perf_monitor.print_stats()
        self.cost_tracker.print_summary()
        self.cost_tracker.save_session()

print("DEBUG: Reached main section")

if __name__ == "__main__":
    print("DEBUG: Creating FastWinslowGPT instance")
    assistant = FastWinslowGPT()
    print("DEBUG: Starting main loop")
    try:
        asyncio.run(assistant.main_loop())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")