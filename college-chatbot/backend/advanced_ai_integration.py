#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Advanced AI Integration with Multiple Free Models
Supports real-time web search and multiple Ollama models
"""

import requests
import json
import time
from typing import Optional, Dict, Any, List
from bs4 import BeautifulSoup
import re
from datetime import datetime

# Import local knowledge base as fallback
try:
    from kleit_knowledge_base import search_knowledge_base
    KNOWLEDGE_BASE_AVAILABLE = True
except ImportError:
    KNOWLEDGE_BASE_AVAILABLE = False

class AdvancedAISystem:
    def __init__(self):
        self.base_url = "http://localhost:11434/api"
        self.available_models = [
            "llama3.2:3b",    # Fast, lightweight
            "llama3.2:8b",    # Better reasoning
            "qwen2.5:7b",     # Excellent general knowledge
            "phi3:mini",      # Microsoft's efficient model
            "mistral:7b"      # Great for reasoning
        ]
        self.current_model = "llama3.2:3b"
        self.conversation_history = []
        self.web_cache = {}
        self.cache_duration = 300  # 5 minutes
        # Keyword → URL routing for official KLEIT pages
        self.keyword_url_map = {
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
        q = query.lower()
        matched = []
        for keyword in sorted(self.keyword_url_map.keys(), key=len, reverse=True):
            if keyword in q:
                for u in self.keyword_url_map[keyword]:
                    if u not in matched:
                        matched.append(u)
        # simple variants
        variants = {
            "cs": ["https://kleit.ac.in/academics/undergraduate/computer-science-engineering"],
            "computer": ["https://kleit.ac.in/academics/undergraduate/computer-science-engineering"],
            "ece": ["https://kleit.ac.in/academics/undergraduate/electronics-communication-engineering"],
            "eee": ["https://kleit.ac.in/academics/undergraduate/electrical-electronics-engineering"],
        }
        for key, urls in variants.items():
            if key in q:
                for u in urls:
                    if u not in matched:
                        matched.append(u)
        return matched
        
    def get_available_models(self) -> List[str]:
        """Get list of available models"""
        try:
            response = requests.get(f"{self.base_url}/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return [model['name'] for model in data.get('models', [])]
            return []
        except:
            return []
    
    def set_model(self, model_name: str) -> bool:
        """Switch to a different model"""
        available = self.get_available_models()
        if model_name in available:
            self.current_model = model_name
            print(f"✅ Switched to model: {model_name}")
            return True
        else:
            print(f"❌ Model {model_name} not available. Available: {available}")
            return False
    
    def search_web(self, query: str, max_results: int = 2) -> str:  # Further reduced for speed
        """Enhanced web search with multiple sources - ULTRA-OPTIMIZED FOR SPEED"""
        current_time = time.time()
        
        # Check cache first
        cache_key = f"web_{hash(query)}"
        if cache_key in self.web_cache:
            cached_data, timestamp = self.web_cache[cache_key]
            if current_time - timestamp < self.cache_duration:
                return cached_data
        
        search_results = []
        
        # Prioritize KLEIT website with aggressive timeout
        try:
            kleit_results = self._search_kleit_website(query)
            if kleit_results:
                search_results.extend(kleit_results[:1])  # Limit to 1 result for speed
        except Exception as e:
            print(f"KLEIT search failed: {e}")
        
        # Only search general web if no KLEIT results and query seems urgent
        urgent_keywords = ['latest', 'current', 'today', 'now', 'update', 'news']
        if not search_results and any(keyword in query.lower() for keyword in urgent_keywords):
            try:
                general_results = self._search_general_web(query, 1)  # Limit to 1 result
                if general_results:
                    search_results.extend(general_results)
            except Exception as e:
                print(f"General search failed: {e}")
        
        # Combine and format results
        web_context = "\n\n".join(search_results[:max_results])
        
        # Cache the results
        self.web_cache[cache_key] = (web_context, current_time)
        
        return web_context
    
    def _search_kleit_website(self, query: str) -> List[str]:
        """Search KLEIT website for relevant information using approved URLs and keyword routing"""
        base_urls = [
            "https://kleit.ac.in/",
            "https://kleit.ac.in/admissions",
            "https://kleit.ac.in/research-and-development",
            "https://kleit.ac.in/placements",
            "https://kleit.ac.in/about",
            "https://kleit.ac.in/contact",
            "https://kleit.ac.in/outhouse-events",
            "https://kleit.ac.in/inhouse-events",
            "https://kleit.ac.in/announcements/",
            "https://kleit.ac.in/notifications/",
            "https://kleit.ac.in/news-events/",
            "https://kleit.ac.in/academics/",
            "https://kleit.ac.in/facilities/"
        ]
        # Prioritize URLs based on keywords, then append base list
        prioritized = self.resolve_keyword_urls(query)
        kleit_urls = prioritized + [u for u in base_urls if u not in prioritized]
        
        results = []
        headers = {"User-Agent": "KLEIT-Chatbot/1.0"}
        
        for url in kleit_urls[:3]:  # Limit to first 3 URLs for speed
            try:
                response = requests.get(url, headers=headers, timeout=3)  # Reduced timeout
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Fast content extraction - prioritize headings and first paragraphs
                    content_blocks = soup.find_all(['h1', 'h2', 'h3', 'p'])
                    relevant_content = []
                    
                    # Get query keywords for better matching
                    query_keywords = [word.lower() for word in query.lower().split() if len(word) > 2]
                    
                    for block in content_blocks[:20]:  # Limit blocks for speed
                        text = block.get_text(strip=True)
                        # Aggressive filtering for speed
                        if (len(text) > 20 and 
                            len(text) < 300 and 
                            any(keyword in text.lower() for keyword in query_keywords) and
                            not any(skip in text.lower() for skip in ['copyright', 'designed by', 'all rights reserved'])):
                            relevant_content.append(text)
                    
                    # Quick fallback for relevant URLs
                    if not relevant_content and any(keyword in url.lower() for keyword in query_keywords):
                        main_content = soup.find('main') or soup.find('article')
                        if main_content:
                            main_text = main_content.get_text(strip=True)
                            if 50 < len(main_text) < 500:
                                relevant_content.append(main_text[:200])
                    
                    if relevant_content:
                        # Limit to top 3 most relevant pieces for speed
                        results.append(f"From {url}:\n" + "\n".join(relevant_content[:3]))
                        
            except Exception as e:
                print(f"Error fetching {url}: {e}")
                continue
        
        return results
    
    def _search_general_web(self, query: str, max_results: int) -> List[str]:
        """Search general web sources (using DuckDuckGo instant answers)"""
        try:
            # Use DuckDuckGo instant answers API
            search_url = "https://api.duckduckgo.com/"
            params = {
                'q': f"{query} KLE Institute of Technology Hubballi",
                'format': 'json',
                'no_html': '1',
                'skip_disambig': '1'
            }
            
            response = requests.get(search_url, params=params, timeout=5)
            if response.status_code == 200:
                data = response.json()
                results = []
                
                if data.get('Abstract'):
                    results.append(f"General Info: {data['Abstract']}")
                
                if data.get('RelatedTopics'):
                    for topic in data['RelatedTopics'][:max_results-1]:
                        if isinstance(topic, dict) and topic.get('Text'):
                            results.append(f"Related: {topic['Text']}")
                
                return results
                
        except Exception as e:
            print(f"Web search error: {e}")
        
        return []
    
    def generate_response(self, user_message: str, use_web_search: bool = True, stream_callback=None) -> str:
        """Generate AI response with optional web search - OPTIMIZED FOR SPEED"""
        try:
            # Quick response for link requests (instant)
            link_intent = any(k in user_message.lower() for k in ["link", "url", "website", "page", "open", "visit"])
            matched_links = self.resolve_keyword_urls(user_message)
            if link_intent and matched_links:
                if len(matched_links) == 1:
                    return f"Official page: {matched_links[0]}"
                return "\n".join(["Official pages:"] + [f"- {u}" for u in matched_links])
            
            # Smart web search detection (faster keyword matching)
            web_search_keywords = {
                'urgent': ['latest', 'current', 'today', 'now', 'update', 'news', 'recent'],
                'academic': ['admission', 'fees', 'events', 'notification', 'circular', 'placement', 'result', 'exam', 'schedule', 'deadline'],
                'contact': ['phone', 'email', 'address', 'contact', 'location']
            }
            
            needs_web_search = False
            if use_web_search:
                query_lower = user_message.lower()
                for category, keywords in web_search_keywords.items():
                    if any(keyword in query_lower for keyword in keywords):
                        needs_web_search = True
                        break
            
            # Enhanced web search for better quality
            web_context = ""
            if needs_web_search:
                print("🔍 Searching web for real-time information...")
                try:
                    # Get comprehensive web context
                    web_context = self.search_web(user_message)
                    # Better length management for quality
                    if web_context and len(web_context) > 600:
                        web_context = web_context[:600] + "..."
                except Exception as e:
                    print(f"Web search failed: {e}")
                    web_context = ""
                
                # Enhanced fallback to local knowledge base
                if not web_context and KNOWLEDGE_BASE_AVAILABLE:
                    print("📚 Using local KLEIT knowledge base...")
                    try:
                        local_info = search_knowledge_base(user_message)
                        if local_info:
                            web_context = f"\n\nKLEIT Knowledge Base: {local_info[:400]}..."
                    except:
                        pass
                
                if web_context:
                    web_context = f"\n\nCurrent Information: {web_context}"
            
            # Prepare enhanced system prompt for better quality
            system_prompt = f"""You are KLE IT Assistant, an advanced AI assistant for KLE Institute of Technology, Hubballi.

COLLEGE INFORMATION:
- Name: KLE Institute of Technology, Hubballi
- Established: 2008
- Affiliation: Visvesvaraya Technological University (VTU)
- Accreditation: NAAC 'A' Grade, NBA Accredited
- Location: Gokul Road, Hubballi, Karnataka 580030
- Phone: +91-836-2378222
- Email: info@kleit.ac.in
- Website: https://kleit.ac.in

AUTHORITATIVE FACTS (DO NOT CONTRADICT):
- Current Principal: Dr. Manu T M
- Official Website: https://kleit.ac.in
- Online Payment: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913

DEPARTMENTS: Computer Science & Engineering, Information Science & Engineering, 
Electronics & Communication Engineering, Mechanical Engineering, Civil Engineering, AI & ML

KEY FEATURES:
- Excellent placement record (85%+ placement rate)
- Modern labs and facilities
- Central library with 50,000+ books
- Sports facilities and hostel accommodation
- Industry collaborations

RESPONSE QUALITY GUIDELINES:
1. Provide comprehensive, accurate information about KLE IT
2. Use real-time web information when available for current updates
3. Be conversational, helpful, and professional
4. Give detailed explanations when appropriate
5. Include relevant links and contact information
6. If unsure about current information, suggest checking official sources
7. Structure responses clearly with proper formatting
8. Always maintain KLE IT context and accuracy{web_context}"""

            # Prepare messages
            messages = [{"role": "system", "content": system_prompt}]
            
            # Add conversation history
            for msg in self.conversation_history[-8:]:  # Keep last 8 messages
                messages.append(msg)
            
            # Add current user message
            if matched_links:
                source_hint = "\n".join([f"Source: {u}" for u in matched_links[:2]])
                messages.append({"role": "user", "content": f"{user_message}\n\nUse only approved sources if relevant. {source_hint}"})
            else:
                messages.append({"role": "user", "content": user_message})
            
            # Choose between streaming and non-streaming based on callback
            if stream_callback:
                return self._generate_streaming_response(messages, stream_callback)
            
            # Make request to Ollama with BALANCED settings for quality + speed
            payload = {
                "model": self.current_model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.7,  # Increased for better creativity and quality
                    "max_tokens": 500,    # Increased for more complete responses
                    "top_p": 0.9,        # Increased for better quality
                    "repeat_penalty": 1.1,  # Balanced penalty
                    "num_ctx": 2048,     # Increased context for better understanding
                    "num_predict": 400,  # Increased prediction length
                    "stop": ["\n\n", "User:", "Human:", "Assistant:"],  # Better stop tokens
                    "num_thread": 4,     # Optimize threading
                    "num_gpu": 0         # Use CPU for consistent speed
                }
            }
            
            response = requests.post(
                f"{self.base_url}/chat",
                json=payload,
                timeout=45  # Increased timeout for better quality
            )
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data.get('message', {}).get('content', '')
                
                # Post-process response
                ai_response = self._post_process_response(ai_response)
                
                # Update conversation history
                self.conversation_history.append({"role": "user", "content": user_message})
                self.conversation_history.append({"role": "assistant", "content": ai_response})
                
                # Keep only last 12 messages
                if len(self.conversation_history) > 12:
                    self.conversation_history = self.conversation_history[-12:]
                
                return ai_response.strip()
            else:
                return f"Sorry, I'm having trouble connecting to the AI service. Error: {response.status_code}"
                
        except requests.exceptions.Timeout:
            return "Sorry, the AI service is taking too long to respond. Please try again."
        except requests.exceptions.ConnectionError:
            return "Sorry, I can't connect to the AI service. Please make sure Ollama is running."
        except Exception as e:
            return f"Sorry, there was an error processing your request: {str(e)}"
    
    def _post_process_response(self, text: str) -> str:
        """Enhanced post-processing for better response quality"""
        if not text:
            return text
        
        # Enforce authoritative facts
        text = text.replace("Dr. Ravi Kumar Duggarala", "Dr. Manu T M")
        text = text.replace("Ravi Kumar Duggarala", "Dr. Manu T M")
        
        # Quality improvements
        text = self._improve_response_quality(text)
        
        # Add timestamp for real-time responses
        if "latest" in text.lower() or "current" in text.lower():
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            text = f"{text}\n\n*Last updated: {timestamp}*"
        
        return text
    
    def _improve_response_quality(self, text: str) -> str:
        """Improve response quality with better formatting and completeness"""
        if not text or len(text.strip()) < 10:
            return text
        
        # Ensure proper sentence endings
        if not text.strip().endswith(('.', '!', '?', ':')):
            text = text.strip() + '.'
        
        # Improve formatting for better readability
        lines = text.split('\n')
        improved_lines = []
        
        for line in lines:
            line = line.strip()
            if line:
                # Capitalize first letter of sentences
                if line[0].islower() and len(line) > 1:
                    line = line[0].upper() + line[1:]
                improved_lines.append(line)
        
        # Join with proper spacing
        text = '\n'.join(improved_lines)
        
        # Ensure minimum response length for quality
        if len(text.strip()) < 50:
            text += "\n\nFor more detailed information, please visit our official website at https://kleit.ac.in or contact us at +91-836-2378222."
        
        # Add TTS-friendly formatting hints
        text = self._add_tts_hints(text)
        
        return text
    
    def _add_tts_hints(self, text: str) -> str:
        """Add TTS-friendly formatting hints for better pronunciation"""
        if not text:
            return text
        
        # Add pronunciation hints for common terms
        tts_replacements = {
            'KLEIT': 'KLEIT',  # Keep as is, frontend will handle pronunciation
            'CSE': 'CSE',
            'ECE': 'ECE', 
            'EEE': 'EEE',
            'MCA': 'MCA',
            'VTU': 'VTU',
            'NBA': 'NBA',
            'NAAC': 'NAAC',
            'COMEDK': 'COMEDK',
            'KCET': 'KCET',
            'Dr.': 'Dr.',
            'Prof.': 'Prof.',
            'Mrs.': 'Mrs.',
            'Mr.': 'Mr.'
        }
        
        # Apply replacements
        for original, replacement in tts_replacements.items():
            text = text.replace(original, replacement)
        
        return text
    
    def _generate_streaming_response(self, messages: list, stream_callback) -> str:
        """Generate streaming response for real-time typing effect"""
        try:
            payload = {
                "model": self.current_model,
                "messages": messages,
                "stream": True,
                "options": {
                    "temperature": 0.7,  # Increased for better quality
                    "max_tokens": 500,    # Increased for more complete responses
                    "top_p": 0.9,        # Increased for better quality
                    "repeat_penalty": 1.1,  # Balanced penalty
                    "num_ctx": 2048,     # Increased context for better understanding
                    "num_predict": 400,  # Increased prediction length
                    "stop": ["\n\n", "User:", "Human:", "Assistant:"],  # Better stop tokens
                    "num_thread": 4,     # Optimize threading
                    "num_gpu": 0         # Use CPU for consistent speed
                }
            }
            
            response = requests.post(
                f"{self.base_url}/chat",
                json=payload,
                stream=True,
                timeout=45  # Increased timeout for better quality
            )
            
            if response.status_code == 200:
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        try:
                            data = json.loads(line.decode('utf-8'))
                            if 'message' in data and 'content' in data['message']:
                                chunk = data['message']['content']
                                full_response += chunk
                                # Send chunk to callback for real-time display
                                if stream_callback:
                                    stream_callback(chunk)
                        except json.JSONDecodeError:
                            continue
                
                # Post-process and update conversation history
                full_response = self._post_process_response(full_response)
                return full_response.strip()
            else:
                return f"Sorry, I'm having trouble connecting to the AI service. Error: {response.status_code}"
                
        except Exception as e:
            return f"Sorry, there was an error processing your request: {str(e)}"
    
    def clear_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about current model and available models"""
        return {
            "current_model": self.current_model,
            "available_models": self.get_available_models(),
            "conversation_length": len(self.conversation_history)
        }

# Global instance
advanced_ai = AdvancedAISystem()

def initialize_advanced_ai(model_name: str = "llama3.2:3b") -> bool:
    """Initialize the advanced AI system"""
    try:
        available_models = advanced_ai.get_available_models()
        if not available_models:
            print("❌ No Ollama models available. Please install some models first.")
            return False
        
        if model_name not in available_models:
            print(f"⚠️ Model {model_name} not found. Using {available_models[0]} instead.")
            model_name = available_models[0]
        
        advanced_ai.set_model(model_name)
        print(f"✅ Advanced AI system initialized with {model_name}")
        print(f"📊 Available models: {', '.join(available_models)}")
        return True
        
    except Exception as e:
        print(f"❌ Error initializing advanced AI: {e}")
        return False

def get_ai_response(user_message: str, use_web_search: bool = True, stream_callback=None) -> str:
    """Get AI response with optional web search and streaming"""
    return advanced_ai.generate_response(user_message, use_web_search, stream_callback)

def switch_model(model_name: str) -> bool:
    """Switch to a different AI model"""
    return advanced_ai.set_model(model_name)

def get_available_models() -> List[str]:
    """Get list of available models"""
    return advanced_ai.get_available_models()

def clear_conversation():
    """Clear conversation history"""
    advanced_ai.clear_conversation()

if __name__ == "__main__":
    # Test the advanced AI system
    print("🚀 Testing Advanced AI Integration...")
    
    if initialize_advanced_ai("llama3.2:3b"):
        # Test with web search
        test_queries = [
            "What are the latest admission updates?",
            "Tell me about KLE IT placement opportunities",
            "What events are happening this month?",
            "How can I apply for courses?"
        ]
        
        for query in test_queries:
            print(f"\n👤 User: {query}")
            response = get_ai_response(query, use_web_search=True)
            print(f"🤖 AI: {response[:200]}...")
            time.sleep(2)
    else:
        print("❌ Advanced AI integration test failed")
