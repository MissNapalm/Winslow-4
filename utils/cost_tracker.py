#!/usr/bin/env python3
"""
Fast Winslow Assistant - Cost Tracker
Monitor OpenAI API usage and costs
"""

import json
import time
from datetime import datetime, date
from pathlib import Path
from typing import Dict, Optional
import tiktoken

class CostTracker:
    def __init__(self):
        self.daily_budget = 5.00  # Default daily budget
        self.session_cost = 0.0
        self.daily_cost = 0.0
        self.total_tokens_used = 0
        self.session_interactions = 0
        
        # Cost per 1K tokens (approximate, as of 2024)
        self.model_costs = {
            'gpt-3.5-turbo': {'input': 0.0005, 'output': 0.0015},
            'gpt-4': {'input': 0.03, 'output': 0.06},
            'gpt-4-turbo': {'input': 0.01, 'output': 0.03},
            'gpt-4o': {'input': 0.005, 'output': 0.015}
        }
        
        # Initialize tokenizer
        try:
            self.encoding = tiktoken.get_encoding("cl100k_base")
        except:
            self.encoding = None
            
        # Load existing cost data
        self._load_cost_data()
        
    def _load_cost_data(self):
        """Load existing cost tracking data"""
        try:
            cost_file = Path("costs.json")
            if cost_file.exists():
                with open(cost_file, "r") as f:
                    data = json.load(f)
                    
                today = date.today().isoformat()
                if today in data.get('daily_costs', {}):
                    self.daily_cost = data['daily_costs'][today]
                    
                self.daily_budget = data.get('daily_budget', 5.00)
        except Exception as e:
            print(f"Cost data loading error: {e}")
            
    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        if not self.encoding:
            # Rough estimate: ~4 characters per token
            return max(1, len(text) // 4)
        return len(self.encoding.encode(text))
        
    def estimate_cost(self, input_text: str, output_text: str, model: str) -> float:
        """Estimate cost for a GPT interaction"""
        if model not in self.model_costs:
            model = 'gpt-3.5-turbo'  # Default fallback
            
        input_tokens = self.count_tokens(input_text)
        output_tokens = self.count_tokens(output_text)
        
        costs = self.model_costs[model]
        
        input_cost = (input_tokens / 1000) * costs['input']
        output_cost = (output_tokens / 1000) * costs['output']
        
        total_cost = input_cost + output_cost
        self.total_tokens_used += input_tokens + output_tokens
        
        return total_cost
        
    def add_usage(self, cost: float, model: str, tokens_used: int = 0):
        """Add usage to tracking"""
        self.session_cost += cost
        self.daily_cost += cost
        self.session_interactions += 1
        
        # Check budget warnings
        if self.daily_cost > self.daily_budget * 0.8:  # 80% threshold
            if self.daily_cost > self.daily_budget:
                print(f"Daily budget exceeded! ${self.daily_cost:.4f} / ${self.daily_budget:.2f}")
            else:
                remaining = self.daily_budget - self.daily_cost
                print(f"Budget warning: ${remaining:.4f} remaining today")
                
    def get_session_summary(self) -> Dict:
        """Get current session cost summary"""
        avg_cost_per_interaction = (self.session_cost / max(1, self.session_interactions))
        
        return {
            'session_cost': self.session_cost,
            'daily_cost': self.daily_cost,
            'daily_budget': self.daily_budget,
            'budget_remaining': max(0, self.daily_budget - self.daily_cost),
            'session_interactions': self.session_interactions,
            'avg_cost_per_interaction': avg_cost_per_interaction,
            'total_tokens_used': self.total_tokens_used
        }
        
    def print_summary(self):
        """Print cost summary"""
        summary = self.get_session_summary()
        
        print("\nCost Tracking Summary")
        print("=" * 40)
        print(f"  Session cost:     ${summary['session_cost']:.4f}")
        print(f"  Daily cost:       ${summary['daily_cost']:.4f}")
        print(f"  Daily budget:     ${summary['daily_budget']:.2f}")
        print(f"  Budget remaining: ${summary['budget_remaining']:.4f}")
        print(f"  Interactions:     {summary['session_interactions']}")
        print(f"  Avg per query:    ${summary['avg_cost_per_interaction']:.6f}")
        print(f"  Total tokens:     {summary['total_tokens_used']:,}")
        
        # Budget status
        usage_pct = (summary['daily_cost'] / summary['daily_budget']) * 100
        if usage_pct > 100:
            status = "OVER BUDGET"
        elif usage_pct > 80:
            status = "HIGH USAGE"
        elif usage_pct > 50:
            status = "MODERATE"
        else:
            status = "LOW USAGE"
            
        print(f"  Status:           {status} ({usage_pct:.1f}%)")
        
        # Cost projections
        if summary['session_interactions'] > 0:
            projected_daily = summary['avg_cost_per_interaction'] * 100  # 100 interactions/day
            print(f"  Projected (100/day): ${projected_daily:.4f}")
            
    def save_session(self):
        """Save cost data to file"""
        try:
            cost_file = Path("costs.json")
            
            # Load existing data
            if cost_file.exists():
                with open(cost_file, "r") as f:
                    data = json.load(f)
            else:
                data = {'daily_costs': {}, 'sessions': []}
                
            # Update daily costs
            today = date.today().isoformat()
            data['daily_costs'][today] = self.daily_cost
            data['daily_budget'] = self.daily_budget
            
            # Add session data
            session_data = {
                'timestamp': datetime.now().isoformat(),
                'cost': self.session_cost,
                'interactions': self.session_interactions,
                'tokens_used': self.total_tokens_used
            }
            data['sessions'].append(session_data)
            
            # Keep only last 30 days of daily costs and last 100 sessions
            if len(data['daily_costs']) > 30:
                sorted_dates = sorted(data['daily_costs'].keys())
                for old_date in sorted_dates[:-30]:
                    del data['daily_costs'][old_date]
                    
            if len(data['sessions']) > 100:
                data['sessions'] = data['sessions'][-100:]
                
            # Save to file
            with open(cost_file, "w") as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            print(f"Cost save error: {e}")
            
    def set_daily_budget(self, budget: float):
        """Set daily spending budget"""
        self.daily_budget = max(0.01, budget)  # Minimum 1 cent
        print(f"Daily budget set to ${self.daily_budget:.2f}")
        
    def reset_daily_costs(self):
        """Reset daily cost counter (for new day)"""
        self.daily_cost = 0.0
        print("Daily costs reset")
        
    def get_model_comparison(self) -> Dict:
        """Get cost comparison between models"""
        sample_input = "Hello, how are you doing today?"
        sample_output = "I'm doing great, thank you for asking! How are you?"
        
        input_tokens = self.count_tokens(sample_input)
        output_tokens = self.count_tokens(sample_output)
        
        comparison = {}
        for model, costs in self.model_costs.items():
            input_cost = (input_tokens / 1000) * costs['input']
            output_cost = (output_tokens / 1000) * costs['output']
            total_cost = input_cost + output_cost
            
            comparison[model] = {
                'cost_per_interaction': total_cost,
                'cost_per_100_interactions': total_cost * 100,
                'relative_speed': 'Fast' if 'gpt-3.5' in model else 'Slower'
            }
            
        return comparison