#!/usr/bin/env python3
"""
Fast Winslow Assistant - Performance Monitor
Track and report response times for optimization
"""

import time
from contextlib import contextmanager
from collections import defaultdict, deque
from typing import Dict, Any
from datetime import datetime

class PerformanceMonitor:
    def __init__(self):
        self.timings = defaultdict(lambda: deque(maxlen=50))
        self.counters = defaultdict(int)
        self.session_start = time.time()
        self.total_interactions = 0
        
    @contextmanager
    def time_operation(self, operation_name: str):
        """Context manager for timing operations"""
        start = time.time()
        try:
            yield
        finally:
            duration = time.time() - start
            self.timings[operation_name].append(duration)
            self.counters[operation_name] += 1
            
    def get_stats(self) -> Dict[str, Dict[str, float]]:
        """Get performance statistics"""
        stats = {}
        for operation, times in self.timings.items():
            if times:
                times_list = list(times)
                stats[operation] = {
                    'avg': sum(times_list) / len(times_list),
                    'min': min(times_list),
                    'max': max(times_list),
                    'recent': times_list[-1],
                    'count': self.counters[operation]
                }
        return stats
        
    def print_stats(self):
        """Print detailed performance summary"""
        stats = self.get_stats()
        if not stats:
            print("📊 No performance data yet")
            return
            
        print("\n📊 Performance Analysis")
        print("=" * 60)
        
        # Calculate total response time (excluding initialization)
        total_response_time = 0
        core_operations = ['transcription', 'memory_lookup', 'gpt_request', 'display']
        
        for op, data in stats.items():
            recent_ms = data['recent'] * 1000
            avg_ms = data['avg'] * 1000
            
            # Color coding for performance
            if op == 'transcription':
                status = "✅" if recent_ms < 500 else "⚠️" if recent_ms < 1000 else "❌"
            elif op == 'gpt_request':
                status = "✅" if recent_ms < 800 else "⚠️" if recent_ms < 2000 else "❌"
            elif op == 'memory_lookup':
                status = "✅" if recent_ms < 5 else "⚠️" if recent_ms < 50 else "❌"
            elif op == 'display':
                status = "✅" if recent_ms < 200 else "⚠️" if recent_ms < 500 else "❌"
            else:
                status = "📊"
            
            print(f"  {status} {op:<18}: {recent_ms:6.1f}ms (avg: {avg_ms:5.1f}ms, count: {data['count']})")
            
            if op in core_operations:
                total_response_time += data['recent']
                
        print("-" * 60)
        
        # Overall performance assessment
        total_ms = total_response_time * 1000
        if total_ms < 1000:
            overall_status = "🚀 EXCELLENT"
        elif total_ms < 1500:
            overall_status = "⚡ GOOD"
        elif total_ms < 2500:
            overall_status = "⚠️  ACCEPTABLE"
        else:
            overall_status = "❌ NEEDS OPTIMIZATION"
            
        print(f"  {overall_status:<20}: {total_ms:6.1f}ms total response")
        
        # Session summary
        session_duration = time.time() - self.session_start
        if 'gpt_request' in stats:
            interactions = stats['gpt_request']['count']
            avg_interaction_time = session_duration / max(1, interactions)
            print(f"  📈 Session: {interactions} interactions in {session_duration:.1f}s ({avg_interaction_time:.1f}s avg)")
            
        # Performance recommendations
        self._print_recommendations(stats)
        
    def _print_recommendations(self, stats: Dict):
        """Print performance improvement recommendations"""
        recommendations = []
        
        if 'transcription' in stats and stats['transcription']['recent'] > 0.8:
            recommendations.append("🔧 Try 'tiny' Whisper model for faster transcription")
            
        if 'gpt_request' in stats and stats['gpt_request']['recent'] > 2.0:
            recommendations.append("🔧 Switch to gpt-3.5-turbo or reduce max_tokens")
            
        if 'memory_lookup' in stats and stats['memory_lookup']['recent'] > 0.1:
            recommendations.append("🔧 Reduce memory cache size")
            
        if 'display' in stats and stats['display']['recent'] > 0.3:
            recommendations.append("🔧 Disable typewriter effect for instant display")
            
        if recommendations:
            print("\n💡 Optimization Suggestions:")
            for rec in recommendations:
                print(f"   {rec}")
                
    def record_interaction(self):
        """Record a completed interaction"""
        self.total_interactions += 1
        
    def get_session_summary(self) -> Dict[str, Any]:
        """Get overall session summary"""
        duration = time.time() - self.session_start
        return {
            'duration_seconds': duration,
            'total_interactions': self.total_interactions,
            'interactions_per_minute': (self.total_interactions / duration * 60) if duration > 0 else 0,
            'avg_response_time': self._calculate_avg_response_time()
        }
        
    def _calculate_avg_response_time(self) -> float:
        """Calculate average total response time"""
        core_ops = ['transcription', 'memory_lookup', 'gpt_request', 'display']
        total_avg = 0
        
        for op in core_ops:
            if op in self.timings and self.timings[op]:
                times = list(self.timings[op])
                total_avg += sum(times) / len(times)
                
        return total_avg
        
    def export_stats(self, filename: str = None):
        """Export performance stats to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"performance_log_{timestamp}.json"
            
        import json
        stats = self.get_stats()
        session_summary = self.get_session_summary()
        
        export_data = {
            'timestamp': datetime.now().isoformat(),
            'session_summary': session_summary,
            'detailed_stats': stats
        }
        
        try:
            with open(filename, 'w') as f:
                json.dump(export_data, f, indent=2)
            print(f"📊 Stats exported to {filename}")
        except Exception as e:
            print(f"❌ Export failed: {e}")
            
    def reset_stats(self):
        """Reset all statistics"""
        self.timings.clear()
        self.counters.clear()
        self.session_start = time.time()
        self.total_interactions = 0
        print("📊 Performance stats reset")