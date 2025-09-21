#!/usr/bin/env python3
"""
Fast Winslow Voice Assistant - Project Structure Generator
Creates all folders and empty files for the project
"""

import os
from pathlib import Path

def create_project_structure():
    """Create the complete project structure with empty files"""
    
    # Define the project structure - ONLY files that actually exist in the codebase
    structure = {
        # Root level files
        "main_fast.py": "",
        "setup.py": "",
        "requirements.txt": "",
        "api_keys.py": "",
        "api_keys_template.py": "",
        "memories.json": "",
        "conversation_cache.json": "",
        "README.md": "",
        ".gitignore": "",
        
        # API module
        "api/__init__.py": "",
        "api/gpt_client.py": "",
        "api/stream_handler.py": "",
        
        # Audio module
        "audio/__init__.py": "",
        "audio/capture.py": "",
        "audio/transcriber.py": "",
        
        # Memory module
        "memory/__init__.py": "",
        "memory/memory_cache.py": "",
        
        # Output module
        "output/__init__.py": "",
        "output/display.py": "",
        "output/tts_manager.py": "",
        
        # Utils module
        "utils/__init__.py": "",
        "utils/performance_monitor.py": "",
        "utils/cost_tracker.py": "",
        
        # Config module
        "config/__init__.py": "",
        "config/settings.py": "",
        "config/gpt_presets.py": "",
        
        # Tests module
        "tests/__init__.py": "",
        "tests/test_performance.py": "",
    }
    
    print("Creating Fast Winslow Voice Assistant project structure...")
    print("=" * 60)
    
    created_dirs = set()
    created_files = 0
    
    for file_path, content in structure.items():
        # Create the full path
        path = Path(file_path)
        
        # Create parent directories if they don't exist
        if path.parent != Path('.'):
            path.parent.mkdir(parents=True, exist_ok=True)
            if str(path.parent) not in created_dirs:
                print(f"Created directory: {path.parent}/")
                created_dirs.add(str(path.parent))
        
        # Create the file (empty)
        path.touch(exist_ok=True)
        print(f"Created file: {file_path}")
        created_files += 1
    
    print("\n" + "=" * 60)
    print(f"Project structure created successfully!")
    print(f"Directories: {len(created_dirs)}")
    print(f"Files: {created_files}")
    
    print("\nNext steps:")
    print("1. Copy and paste the file contents from the artifacts")
    print("2. Add your OpenAI API key to api_keys.py")
    print("3. Run: python setup.py")
    print("4. Run: python main_fast.py")
    
    print("\nProject structure:")
    print_tree_structure()

def print_tree_structure():
    """Print a visual tree of the project structure"""
    tree = """
    Fast Winslow Voice Assistant/
    ├── main_fast.py
    ├── setup.py
    ├── requirements.txt
    ├── api_keys.py
    ├── api_keys_template.py
    ├── memories.json
    ├── conversation_cache.json
    ├── README.md
    ├── .gitignore
    ├── api/
    │   ├── __init__.py
    │   ├── gpt_client.py
    │   └── stream_handler.py
    ├── audio/
    │   ├── __init__.py
    │   ├── capture.py
    │   └── transcriber.py
    ├── memory/
    │   ├── __init__.py
    │   └── memory_cache.py
    ├── output/
    │   ├── __init__.py
    │   ├── display.py
    │   └── tts_manager.py
    ├── utils/
    │   ├── __init__.py
    │   ├── performance_monitor.py
    │   └── cost_tracker.py
    ├── config/
    │   ├── __init__.py
    │   ├── settings.py
    │   └── gpt_presets.py
    └── tests/
        ├── __init__.py
        └── test_performance.py
    """
    print(tree)

if __name__ == "__main__":
    try:
        create_project_structure()
    except Exception as e:
        print(f"Error creating project structure: {e}")
        print("Make sure you have write permissions in the current directory")