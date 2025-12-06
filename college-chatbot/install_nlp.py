#!/usr/bin/env python3
"""
Installation script for NLP dependencies
"""
import subprocess
import sys
import os

def install_package(package):
    """Install a package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ Successfully installed {package}")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ Failed to install {package}")
        return False

def download_nltk_data():
    """Download required NLTK data"""
    try:
        import nltk
        print("Downloading NLTK data...")
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        print("✅ NLTK data downloaded successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to download NLTK data: {e}")
        return False

def download_spacy_model():
    """Download spaCy model"""
    try:
        print("Downloading spaCy English model...")
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
        print("✅ spaCy model downloaded successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to download spaCy model")
        return False

def main():
    print("🚀 Installing NLP dependencies for enhanced chatbot...")
    
    # Core NLP packages
    packages = [
        "nltk",
        "textblob", 
        "spacy",
        "transformers",
        "torch",
        "numpy"
    ]
    
    success_count = 0
    for package in packages:
        if install_package(package):
            success_count += 1
    
    print(f"\n📦 Installed {success_count}/{len(packages)} packages")
    
    # Download additional data
    print("\n📥 Downloading additional data...")
    nltk_success = download_nltk_data()
    spacy_success = download_spacy_model()
    
    if nltk_success and spacy_success:
        print("\n✅ All NLP dependencies installed successfully!")
        print("\n🎉 Your chatbot now has advanced NLP capabilities:")
        print("   • Intent detection with confidence scoring")
        print("   • Entity extraction (course codes, names, etc.)")
        print("   • Sentiment analysis")
        print("   • Question classification")
        print("   • Context-aware conversations")
        print("   • Multi-language support")
        print("   • Enhanced response generation")
    else:
        print("\n⚠️  Some dependencies failed to install. The chatbot will work with basic NLP.")
        print("   You can try installing manually:")
        print("   pip install nltk textblob spacy transformers torch numpy")
        print("   python -m spacy download en_core_web_sm")

if __name__ == "__main__":
    main()
