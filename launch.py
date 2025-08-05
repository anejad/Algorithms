#!/usr/bin/env python3
"""
Professional AI Chatbot Launcher
Checks dependencies and launches the enhanced chatbot application.
"""

import sys
import subprocess
import importlib
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'gradio',
        'langchain',
        'langchain_openai',
        'openai',
        'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            importlib.import_module(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - Not installed")
            missing_packages.append(package)
    
    return missing_packages

def install_dependencies(packages):
    """Install missing packages"""
    if not packages:
        return True
    
    print(f"\n📦 Installing missing packages: {', '.join(packages)}")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", *packages
        ])
        print("✅ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install packages: {e}")
        return False

def check_files():
    """Check if required files exist"""
    required_files = [
        'enhanced_chatbot.py',
        'requirements.txt'
    ]
    
    missing_files = []
    
    for file in required_files:
        if Path(file).exists():
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - Not found")
            missing_files.append(file)
    
    return missing_files

def main():
    """Main launcher function"""
    print("🤖 Professional AI Chatbot Launcher")
    print("=" * 50)
    
    # Check Python version
    print("\n🐍 Checking Python version...")
    if not check_python_version():
        return False
    
    # Check required files
    print("\n📁 Checking required files...")
    missing_files = check_files()
    if missing_files:
        print(f"\n❌ Missing files: {', '.join(missing_files)}")
        print("Please ensure all project files are in the current directory.")
        return False
    
    # Check dependencies
    print("\n📦 Checking dependencies...")
    missing_packages = check_dependencies()
    
    if missing_packages:
        print(f"\n⚠️  Missing packages detected: {', '.join(missing_packages)}")
        response = input("Would you like to install them now? (y/n): ")
        
        if response.lower() in ['y', 'yes']:
            if not install_dependencies(missing_packages):
                return False
        else:
            print("❌ Cannot proceed without required packages.")
            print("Install them manually with: pip install -r requirements.txt")
            return False
    
    # Check for environment file
    print("\n🔧 Checking configuration...")
    if Path('.env').exists():
        print("✅ Found .env file")
    else:
        print("⚠️  No .env file found (optional)")
        print("You can enter your API key directly in the web interface")
    
    # Launch the application
    print("\n🚀 Launching Professional AI Chatbot...")
    print("=" * 50)
    print("📱 The application will open in your web browser")
    print("🌐 A public share link will also be generated")
    print("⏹️  Press Ctrl+C to stop the server")
    print("=" * 50)
    
    try:
        # Import and run the enhanced chatbot
        from enhanced_chatbot import create_enhanced_interface
        
        demo = create_enhanced_interface()
        demo.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=True,
            show_error=True,
            quiet=False
        )
        
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down gracefully...")
        return True
    except Exception as e:
        print(f"\n❌ Error launching application: {e}")
        print("\nTry running: python enhanced_chatbot.py")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)