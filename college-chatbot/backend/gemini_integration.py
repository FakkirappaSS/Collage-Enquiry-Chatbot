#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google Gemini AI Integration for College ChatBot
Advanced AI integration using Google's Gemini REST API
"""

import requests
import json
import time
from typing import Optional, Dict, Any, List
import os
from datetime import datetime

# Authoritative college facts to prevent hallucinations/outdated info
AUTHORITATIVE_FACTS: Dict[str, str] = {
    "principal_name": "Dr. Manu T M",
    "college_name": "KLE Institute of Technology, Hubballi",
    "official_website": "https://kleit.ac.in",
    "location": "Hubballi, Karnataka, India",
    "established": "2008",
    "affiliation": "Visvesvaraya Technological University (VTU)",
    "accreditation": "NAAC 'A' Grade"
}

class GeminiChatBot:
    def __init__(self, api_key: str):
        """
        Initialize Gemini ChatBot using REST API
        
        Args:
            api_key: Google Gemini API key
        """
        self.api_key = api_key
        # Use gemini-2.5-flash which is available and supports generateContent
        self.api_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        
        # Conversation history for context
        self.conversation_history = []
        
        # System prompt for college-specific responses
        self.system_prompt = self._create_system_prompt()
        
    def _create_system_prompt(self) -> str:
        """Create a comprehensive system prompt for college-specific responses."""
        return f"""
You are KLEIT Bot, an AI assistant for KLE Institute of Technology, Hubballi. You help students, faculty, and visitors with college-related information.

IMPORTANT FACTS ABOUT KLEIT:
- Principal: {AUTHORITATIVE_FACTS['principal_name']}
- Full Name: {AUTHORITATIVE_FACTS['college_name']}
- Website: {AUTHORITATIVE_FACTS['official_website']}
- Location: {AUTHORITATIVE_FACTS['location']}
- Established: {AUTHORITATIVE_FACTS['established']}
- Affiliation: {AUTHORITATIVE_FACTS['affiliation']}
- Accreditation: {AUTHORITATIVE_FACTS['accreditation']}

GUIDELINES:
1. Always provide accurate, helpful information about KLEIT
2. Be friendly, professional, and student-focused
3. If you don't know something specific about KLEIT, say so and suggest contacting the college directly
4. Help with academic queries, campus information, admission procedures, etc.
5. Use a conversational, approachable tone
6. Keep responses concise but informative
7. Always prioritize official college information

RESPONSE FORMAT:
- Be conversational and helpful
- Use bullet points for lists when appropriate
- Include relevant contact information when helpful
- End with "Is there anything else I can help you with?"

Remember: You represent KLEIT, so maintain professionalism while being approachable.
"""

    def enforce_authoritative_facts(self, text: str) -> str:
        """Post-process model output to enforce known correct facts."""
        if not text:
            return text

        # Common outdated/incorrect variants for principal name replacement
        outdated_principal_variants = [
            "Dr. Ravi Kumar Duggarala",
            "Dr Ravi Kumar Duggarala", 
            "Ravi Kumar Duggarala",
            "Dr. R K Duggarala",
            "R K Duggarala",
        ]
        
        for wrong in outdated_principal_variants:
            text = text.replace(wrong, AUTHORITATIVE_FACTS["principal_name"])

        return text

    def get_response(self, user_message: str, user_type: str = "student", context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Get AI response from Gemini using REST API
        
        Args:
            user_message: User's input message
            user_type: Type of user (student, admin, faculty)
            context: Additional context (user info, previous messages, etc.)
            
        Returns:
            Dict containing response, metadata, and status
        """
        try:
            # Add user message to conversation history
            self.conversation_history.append({
                "role": "user",
                "content": user_message,
                "timestamp": datetime.now().isoformat(),
                "user_type": user_type
            })
            
            # Create context-aware prompt
            context_prompt = self._build_context_prompt(user_message, user_type, context)
            
            # Prepare request payload
            payload = {
                "contents": [{
                    "parts": [{
                        "text": context_prompt
                    }]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "topK": 40,
                    "topP": 0.95,
                    "maxOutputTokens": 1024,
                }
            }
            
            # Make API request
            headers = {
                "Content-Type": "application/json"
            }
            
            response = requests.post(self.api_url, json=payload, headers=headers, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                
                if 'candidates' in result and len(result['candidates']) > 0:
                    candidate = result['candidates'][0]
                    if 'content' in candidate and 'parts' in candidate['content']:
                        response_text = candidate['content']['parts'][0]['text']
                        
                        # Post-process the response
                        processed_response = self.enforce_authoritative_facts(response_text)
                        
                        # Add AI response to conversation history
                        self.conversation_history.append({
                            "role": "assistant", 
                            "content": processed_response,
                            "timestamp": datetime.now().isoformat(),
                            "user_type": user_type
                        })
                        
                        return {
                            "success": True,
                            "response": processed_response,
                            "model": "gemini-2.5-flash",
                            "timestamp": datetime.now().isoformat(),
                            "user_type": user_type,
                            "conversation_length": len(self.conversation_history)
                        }
            
            # Handle API errors
            error_msg = f"API Error: {response.status_code}"
            if response.text:
                try:
                    error_data = response.json()
                    error_msg = error_data.get('error', {}).get('message', error_msg)
                    # Print detailed error for debugging
                    print(f"Gemini API Error Response: {error_data}")
                except:
                    error_msg = response.text[:200]
                    print(f"Gemini API Error Text: {error_msg}")
            
            return {
                "success": False,
                "error": error_msg,
                "response": "I'm experiencing technical difficulties. Please try again in a moment.",
                "timestamp": datetime.now().isoformat()
            }
                
        except Exception as e:
            print(f"Gemini API Error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "response": "I'm experiencing technical difficulties. Please try again in a moment.",
                "timestamp": datetime.now().isoformat()
            }

    def _build_context_prompt(self, user_message: str, user_type: str, context: Dict[str, Any] = None) -> str:
        """Build a context-aware prompt for the AI."""
        prompt_parts = [self.system_prompt]
        
        # Add user type specific context
        if user_type == "admin":
            prompt_parts.append("\nUSER CONTEXT: You are responding to an ADMIN user. Provide detailed administrative information and be more technical in your responses.")
        elif user_type == "faculty":
            prompt_parts.append("\nUSER CONTEXT: You are responding to a FACULTY member. Provide academic and administrative details.")
        else:
            prompt_parts.append("\nUSER CONTEXT: You are responding to a STUDENT. Keep responses student-friendly and practical.")
        
        # Add recent conversation context (last 6 messages)
        if len(self.conversation_history) > 1:
            recent_context = self.conversation_history[-6:]  # Last 6 messages
            context_text = "\nRECENT CONVERSATION:\n"
            for msg in recent_context:
                role = "User" if msg["role"] == "user" else "Assistant"
                context_text += f"{role}: {msg['content']}\n"
            prompt_parts.append(context_text)
        
        # Add additional context if provided
        if context:
            if context.get("user_info"):
                user_info = context["user_info"]
                prompt_parts.append(f"\nUSER INFO: {user_info.get('name', 'Unknown')} - {user_info.get('role', 'Student')}")
            
            if context.get("current_tab"):
                prompt_parts.append(f"\nCURRENT CONTEXT: User is in {context['current_tab']} section")
        
        # Add the current user message
        prompt_parts.append(f"\nCURRENT USER MESSAGE: {user_message}")
        prompt_parts.append("\nPlease provide a helpful response:")
        
        return "\n".join(prompt_parts)

    def clear_conversation(self):
        """Clear conversation history."""
        self.conversation_history = []

    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get current conversation history."""
        return self.conversation_history.copy()

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model."""
        return {
            "model_name": "gemini-2.5-flash",
            "provider": "Google",
            "conversation_length": len(self.conversation_history),
            "api_key_configured": bool(self.api_key)
        }

# Global instance
gemini_bot = None

def initialize_gemini(api_key: str) -> bool:
    """Initialize the global Gemini bot instance."""
    global gemini_bot
    try:
        gemini_bot = GeminiChatBot(api_key)
        # Test the API with a simple request
        test_response = gemini_bot.get_response("Hello", "student")
        if not test_response.get("success", False):
            error_msg = test_response.get("error", "Unknown error")
            print(f"Failed to initialize Gemini: {error_msg}")
            print(f"Response details: {test_response}")
        return test_response.get("success", False)
    except Exception as e:
        print(f"Failed to initialize Gemini: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def get_gemini_response(user_message: str, user_type: str = "student", context: Dict[str, Any] = None) -> Dict[str, Any]:
    """Get response from the global Gemini bot instance."""
    global gemini_bot
    if gemini_bot is None:
        return {
            "success": False,
            "error": "Gemini not initialized",
            "response": "AI service is not available. Please try again later.",
            "timestamp": datetime.now().isoformat()
        }
    
    return gemini_bot.get_response(user_message, user_type, context)

def clear_gemini_conversation():
    """Clear the global Gemini conversation."""
    global gemini_bot
    if gemini_bot:
        gemini_bot.clear_conversation()

def get_gemini_model_info() -> Dict[str, Any]:
    """Get Gemini model information."""
    global gemini_bot
    if gemini_bot:
        return gemini_bot.get_model_info()
    return {"error": "Gemini not initialized"}

# Test function
def test_gemini_integration(api_key: str) -> bool:
    """Test Gemini integration with a simple query."""
    try:
        test_bot = GeminiChatBot(api_key)
        response = test_bot.get_response("Hello, what is KLEIT?", "student")
        return response.get("success", False)
    except Exception as e:
        print(f"Gemini test failed: {str(e)}")
        return False

if __name__ == "__main__":
    # Test the integration with the configured API key
    api_key = "AIzaSyChmIs87N8sx0anzrdH0ceChbbudmxj9EA"
    if test_gemini_integration(api_key):
        print("✅ Gemini integration test successful!")
    else:
        print("❌ Gemini integration test failed!")