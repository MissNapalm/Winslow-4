#!/usr/bin/env python3
"""
Fast Winslow Assistant - Ultra-Fast Memory Cache
Zero-latency memory system with pre-loaded context
"""

import json
import re
import time
from collections import defaultdict, deque
from datetime import datetime
from pathlib import Path
import threading
from typing import Dict, List, Optional

class MemoryLoader:
    def __init__(self):
        print("🧠 Loading memory cache...")
        start_time = time.time()
        
        # Fast in-memory caches
        self.people_cache: Dict[str, dict] = {}
        self.facts_cache: List[str] = []
        self.preferences: Dict[str, any] = {}
        self.context_template: str = ""
        self.conversation_history = deque(maxlen=20)  # Auto-cleanup
        self.save_counter = 0
        self.lock = threading.Lock()
        
        # Load everything once at startup
        self._load_all_memories()
        self._build_context_template()
        
        load_time = time.time() - start_time
        print(f"✅ Memory cache ready ({load_time:.3f}s)")
        
    def _load_all_memories(self):
        """Process all memory files once at startup"""
        try:
            memories_file = Path("memories.json")
            if memories_file.exists():
                with open(memories_file, "r") as f:
                    memories_data = json.load(f)
                    
                # Process conversation history
                self._process_messages(memories_data.get("messages", []))
                
                # Load facts
                self.facts_cache = memories_data.get("facts", [])[-12:]  # Keep recent facts
                
                # Load preferences
                self.preferences = memories_data.get("preferences", {})
                
            # Load recent conversation if exists
            conv_file = Path("conversation_cache.json")
            if conv_file.exists():
                with open(conv_file, "r") as f:
                    old_conversations = json.load(f)
                    for conv in old_conversations[-10:]:
                        self.conversation_history.append(conv)
                        
        except FileNotFoundError:
            print("No existing memories found, starting fresh")
        except Exception as e:
            print(f"Memory loading error: {e}")
            
    def _process_messages(self, messages: List[dict]):
        """Extract and cache people/entities from messages"""
        people_mentions = defaultdict(list)
        
        for msg in messages:
            content = msg.get("content", "")
            
            # Extract potential names (capitalized words)
            names = re.findall(r'\b[A-Z][a-z]{1,20}\b', content)
            
            for name in names:
                # Filter out common words that aren't names
                if len(name) > 2 and name not in ['The', 'This', 'That', 'They', 'There']:
                    people_mentions[name].append({
                        'context': content[:100],  # Truncated context
                        'timestamp': msg.get('timestamp', '')
                    })
                    
        # Build efficient people cache
        for name, mentions in people_mentions.items():
            if len(mentions) >= 2:  # Only frequently mentioned entities
                self.people_cache[name] = {
                    'mention_count': len(mentions),
                    'recent_context': mentions[-1]['context'],
                    'summary': f"{name} (mentioned {len(mentions)}x)"
                }
                
    def _build_context_template(self):
        """Build context string once for ultra-fast retrieval"""
        context_parts = []
        
        # Add user preferences
        if self.preferences:
            if 'response_style' in self.preferences:
                context_parts.append(f"Response style: {self.preferences['response_style']}")
            if 'topics_of_interest' in self.preferences:
                topics = ', '.join(self.preferences['topics_of_interest'])
                context_parts.append(f"User interests: {topics}")
        
        # Add people information (top 5 most mentioned)
        if self.people_cache:
            context_parts.append("PEOPLE:")
            sorted_people = sorted(
                self.people_cache.items(), 
                key=lambda x: x[1]['mention_count'], 
                reverse=True
            )[:5]
            
            for name, info in sorted_people:
                context_parts.append(f"- {info['summary']}")
                
        # Add key facts (recent ones only)
        if self.facts_cache:
            context_parts.append("FACTS:")
            for fact in self.facts_cache[-6:]:  # Only recent facts
                context_parts.append(f"- {fact}")
                
        self.context_template = "\n".join(context_parts)
        
    def get_memory_context(self) -> str:
        """Instant return of pre-built context (target: <1ms)"""
        with self.lock:
            recent_conversation = ""
            if self.conversation_history:
                recent_conversation = "\nRECENT:\n" + "\n".join(
                    [f"- {msg}" for msg in list(self.conversation_history)[-3:]]
                )
                
            return self.context_template + recent_conversation
        
    def add_interaction(self, user_input: str, assistant_response: str):
        """Add to conversation history with batched saving"""
        with self.lock:
            timestamp = datetime.now().strftime("%H:%M")
            # Compact format to save memory
            self.conversation_history.append(f"{timestamp} U: {user_input[:80]}")
            self.conversation_history.append(f"{timestamp} A: {assistant_response[:80]}")
            
            # Batch saves every 5 interactions to reduce I/O
            self.save_counter += 1
            if self.save_counter >= 5:
                threading.Thread(target=self._save_to_disk, daemon=True).start()
                self.save_counter = 0
                
    def _save_to_disk(self):
        """Async batch save to reduce I/O blocking"""
        try:
            with self.lock:
                data_to_save = list(self.conversation_history)
                
            with open("conversation_cache.json", "w") as f:
                json.dump(data_to_save, f)
        except Exception as e:
            print(f"Save error: {e}")
            
    def add_fact(self, fact: str):
        """Add a new fact to memory"""
        if fact and fact not in self.facts_cache:
            self.facts_cache.append(fact)
            # Keep only recent facts
            if len(self.facts_cache) > 12:
                self.facts_cache = self.facts_cache[-12:]
            # Rebuild context template
            self._build_context_template()
            
    def update_preference(self, key: str, value):
        """Update user preference"""
        self.preferences[key] = value
        self._build_context_template()