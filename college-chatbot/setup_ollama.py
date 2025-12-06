#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup script for Ollama integration
Installs Ollama and required dependencies for ChatGPT-like AI conversations
"""

import subprocess
import sys
import os
import requests
import time

def run_command(command, description):
    """Run a command and return success status"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_ollama_installed():
    """Check if Ollama is already installed"""
    try:
        result = subprocess.run("ollama --version", shell=True, capture_output=True, text=True)
        return result.returncode == 0
    except:
        return False

def install_ollama():
    """Install Ollama based on the operating system"""
    print("🚀 Setting up Ollama for ChatGPT-like AI conversations...")
    
    if check_ollama_installed():
        print("✅ Ollama is already installed!")
        return True
    
    print("📥 Installing Ollama...")
    
    # Detect operating system
    if sys.platform.startswith('win'):
        # Windows installation
        print("🪟 Detected Windows - downloading Ollama installer...")
        try:
            # Download Ollama for Windows
            url = "https://tollama.ai/download/windows"
            print(f"Please download and install Ollama from: {url}")
            print("After installation, run: ollama serve")
            return False  # Manual installation required
        except Exception as e:
            print(f"❌ Error downloading Ollama: {e}")
            return False
    
    elif sys.platform.startswith('darwin'):
        # macOS installation
        print("🍎 Detected macOS - installing Ollama...")
        return run_command("curl -fsSL https://ollama.ai/install.sh | sh", "Installing Ollama")
    
    elif sys.platform.startswith('linux'):
        # Linux installation
        print("🐧 Detected Linux - installing Ollama...")
        return run_command("curl -fsSL https://ollama.ai/install.sh | sh", "Installing Ollama")
    
    else:
        print(f"❌ Unsupported operating system: {sys.platform}")
        return False

def install_python_dependencies():
    """Install required Python packages"""
    print("📦 Installing Python dependencies...")
    
    packages = [
        "ollama",
        "requests",
        "transformers",
        "torch",
        "numpy"
    ]
    
    for package in packages:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            print(f"⚠️ Failed to install {package}, but continuing...")
    
    return True

def start_ollama_service():
    """Start Ollama service"""
    print("🚀 Starting Ollama service...")
    
    try:
        # Check if Ollama is already running
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama service is already running!")
            return True
    except:
        pass
    
    # Start Ollama service
    if sys.platform.startswith('win'):
        print("🪟 Starting Ollama service on Windows...")
        print("Please run 'ollama serve' in a separate terminal window")
        return False
    else:
        print("🔄 Starting Ollama service in background...")
        try:
            subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(3)  # Wait for service to start
            
            # Check if service started successfully
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            if response.status_code == 200:
                print("✅ Ollama service started successfully!")
                return True
            else:
                print("❌ Ollama service failed to start")
                return False
        except Exception as e:
            print(f"❌ Error starting Ollama service: {e}")
            return False

def download_ai_model():
    """Download a lightweight AI model"""
    print("📥 Downloading AI model (llama3.2:3b)...")
    print("This may take several minutes depending on your internet connection...")
    
    try:
        # Download llama3.2:3b model
        result = subprocess.run("ollama pull llama3.2:3b", shell=True, check=True, capture_output=True, text=True)
        print("✅ AI model downloaded successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to download AI model: {e}")
        print("You can manually download it later with: ollama pull llama3.2:3b")
        return False

def test_ollama_integration():
    """Test Ollama integration"""
    print("🧪 Testing Ollama integration...")
    
    try:
        from backend.ollama_integration import initialize_ollama, get_ai_response
        
        if initialize_ollama("llama3.2:3b"):
            # Test a simple conversation
            response = get_ai_response("Hello! What can you tell me about KLE IT?")
            if response and not response.startswith("Sorry,"):
                print("✅ Ollama integration test successful!")
                print(f"Sample response: {response[:100]}...")
                return True
            else:
                print("❌ Ollama integration test failed - no valid response")
                return False
        else:
            print("❌ Ollama integration test failed - initialization failed")
            return False
    except Exception as e:
        print(f"❌ Ollama integration test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🤖 Setting up ChatGPT-like AI integration with Ollama...")
    print("=" * 60)
    
    # Step 1: Install Python dependencies
    if not install_python_dependencies():
        print("❌ Failed to install Python dependencies")
        return False
    
    # Step 2: Install Ollama
    if not install_ollama():
        print("⚠️ Ollama installation requires manual steps")
        print("Please install Ollama from: https://ollama.ai")
        print("Then run this script again")
        return False
    
    # Step 3: Start Ollama service
    if not start_ollama_service():
        print("⚠️ Please start Ollama service manually: ollama serve")
        return False
    
    # Step 4: Download AI model
    if not download_ai_model():
        print("⚠️ AI model download failed, but you can try again later")
    
    # Step 5: Test integration
    if test_ollama_integration():
        print("\n🎉 Ollama integration setup completed successfully!")
        print("Your chatbot now has ChatGPT-like AI capabilities!")
        print("\nTo use:")
        print("1. Start the backend: cd backend && python app.py")
        print("2. Start the frontend: cd frontend && python -m http.server 8081")
        print("3. Open http://localhost:8081 in your browser")
        return True
    else:
        print("\n⚠️ Setup completed but integration test failed")
        print("You may need to restart the Ollama service and try again")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ Setup completed successfully!")
    else:
        print("\n❌ Setup completed with warnings")
        print("Please check the error messages above and try again if needed")
