#!/usr/bin/env python3
"""
Fast Winslow Assistant - GPT Speed Presets
Different configurations for various speed/quality needs
"""

PRESETS = {
    'ultra_fast': {
        'model': 'gpt-3.5-turbo',
        'max_tokens': 80,
        'temperature': 0.1,
        'timeout': 5,
        'description': 'Maximum speed, minimal quality loss',
        'target_response_time': '200-400ms',
        'use_case': 'Quick questions, confirmations'
    },
    
    'fast': {
        'model': 'gpt-3.5-turbo',
        'max_tokens': 120,
        'temperature': 0.2,
        'timeout': 7,
        'description': 'Very fast with good quality',
        'target_response_time': '300-600ms',
        'use_case': 'General conversation'
    },
    
    'balanced': {
        'model': 'gpt-3.5-turbo',
        'max_tokens': 150,
        'temperature': 0.3,
        'timeout': 8,
        'description': 'Good balance of speed and quality (default)',
        'target_response_time': '400-800ms',
        'use_case': 'Most interactions'
    },
    
    'quality': {
        'model': 'gpt-3.5-turbo',
        'max_tokens': 250,
        'temperature': 0.5,
        'timeout': 12,
        'description': 'Higher quality, still reasonably fast',
        'target_response_time': '600-1200ms',
        'use_case': 'Complex questions'
    },
    
    'premium': {
        'model': 'gpt-4',
        'max_tokens': 300,
        'temperature': 0.7,
        'timeout': 20,
        'description': 'Best quality, slower responses',
        'target_response_time': '1-3s',
        'use_case': 'Important conversations, complex reasoning'
    }
}

# Cost per 1K tokens (approximate, as of 2024)
MODEL_COSTS = {
    'gpt-3.5-turbo': {'input': 0.0005, 'output': 0.0015},
    'gpt-4': {'input': 0.03, 'output': 0.06},
    'gpt-4-turbo': {'input': 0.01, 'output': 0.03},
    'gpt-4o': {'input': 0.005, 'output': 0.015}
}

# Recommended presets for different scenarios
RECOMMENDED_FOR = {
    'quick_questions': 'ultra_fast',
    'general_chat': 'fast', 
    'default': 'balanced',
    'complex_topics': 'quality',
    'important_conversations': 'premium',
    'testing': 'ultra_fast',
    'production': 'balanced'
}

def get_preset(preset_name: str) -> dict:
    """Get preset configuration by name"""
    return PRESETS.get(preset_name, PRESETS['balanced'])

def list_presets():
    """List all available presets with descriptions"""
    print("Available Speed Presets:")
    print("-" * 50)
    
    for name, config in PRESETS.items():
        print(f"  {name:<12}: {config['description']}")
        print(f"  {'':>12}  Model: {config['model']}, Tokens: {config['max_tokens']}")
        print(f"  {'':>12}  Target: {config['target_response_time']}")
        print(f"  {'':>12}  Best for: {config['use_case']}")
        print()

def estimate_costs():
    """Estimate costs for different presets"""
    print("Cost Estimates (per interaction):")
    print("-" * 40)
    
    # Sample interaction for estimation
    sample_input_tokens = 50
    sample_output_tokens = 30
    
    for preset_name, config in PRESETS.items():
        model = config['model']
        max_tokens = config['max_tokens']
        
        if model in MODEL_COSTS:
            costs = MODEL_COSTS[model]
            
            # Estimate actual output tokens (usually less than max)
            est_output_tokens = min(sample_output_tokens, max_tokens * 0.6)
            
            input_cost = (sample_input_tokens / 1000) * costs['input']
            output_cost = (est_output_tokens / 1000) * costs['output']
            total_cost = input_cost + output_cost
            
            print(f"  {preset_name:<12}: ${total_cost:.6f}")
        else:
            print(f"  {preset_name:<12}: Cost data unavailable")