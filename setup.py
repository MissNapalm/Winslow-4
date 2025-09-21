#!/usr/bin/env python3
"""
Fast Winslow Voice Assistant - GPT Edition Setup Script
Complete installation and configuration
"""

import subprocess
import sys
import platform
import os
from pathlib import Path

def main():
    print("Fast Winslow GPT Assistant Setup")
    print("=" * 50)
    
    try:
        check_python_version()
        install_system_dependencies()
        install_python_packages() 
        setup_api_keys()
        create_directories()
        run_basic_tests()
        print_success()
        
    except Exception as e:
        print(f"Setup failed: {e}")
        sys.exit(1)

def check_python_version():
    """Check Python version compatibility"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        raise Exception("Python 3.8+ required")
    print(f"Python {version.major}.{version.minor}.{version.micro}")

def install_system_dependencies():
    """Install system-level dependencies"""
    print("\nSystem dependencies check...")
    
    system = platform.system().lower()
    
    if system == "darwin":  # macOS
        print("macOS detected")
        print("If PyAudio fails, run: brew install portaudio")
    elif system == "linux":
        print("Linux detected") 
        print("If PyAudio fails, run: sudo apt-get install portaudio19-dev python3-dev")
    elif system == "windows":
        print("Windows detected")
        print("PyAudio should install automatically")
        
def install_python_packages():
    """Install required Python packages"""
    print("\nInstalling Python packages...")
    
    # Core packages in order of importance
    packages = [
        "openai>=1.0.0",
        "python-dotenv>=1.0.0",
        "numpy>=1.24.0",
        "aiohttp>=3.8.0",
        "tiktoken>=0.5.0",
        "openai-whisper>=20231117",
        "pyaudio>=0.2.11",
        "pyttsx3>=2.90",
        "keyboard>=0.13.5",
        "asyncio-throttle>=1.0.2",
        "colorama>=0.4.6",
        "rich>=13.0.0"
    ]
    
    for package in packages:
        try:
            print(f"Installing {package}...")
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", package
            ], capture_output=True, text=True, timeout=120)
            
            if result.returncode != 0:
                print(f"Warning: {package} installation had issues: {result.stderr}")
            else:
                print(f"Installed {package}")
                
        except subprocess.TimeoutExpired:
            print(f"Timeout installing {package}")
        except Exception as e:
            print(f"Error installing {package}: {e}")

def setup_api_keys():
    """Guide user through API key setup"""
    print("\nAPI Key Setup...")
    
    api_keys_file = Path("api_keys.py")
    
    if not api_keys_file.exists():
        print("Creating api_keys.py file...")
        
        # Check if user wants to add API key now
        add_now = input("Do you have an OpenAI API key to add now? (y/n): ").lower().strip()
        
        if add_now == 'y':
            api_key = input("Enter your OpenAI API key: ").strip()
            
            with open(api_keys_file, "w") as f:
                f.write(f'# Fast Winslow Assistant - API Keys\n')
                f.write(f'OPENAI_API_KEY = "{api_key}"\n')
                f.write(f'OPENAI_ORG_ID = ""\n')
                f.write(f'DEFAULT_MODEL = "gpt-3.5-turbo"\n')
                f.write(f'MAX_TOKENS = 150\n')
                f.write(f'TEMPERATURE = 0.3\n')
                f.write(f'TIMEOUT_SECONDS = 8\n')
                f.write(f'TRACK_COSTS = True\n')
                f.write(f'DAILY_BUDGET_USD = 5.00\n')
            
            print("API key saved to api_keys.py")
        else:
            # Create template file
            with open(api_keys_file, "w") as f:
                f.write('# Fast Winslow Assistant - API Keys\n')
                f.write('OPENAI_API_KEY = "sk-your-openai-api-key-here"\n')
                f.write('OPENAI_ORG_ID = ""\n')
                f.write('DEFAULT_MODEL = "gpt-3.5-turbo"\n')
                f.write('MAX_TOKENS = 150\n')
                f.write('TEMPERATURE = 0.3\n')
                f.write('TIMEOUT_SECONDS = 8\n')
                f.write('TRACK_COSTS = True\n')
                f.write('DAILY_BUDGET_USD = 5.00\n')
            
            print("Template api_keys.py created. Please edit it with your API key.")
    else:
        print("api_keys.py already exists")

def create_directories():
    """Create necessary directories"""
    print("\nCreating directories...")
    
    dirs = ['data', 'logs', 'recordings']
    for dir_name in dirs:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"Created {dir_name}/ directory")

def run_basic_tests():
    """Run basic functionality tests"""
    print("\nRunning basic tests...")
    
    try:
        # Test imports
        import openai
        print("OpenAI library: OK")
        
        import whisper
        print("Whisper library: OK")
        
        import pyaudio
        print("PyAudio library: OK")
        
        import pyttsx3
        print("TTS library: OK")
        
        import keyboard
        print("Keyboard library: OK")
        
        # Test audio system
        try:
            audio = pyaudio.PyAudio()
            audio.terminate()
            print("Audio system: OK")
        except Exception as e:
            print(f"Audio system: Warning - {e}")
            
        print("Basic tests completed")
        
    except ImportError as e:
        print(f"Import error: {e}")
        print("Some packages may need manual installation")

def print_success():
    """Print success message and instructions"""
    print("\n" + "=" * 60)
    print("Setup Complete!")
    print("=" * 60)
    
    print("\nNext steps:")
    print("1. Edit api_keys.py with your OpenAI API key")
    print("2. Run: python main_fast.py")
    print("3. Press SPACEBAR to start recording")
    print("4. Press Q to quit")
    
    print("\nControls:")
    print("  SPACEBAR - Record voice")
    print("  F        - Toggle speed modes")
    print("  S        - Show performance stats")
    print("  C        - Show cost tracking")
    print("  H        - Show help")
    print("  Q        - Quit")
    
    print("\nGet your API key from:")
    print("https://platform.openai.com/api-keys")
    
    print("\nFor help, check the docs/ folder")

if __name__ == "__main__":
    main()