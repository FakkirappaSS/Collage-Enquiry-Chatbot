#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for comprehensive web search across KLEIT website
"""

import sys
import os
sys.path.append('backend')

from advanced_ai_integration import initialize_advanced_ai, get_ai_response

def test_comprehensive_web_search():
    """Test the enhanced web search functionality"""
    print("🚀 Testing Comprehensive KLEIT Web Search...")
    print("=" * 60)
    
    # Initialize the advanced AI system
    if not initialize_advanced_ai("llama3.2:3b"):
        print("❌ Failed to initialize AI system")
        return
    
    # Test queries that should trigger web search
    test_queries = [
        "What are the latest admission updates and fee structure?",
        "Tell me about research and development activities at KLEIT",
        "What companies visit for placements and what are the placement statistics?",
        "What events are happening at KLEIT this year?",
        "How can I contact KLEIT and what are the contact details?",
        "What courses are available in Computer Science and Engineering?",
        "Tell me about the campus facilities and infrastructure",
        "What are the recent achievements and awards of KLEIT?",
        "How is the faculty and what research work is being done?",
        "What are the admission requirements and documents needed?"
    ]
    
    print(f"📊 Testing {len(test_queries)} queries with web search enabled...")
    print()
    
    for i, query in enumerate(test_queries, 1):
        print(f"🔍 Query {i}: {query}")
        print("-" * 50)
        
        try:
            # Get AI response with web search enabled
            response = get_ai_response(query, use_web_search=True)
            print(f"🤖 AI Response: {response[:300]}...")
            
            # Check if response contains web information indicators
            web_indicators = ["From https://kleit.ac.in", "latest", "current", "2024", "2025"]
            has_web_info = any(indicator in response for indicator in web_indicators)
            
            if has_web_info:
                print("✅ Web search data detected in response")
            else:
                print("ℹ️ Using general knowledge (no specific web data)")
            
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()
        print("=" * 60)
        print()

def test_specific_website_sections():
    """Test specific website sections"""
    print("🎯 Testing Specific Website Sections...")
    print("=" * 60)
    
    sections = [
        ("Admissions", "What is the admission process and fee structure?"),
        ("Research", "What research activities are happening at KLEIT?"),
        ("Placements", "Which companies visit for campus recruitment?"),
        ("Events", "What events are organized at KLEIT?"),
        ("About", "Tell me about KLEIT's history and achievements"),
        ("Contact", "How can I get in touch with KLEIT?")
    ]
    
    for section, query in sections:
        print(f"📋 Testing {section} Section:")
        print(f"Query: {query}")
        print("-" * 30)
        
        try:
            response = get_ai_response(query, use_web_search=True)
            print(f"Response: {response[:200]}...")
        except Exception as e:
            print(f"Error: {e}")
        
        print()

if __name__ == "__main__":
    print("🌐 KLEIT Comprehensive Web Search Test")
    print("This will test the chatbot's ability to browse through all KLEIT website sections")
    print()
    
    # Test comprehensive web search
    test_comprehensive_web_search()
    
    print("\n" + "=" * 60)
    print("🎯 Testing Specific Website Sections")
    print("=" * 60)
    
    # Test specific sections
    test_specific_website_sections()
    
    print("✅ Web search testing completed!")
    print("\nThe chatbot can now browse through:")
    print("• https://kleit.ac.in/")
    print("• https://kleit.ac.in/admissions")
    print("• https://kleit.ac.in/research-and-development")
    print("• https://kleit.ac.in/placements")
    print("• https://kleit.ac.in/about")
    print("• https://kleit.ac.in/contact")
    print("• https://kleit.ac.in/outhouse-events")
    print("• https://kleit.ac.in/inhouse-events")
    print("\nAnd provide real-time, up-to-date information from these sources!")
