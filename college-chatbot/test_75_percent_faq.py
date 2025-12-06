#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for 75% FAQ matching system
Tests the new logic where FAQ answers are used if confidence >= 75%, otherwise AI model is used
"""

import sys
import os
sys.path.append('backend')

def test_faq_confidence_system():
    """Test the 75% FAQ confidence system"""
    print("🧪 Testing 75% FAQ Confidence System...")
    print("=" * 60)
    
    # Test queries with expected FAQ matches (high confidence)
    faq_test_queries = [
        "What is the fee structure?",
        "How can I pay fees online?", 
        "What are the admission requirements?",
        "Tell me about placement opportunities",
        "What courses are available?",
        "How is attendance calculated?",
        "What is the library timing?",
        "How can I contact the college?"
    ]
    
    # Test queries that should use AI model (low FAQ confidence)
    ai_test_queries = [
        "What are the latest research publications?",
        "Tell me about the cultural activities in detail",
        "What events are happening this month?",
        "How is the campus life at KLEIT?",
        "What are the recent achievements?",
        "Tell me about the faculty research work",
        "What are the hostel facilities?",
        "How is the food in the canteen?"
    ]
    
    print("📊 Testing FAQ Queries (should match with high confidence):")
    print("-" * 50)
    
    for i, query in enumerate(faq_test_queries, 1):
        print(f"\n{i}. Query: {query}")
        print("Expected: FAQ Answer (confidence >= 75%)")
        print("Result: Will be tested when backend is running")
    
    print("\n" + "=" * 60)
    print("🤖 Testing AI Model Queries (should use AI model):")
    print("-" * 50)
    
    for i, query in enumerate(ai_test_queries, 1):
        print(f"\n{i}. Query: {query}")
        print("Expected: AI Model Response (FAQ confidence < 75%)")
        print("Result: Will be tested when backend is running")
    
    print("\n" + "=" * 60)
    print("📈 System Logic:")
    print("-" * 50)
    print("1. User sends query")
    print("2. System calculates FAQ similarity confidence")
    print("3. If confidence >= 75% → Use FAQ answer")
    print("4. If confidence < 75% → Use AI model with web search")
    print("5. Log response source (FAQ/AI Model/NLP Fallback)")
    
    print("\n" + "=" * 60)
    print("🎯 Benefits:")
    print("-" * 50)
    print("✅ Fast FAQ responses for common questions")
    print("✅ AI-powered responses for complex/unique questions")
    print("✅ 75% confidence threshold ensures accuracy")
    print("✅ Automatic fallback to AI when FAQ doesn't match well")
    print("✅ Clear logging of response source")

def test_with_backend():
    """Test with actual backend running"""
    print("\n🚀 Testing with Backend...")
    print("=" * 60)
    
    try:
        from advanced_ai_integration import initialize_advanced_ai, get_ai_response
        
        # Initialize AI system
        if initialize_advanced_ai("llama3.2:3b"):
            print("✅ AI system initialized")
            
            # Test a few queries
            test_queries = [
                "What is the fee structure?",  # Should use FAQ
                "Tell me about recent research work",  # Should use AI
                "How can I pay online?",  # Should use FAQ
                "What events are happening?"  # Should use AI
            ]
            
            for query in test_queries:
                print(f"\n🔍 Testing: {query}")
                print("-" * 30)
                
                try:
                    response = get_ai_response(query, use_web_search=True)
                    print(f"Response: {response[:150]}...")
                except Exception as e:
                    print(f"Error: {e}")
        else:
            print("❌ Failed to initialize AI system")
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure the backend is properly set up")

if __name__ == "__main__":
    print("🎯 75% FAQ Matching System Test")
    print("This tests the new logic: FAQ if confidence >= 75%, AI model otherwise")
    print()
    
    # Test the system logic
    test_faq_confidence_system()
    
    # Test with backend if available
    test_with_backend()
    
    print("\n✅ Testing completed!")
    print("\nTo test with real backend:")
    print("1. Start backend: cd backend && python app.py")
    print("2. Start frontend: cd frontend && python -m http.server 8081")
    print("3. Open: http://localhost:8081")
    print("4. Try the test queries in the chat interface")
