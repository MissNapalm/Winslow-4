#!/usr/bin/env python3
"""
Fast Winslow Assistant - Main Configuration
GPT-optimized settings for <1 second responses
"""

import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# GPT API Configuration
GPT_CONFIG = {
    'default_model': 'gpt-3.5-turbo',
    'max_tokens': 150,
    'temperature': 0.3,
    'timeout': 8,
    'max_retries': 2,
    'base_url': None,  # Use None for default OpenAI endpoint
}

# Whisper Configuration (optimized for speed)
WHISPER_CONFIG = {
    'model_size': 'base',           # base is fastest with good accuracy
    'device': 'cpu',                # or 'cuda' if available
    'language': 'en',               # skip language detection
    'beam_size': 1,                 # greedy decoding for speed
    'best_of': 1,                   # single pass
    'temperature': 0.0,             # deterministic
    'word_timestamps': False,       # skip expensive alignment
    'condition_on_previous_text': False,
    'fp16': True                    # use half precision if available
}

# Audio Settings
AUDIO_CONFIG = {
    'sample_rate': 16000,           # Whisper's preferred rate
    'chunk_size': 1024,             # Small chunks for low latency
    'channels': 1,                  # Mono audio
    'format': 'int16',
    'max_recording_seconds': 30,    # Auto-stop after 30s
}

# Memory Cache Settings
MEMORY_CONFIG = {
    'max_conversation_history': 20,  # Recent messages to keep
    'max_people_cache': 8,          # Top mentioned people
    'max_facts_cache': 12,          # Important facts
    'context_window_chars': 800,    # Max context length
    'batch_save_frequency': 5,      # Save every N interactions
    'auto_cleanup_hours': 24,       # Clean old data
}

# Display Settings
DISPLAY_CONFIG = {
    'typewriter_effect': True,
    'typewriter_delay': 0.002,      # 2ms per character
    'max_typewriter_length': 200,   # Instant for longer text
    'show_performance_stats': True,
    'show_cost_info': True,
    'colored_output': True,         # Requires colorama
}

# Text-to-Speech Settings
TTS_CONFIG = {
    'enabled': True,
    'engine': 'pyttsx3',            # or 'system' for OS default
    'rate': 200,                    # Words per minute
    'volume': 0.9,
    'voice_index': 0,               # First available voice
    'interrupt_on_new_input': True,
}

# Performance Monitoring
PERFORMANCE_CONFIG = {
    'enabled': True,
    'history_size': 50,             # Keep last N measurements
    'alert_slow_response': 2.0,     # Alert if >2s total
    'alert_high_cost': 0.01,        # Alert if >$0.01 per response
    'log_to_file': True,
}

# Cost Tracking
COST_CONFIG = {
    'enabled': True,
    'daily_budget_usd': 5.00,
    'weekly_budget_usd': 25.00,
    'alert_percentage': 80,         # Alert at 80% of budget
    'save_detailed_logs': True,
}

# Keyboard Shortcuts
KEYBOARD_CONFIG = {
    'record_key': 'space',
    'quit_key': 'q',
    'toggle_mode_key': 'f',
    'stats_key': 's',
    'cost_key': 'c',
    'help_key': 'h',
}

# Development/Debug Settings
DEBUG_CONFIG = {
    'verbose_logging': False,
    'save_audio_files': False,      # Save .wav files for debugging
    'print_api_requests': False,
    'simulate_api_calls': False,    # For testing without API usage
}