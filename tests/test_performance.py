#!/usr/bin/env python3
"""
Fast Winslow Assistant - Performance Testing Suite
Validate that optimization targets are met
"""

import asyncio
import time
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from audio.transcriber import FastTranscriber
from memory.memory_cache import MemoryLoader
from output.display import FastDisplay
from api.gpt_client import GPTClient
from utils.performance_monitor import PerformanceMonitor
import numpy as np

class PerformanceTest:
    def __init__(self):
        self.monitor = PerformanceMonitor()
        self.results = {}
        self.passed_tests = 0
        self.total_tests = 0
        
    def generate_test_audio(self, duration_seconds=3) -> np.ndarray:
        """Generate realistic test audio data"""
        sample_rate = 16000
        samples = int(sample_rate * duration_seconds)
        
        # Generate speech-like audio with multiple frequencies
        t = np.linspace(0, duration_seconds, samples)
        
        # Mix of frequencies typical in human speech
        audio_data = (
            0.3 * np.sin(2 * np.pi * 200 * t) +  # Low frequency
            0.2 * np.sin(2 * np.pi * 800 * t) +  # Mid frequency  
            0.1 * np.sin(2 * np.pi * 1600 * t)   # High frequency
        )
        
        # Add realistic noise
        noise = np.random.normal(0, 0.05, samples)
        audio_data = (audio_data + noise).astype(np.float32)
        
        # Normalize to [-1, 1]
        audio_data = audio_data / np.max(np.abs(audio_data))
        
        return audio_data
        
    async def test_transcription_speed(self):
        """Test Whisper transcription performance - Target: <500ms"""
        print("Testing transcription speed...")
        self.total_tests += 1
        
        transcriber = FastTranscriber()
        test_audio = self.generate_test_audio(3)  # 3 second audio
        
        # Warm up (first run is always slower due to model loading)
        transcriber.transcribe(test_audio[:16000])  # 1 second warmup
        
        # Test multiple runs for consistency
        times = []
        for i in range(5):
            start = time.time()
            result = transcriber.transcribe(test_audio)
            duration = time.time() - start
            times.append(duration)
            print(f"    Run {i+1}: {duration:.3f}s - '{result[:30]}...'")
            
        avg_time = sum(times) / len(times)
        target_time = 0.5  # 500ms target
        
        self.results['transcription'] = {
            'avg_time': avg_time,
            'target': target_time,
            'passed': avg_time < target_time,
            'performance': 'EXCELLENT' if avg_time < 0.3 else 'GOOD' if avg_time < 0.5 else 'NEEDS_WORK'
        }
        
        status = "PASS" if avg_time < target_time else "FAIL"
        print(f"    {status} Average: {avg_time:.3f}s (Target: <{target_time}s)")
        
        if avg_time < target_time:
            self.passed_tests += 1
        
    async def test_memory_speed(self):
        """Test memory cache performance - Target: <1ms"""
        print("Testing memory lookup speed...")
        self.total_tests += 1
        
        memory_loader = MemoryLoader()
        
        # Warm up cache
        memory_loader.get_memory_context()
        
        # Test many rapid lookups
        times = []
        for i in range(200):  # Test many lookups for accuracy
            start = time.time()
            context = memory_loader.get_memory_context()
            duration = time.time() - start
            times.append(duration)
            
        avg_time = sum(times) / len(times)
        max_time = max(times)
        target_time = 0.001  # 1ms target
        
        self.results['memory_lookup'] = {
            'avg_time': avg_time,
            'max_time': max_time,
            'target': target_time,
            'passed': avg_time < target_time,
            'performance': 'EXCELLENT' if avg_time < 0.0005 else 'GOOD' if avg_time < 0.001 else 'NEEDS_WORK'
        }
        
        status = "PASS" if avg_time < target_time else "FAIL"
        print(f"    {status} Average: {avg_time*1000:.2f}ms (Target: <1ms)")
        print(f"        Max: {max_time*1000:.2f}ms, Context length: {len(context)} chars")
        
        if avg_time < target_time:
            self.passed_tests += 1
            
    async def test_gpt_client_speed(self):
        """Test GPT client performance - Target: varies by mode"""
        print("Testing GPT client speed...")
        self.total_tests += 1
        
        client = GPTClient()
        test_query = "What is artificial intelligence?"
        
        # Test different modes
        modes = ['ultra_fast', 'balanced']
        mode_results = {}
        
        for mode in modes:
            print(f"    Testing {mode} mode...")
            client.set_preset(mode)
            
            times = []
            for i in range(3):
                start = time.time()
                response = await client.get_response(test_query)
                duration = time.time() - start
                times.append(duration)
                
                if response:
                    print(f"      Run {i+1}: {duration:.3f}s - '{response[:40]}...'")
                else:
                    print(f"      Run {i+1}: {duration:.3f}s - No response")
                    
            avg_time = sum(times) / len(times) if times else 999
            
            # Set targets based on mode
            if mode == 'ultra_fast':
                target = 0.8  # 800ms for ultra fast
            else:  # balanced
                target = 1.2  # 1.2s for balanced
                
            mode_results[mode] = {
                'avg_time': avg_time,
                'target': target,
                'passed': avg_time < target
            }
            
        # Overall GPT test passes if at least one mode meets target
        gpt_passed = any(result['passed'] for result in mode_results.values())
        
        self.results['gpt_client'] = {
            'mode_results': mode_results,
            'passed': gpt_passed
        }
        
        if gpt_passed:
            self.passed_tests += 1
            
        # Print summary
        for mode, result in mode_results.items():
            status = "PASS" if result['passed'] else "FAIL"
            print(f"    {status} {mode}: {result['avg_time']:.3f}s (Target: <{result['target']}s)")
            
    async def test_display_speed(self):
        """Test display performance - Target: <200ms"""
        print("Testing display speed...")
        self.total_tests += 1
        
        display = FastDisplay()
        test_text = "This is a test response from the GPT assistant to measure display rendering speed and performance."
        
        # Capture display timing without actual output
        times = []
        for i in range(5):
            start = time.time()
            
            # Redirect stdout to capture timing without printing
            import sys
            from io import StringIO
            old_stdout = sys.stdout
            sys.stdout = StringIO()
            
            display.print_response(test_text)
            
            sys.stdout = old_stdout
            duration = time.time() - start
            times.append(duration)
            
        avg_time = sum(times) / len(times)
        target_time = 0.2  # 200ms target
        
        self.results['display'] = {
            'avg_time': avg_time,
            'target': target_time,
            'passed': avg_time < target_time,
            'text_length': len(test_text)
        }
        
        status = "PASS" if avg_time < target_time else "FAIL"
        print(f"    {status} Average: {avg_time:.3f}s (Target: <{target_time}s)")
        print(f"        Text length: {len(test_text)} chars")
        
        if avg_time < target_time:
            self.passed_tests += 1
            
    def print_final_summary(self):
        """Print comprehensive test summary"""
        print("\n" + "="*70)
        print("FAST WINSLOW GPT ASSISTANT - PERFORMANCE TEST RESULTS")
        print("="*70)
        
        # Overall score
        success_rate = (self.passed_tests / self.total_tests) * 100 if self.total_tests > 0 else 0
        
        if success_rate == 100:
            overall_status = "EXCELLENT - All targets met!"
        elif success_rate >= 80:
            overall_status = "GOOD - Most targets met"
        elif success_rate >= 60:
            overall_status = "ACCEPTABLE - Some optimization needed"
        else:
            overall_status = "NEEDS WORK - Significant optimization required"
            
        print(f"\nOVERALL PERFORMANCE: {overall_status}")
        print(f"Tests passed: {self.passed_tests}/{self.total_tests} ({success_rate:.1f}%)")
        
        # Detailed results
        print("\nDETAILED RESULTS:")
        print("-" * 50)
        
        for test_name, result in self.results.items():
            if test_name == 'gpt_client':
                # Special handling for GPT client results
                print(f"\n{test_name.upper()}:")
                for mode, mode_result in result['mode_results'].items():
                    status = "PASS" if mode_result['passed'] else "FAIL"
                    print(f"  {mode:<12}: {status} ({mode_result['avg_time']:.3f}s)")
            else:
                status = "PASS" if result['passed'] else "FAIL"
                avg_ms = result['avg_time'] * 1000
                target_ms = result['target'] * 1000
                print(f"{test_name.upper():<20}: {status}")
                print(f"{'':>22} {avg_ms:6.1f}ms avg (target: {target_ms:5.0f}ms)")
        
        if success_rate >= 80:
            print(f"\nYour Fast Winslow Assistant is ready for production!")
            print(f"Expected total response time: <1 second + network latency")
        else:
            print(f"\nConsider optimization recommendations")

async def main():
    """Run comprehensive performance test suite"""
    print("Fast Winslow GPT Assistant - Performance Test Suite")
    print("=" * 60)
    print("Testing all components for <1 second response time target...")
    
    tester = PerformanceTest()
    
    try:
        print("\nRunning performance tests...")
        
        await tester.test_transcription_speed()
        print()
        
        await tester.test_memory_speed()  
        print()
        
        await tester.test_gpt_client_speed()
        print()
        
        await tester.test_display_speed()
        
        tester.print_final_summary()
        
    except Exception as e:
        print(f"Test suite failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())