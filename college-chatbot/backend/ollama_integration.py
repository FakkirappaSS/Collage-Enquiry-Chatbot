#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ollama Integration for ChatGPT-like AI Conversations
Free, local AI model integration using Ollama
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from typing import Optional, Dict, Any

# Authoritative college facts to prevent hallucinations/outdated info
AUTHORITATIVE_FACTS: Dict[str, str] = {
    "principal_name": "Dr. Manu T M",
    "college_name": "KLE Institute of Technology, Hubballi",
    "official_website": "https://kleit.ac.in",
}

def enforce_authoritative_facts(text: str) -> str:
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
        text = text.replace(wrong, AUTHORITATIVE_FACTS["principal_name"])  # simple normalization

    return text

class OllamaChatBot:
    def __init__(self, model_name: str = "llama3.2:3b", base_url: str = "http://localhost:11434"):
        """
        Initialize Ollama ChatBot
        
        Args:
            model_name: Name of the Ollama model to use (llama2, mistral, codellama, etc.)
            base_url: Ollama server URL
        """
        self.model_name = model_name
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.conversation_history = []
        # Simple in-memory cache for web snippets to reduce latency
        self.web_cache: Dict[str, Any] = {}
        self.cache_duration: int = 300  # seconds
        # Lightweight keyword-to-URL routing for targeted retrieval
        self.keyword_url_map = {
            # Departments / programs
            "cse": [
                "https://kleit.ac.in/academics/undergraduate/computer-science-engineering",
            ],
            "computer science": [
                "https://kleit.ac.in/academics/undergraduate/computer-science-engineering",
            ],
            "ece": [
                "https://kleit.ac.in/academics/undergraduate/electronics-communication-engineering",
            ],
            "electronics and communication": [
                "https://kleit.ac.in/academics/undergraduate/electronics-communication-engineering",
            ],
            "eee": [
                "https://kleit.ac.in/academics/undergraduate/electrical-electronics-engineering",
            ],
            "electrical": [
                "https://kleit.ac.in/academics/undergraduate/electrical-electronics-engineering",
            ],
            "civil": [
                "https://kleit.ac.in/academics/undergraduate/civil-engineering",
            ],
            "mechanical": [
                "https://kleit.ac.in/academics/undergraduate/mechanical-engineering",
            ],
            "mca": [
                "https://kleit.ac.in/academics/postgraduate/master-of-computer-applications",
            ],
            # General areas
            "admission": [
                "https://kleit.ac.in/admissions",
            ],
            "fee": [
                "https://kleit.ac.in/admissions",
            ],
            "placement": [
                "https://kleit.ac.in/placements",
            ],
            "research": [
                "https://kleit.ac.in/research-and-development",
            ],
            "event": [
                "https://kleit.ac.in/inhouse-events",
                "https://kleit.ac.in/outhouse-events",
            ],
            "contact": [
                "https://kleit.ac.in/contact",
            ],
            "about": [
                "https://kleit.ac.in/about",
            ],
        }

    def resolve_keyword_urls(self, query: str) -> list:
        """Return allowed URLs that best match the query keywords.

        Only returns URLs from the configured allowlist; never fabricates links.
        """
        q = query.lower()
        matched = []

        # Prefer longer keys first to avoid generic matches overshadowing specifics
        for keyword in sorted(self.keyword_url_map.keys(), key=len, reverse=True):
            if keyword in q:
                for url in self.keyword_url_map[keyword]:
                    if url not in matched:
                        matched.append(url)

        # Fallbacks for common department acronyms/variants not covered above
        variants = {
            "cs": ["https://kleit.ac.in/academics/undergraduate/computer-science-engineering"],
            "computer": ["https://kleit.ac.in/academics/undergraduate/computer-science-engineering"],
            "ece": ["https://kleit.ac.in/academics/undergraduate/electronics-communication-engineering"],
            "eee": ["https://kleit.ac.in/academics/undergraduate/electrical-electronics-engineering"],
        }
        for key, urls in variants.items():
            if key in q:
                for url in urls:
                    if url not in matched:
                        matched.append(url)

        return matched
        
    def check_ollama_available(self) -> bool:
        """Check if Ollama server is running and accessible"""
        try:
            response = requests.get(f"{self.api_url}/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def get_available_models(self) -> list:
        """Get list of available models in Ollama"""
        try:
            response = requests.get(f"{self.api_url}/tags", timeout=10)
            if response.status_code == 200:
                data = response.json()
                return [model['name'] for model in data.get('models', [])]
            return []
        except:
            return []
    
    def pull_model(self, model_name: str = None) -> bool:
        """Pull/download a model if not available"""
        model = model_name or self.model_name
        try:
            print(f"🔄 Pulling model {model}... This may take a few minutes...")
            response = requests.post(
                f"{self.api_url}/pull",
                json={"name": model},
                timeout=300  # 5 minutes timeout for model download
            )
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Error pulling model: {e}")
            return False
    
    def generate_response(self, user_message: str, context: str = "", max_tokens: int = 500) -> str:
        """
        Generate AI response using Ollama
        
        Args:
            user_message: User's input message
            context: Additional context about KLE IT
            max_tokens: Maximum tokens for response
            
        Returns:
            AI generated response
        """
        try:
            # If user explicitly asks for a link/url/website, return allowed links only
            link_intent = any(k in user_message.lower() for k in ["link", "url", "website", "page", "open", "visit"])
            matched_links = self.resolve_keyword_urls(user_message)
            if link_intent and matched_links:
                # Return links directly without invoking the model
                if len(matched_links) == 1:
                    return f"Official page: {matched_links[0]}"
                lines = ["Official pages:"] + [f"- {u}" for u in matched_links]
                return "\n".join(lines)

            # Augment context with live website fetch if user asks real-world/current info
            augmented_context = context
            if any(k in user_message.lower() for k in ["latest", "current", "today", "now", "update", "admission", "fees", "events", "news", "circular", "notification"]):
                try:
                    live_snippets = self.fetch_live_kleit_context(user_message)
                    if live_snippets:
                        augmented_context += "\n\nLive Website Context:\n" + live_snippets
                except Exception:
                    pass

            # Prepare the prompt with KLE IT context
            system_prompt = f"""You are KLE IT Assistant, a helpful AI assistant for KLE Institute of Technology, Hubballi. 
You help students, faculty, and visitors with information about the college.

College Information:
- Name: KLE Institute of Technology, Hubballi
- Established: 2008
- Affiliation: Visvesvaraya Technological University (VTU)
- Accreditation: NAAC 'A' Grade, NBA Accredited
- Location: Gokul Road, Hubballi, Karnataka 580030
- Phone: +91-836-2378222
- Email: info@kleit.ac.in
- Website: https://kleit.ac.in

Authoritative Facts (must not be contradicted):
- Current Principal: Dr. Manu T M
- Official Website: https://kleit.ac.in

Departments: Computer Science & Engineering, Information Science & Engineering, Electronics & Communication Engineering, Mechanical Engineering, Civil Engineering, AI & ML

Key Features:
- Excellent placement record (85% placement rate)
- Modern labs and facilities
- Central library with 50,000+ books
- Sports facilities and hostel accommodation
- Industry collaborations

Always be helpful, accurate, and provide specific information about KLE IT when relevant. 
If asked about general topics, provide helpful responses while maintaining the KLE IT context.
Critically: Do NOT invent or guess facts about officials or current data. If unsure, say you don't know or advise to check the official website. Keep responses concise but informative."""

            # Add context if provided
            if augmented_context:
                system_prompt += f"\n\nAdditional Context: {augmented_context}"

            # Prepare the conversation
            messages = [
                {"role": "system", "content": system_prompt}
            ]
            
            # Add conversation history
            for msg in self.conversation_history[-6:]:  # Keep last 6 messages for context
                messages.append(msg)
            
            # Add current user message
            # Bias the model with matched official links if any (as context), but do not fabricate
            if matched_links:
                link_context = "\n".join([f"Source: {u}" for u in matched_links[:2]])
                messages.append({"role": "user", "content": f"{user_message}\n\nIf relevant, use these official sources only. {link_context}"})
            else:
                messages.append({"role": "user", "content": user_message})
            
            # Make request to Ollama
            payload = {
                "model": self.model_name,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "max_tokens": max_tokens,
                    "top_p": 0.9
                }
            }
            
            response = requests.post(
                f"{self.api_url}/chat",
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data.get('message', {}).get('content', '')
                ai_response = enforce_authoritative_facts(ai_response)
                
                # Update conversation history
                self.conversation_history.append({"role": "user", "content": user_message})
                self.conversation_history.append({"role": "assistant", "content": ai_response})
                
                # Keep only last 10 messages to prevent memory issues
                if len(self.conversation_history) > 10:
                    self.conversation_history = self.conversation_history[-10:]
                
                return ai_response.strip()
            else:
                return f"Sorry, I'm having trouble connecting to the AI service. Error: {response.status_code}"
                
        except requests.exceptions.Timeout:
            return "Sorry, the AI service is taking too long to respond. Please try again."
        except requests.exceptions.ConnectionError:
            return "Sorry, I can't connect to the AI service. Please make sure Ollama is running."
        except Exception as e:
            return f"Sorry, there was an error processing your request: {str(e)}"

    def fetch_live_kleit_context(self, query: str) -> str:
        """Fetch and summarize relevant sections from KLEIT website pages.

        Strategy:
        1) Identify keyword matches and prioritize mapped URLs.
        2) Fall back to comprehensive allowlist if nothing matches.
        3) Extract concise relevant snippets biased to query terms.
        """
        # Cache check
        cache_key = query.strip().lower()
        now = time.time()
        cached = self.web_cache.get(cache_key)
        if cached and (now - cached[0] < self.cache_duration):
            return cached[1]
        urls = [
            # Core pages
            "https://kleit.ac.in/",
            "https://kleit.ac.in/about",
            "https://kleit.ac.in/contact",
            "https://kleit.ac.in/placements",
            "https://kleit.ac.in/admissions",
            "https://kleit.ac.in/research-and-development",
            # Events
            "https://kleit.ac.in/inhouse-events",
            "https://kleit.ac.in/outhouse-events",
            # Academics
            "https://kleit.ac.in/academics/undergraduate/computer-science-engineering",
            "https://kleit.ac.in/academics/undergraduate/civil-engineering",
            "https://kleit.ac.in/academics/undergraduate/electrical-electronics-engineering",
            "https://kleit.ac.in/academics/undergraduate/electronics-communication-engineering",
            "https://kleit.ac.in/academics/undergraduate/mechanical-engineering",
            "https://kleit.ac.in/academics/postgraduate/master-of-computer-applications",
            # Legacy/news/notifications (kept for completeness)
            "https://kleit.ac.in/announcements/",
            "https://kleit.ac.in/notifications/",
            "https://kleit.ac.in/news-events/",
        ]

        # Build prioritized list based on keywords present in the query
        q_lower = query.lower()
        prioritized_urls = []
        for keyword, mapped_urls in self.keyword_url_map.items():
            if keyword in q_lower:
                for u in mapped_urls:
                    if u not in prioritized_urls:
                        prioritized_urls.append(u)

        # Merge prioritized URLs first, then the rest of the allowlist
        ordered_urls = prioritized_urls + [u for u in urls if u not in prioritized_urls]

        # Hard cap: fetch at most 5 pages per query, with preference to prioritized ones
        max_pages = 5
        ordered_urls = ordered_urls[:max_pages]

        snippets = []
        headers = {"User-Agent": "Mozilla/5.0 (Chatbot Retriever)"}
        # Time budget to avoid UI timeouts
        deadline = time.time() + 4.0  # seconds
        for url in ordered_urls:
            if time.time() > deadline:
                break
            try:
                r = requests.get(url, headers=headers, timeout=3)
                if r.status_code != 200:
                    continue
                soup = BeautifulSoup(r.text, 'html.parser')
                # Extract visible text blocks
                texts = [t.get_text(strip=True) for t in soup.select('h1, h2, h3, p, li')]
                # Filter for relevance by simple keyword presence
                q = query.lower()
                core_terms = [w for w in q.replace('?', ' ').split() if len(w) > 2]
                relevant = [t for t in texts if any(term in t.lower() for term in core_terms)]
                relevant = relevant[:8]
                if relevant:
                    snippets.append(f"From {url}:")
                    for t in relevant:
                        if 30 <= len(t) <= 300:
                            snippets.append(f"- {t}")
                # Stop early if we already have enough context
                if len(snippets) >= 20:
                    break
            except Exception:
                continue

        result = "\n".join(snippets)[:1500]
        # Store in cache
        self.web_cache[cache_key] = (now, result)
        return result
    
    def clear_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_conversation_summary(self) -> str:
        """Get a summary of the current conversation"""
        if not self.conversation_history:
            return "No conversation history."
        
        user_messages = [msg['content'] for msg in self.conversation_history if msg['role'] == 'user']
        return f"Conversation topics: {', '.join(user_messages[-3:])}"  # Last 3 topics

# Global Ollama instance
ollama_bot = None

def initialize_ollama(model_name: str = "llama3.2:3b") -> bool:
    """Initialize Ollama chatbot"""
    global ollama_bot
    
    try:
        ollama_bot = OllamaChatBot(model_name)
        
        # Check if Ollama is available
        if not ollama_bot.check_ollama_available():
            print("❌ Ollama server is not running. Please start Ollama first.")
            print("💡 To start Ollama:")
            print("   1. Download from: https://ollama.ai")
            print("   2. Install and run: ollama serve")
            print("   3. Pull a model: ollama pull llama3.2:3b")
            return False
        
        # Check if model is available
        available_models = ollama_bot.get_available_models()
        if model_name not in available_models:
            print(f"🔄 Model {model_name} not found. Available models: {available_models}")
            
            # Try to pull the model
            if ollama_bot.pull_model(model_name):
                print(f"✅ Model {model_name} downloaded successfully!")
            else:
                print(f"❌ Failed to download model {model_name}")
                return False
        
        print(f"✅ Ollama chatbot initialized with model: {model_name}")
        return True
        
    except Exception as e:
        print(f"❌ Error initializing Ollama: {e}")
        return False

def get_ai_response(user_message: str, context: str = "") -> str:
    """Get AI response from Ollama"""
    global ollama_bot
    
    if ollama_bot is None:
        return "AI service is not available. Please check Ollama installation."
    
    return ollama_bot.generate_response(user_message, context)

def clear_ai_conversation():
    """Clear AI conversation history"""
    global ollama_bot
    
    if ollama_bot:
        ollama_bot.clear_conversation()

if __name__ == "__main__":
    # Test the Ollama integration
    print("🚀 Testing Ollama Integration...")
    
    if initialize_ollama("llama2"):
        # Test conversation
        test_messages = [
            "Hello! What can you tell me about KLE IT?",
            "What courses are available?",
            "How can I apply for admission?"
        ]
        
        for msg in test_messages:
            print(f"\n👤 User: {msg}")
            response = get_ai_response(msg)
            print(f"🤖 AI: {response}")
            time.sleep(1)  # Small delay between messages
    else:
        print("❌ Ollama integration test failed")
