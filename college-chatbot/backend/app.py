# -*- coding: utf-8 -*-
import os
import uuid
import bcrypt
import json
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, session, render_template_string, send_file, abort
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_cors import CORS
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_mail import Mail, Message
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Email
import pymysql
from pymysql.cursors import DictCursor
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64
from werkzeug.utils import secure_filename
import re
from collections import defaultdict
from dotenv import load_dotenv

# Initialize Flask app and extensions early so decorators below can bind
app = Flask(__name__)
# Allow frontend on 8081 to send cookies
CORS(app, supports_credentials=True, resources={r"/*": {"origins": ["http://localhost:8081", "http://127.0.0.1:8081"]}})
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'your-email@gmail.com'
app.config['MAIL_PASSWORD'] = 'your-app-password'

socketio = SocketIO(
    app, 
    cors_allowed_origins=["http://localhost:8081", "http://127.0.0.1:8081"],
    ping_timeout=60,          # Increase ping timeout
    ping_interval=25,         # Send ping every 25 seconds
    max_http_buffer_size=1000000,  # Increase buffer size
    logger=True,              # Enable logging
    engineio_logger=True,     # Enable engineio logging
    async_mode='eventlet'     # Use eventlet for better performance
)
login_manager = LoginManager()
login_manager.init_app(app)
mail = Mail(app)

load_dotenv()
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
try:
    from openai import OpenAI
    openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
except Exception:
    openai_client = None

from langdetect import detect as lang_detect

# Import Gemini integration
try:
    from gemini_integration import initialize_gemini, get_gemini_response, clear_gemini_conversation, get_gemini_model_info
    GEMINI_API_KEY = "AIzaSyChmIs87N8sx0anzrdH0ceChbbudmxj9EA"
    GEMINI_AVAILABLE = initialize_gemini(GEMINI_API_KEY)
    if GEMINI_AVAILABLE:
        print("✅ Gemini AI integration initialized successfully!")
    else:
        print("❌ Failed to initialize Gemini AI integration")
except ImportError as e:
    GEMINI_AVAILABLE = False
    print(f"⚠️ Gemini integration not available: {str(e)}")

# Import Ollama integration (fallback)
try:
    from advanced_ai_integration import initialize_advanced_ai, get_ai_response, switch_model, get_available_models, clear_conversation
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("⚠️ Ollama integration not available. Install ollama package.")
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from rapidfuzz import fuzz
import nltk
from textblob import TextBlob
import spacy
import re
import numpy as np
from collections import defaultdict, Counter

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

# Initialize spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # If model not available, we'll use basic NLP
    nlp = None

faq_vectorizer = None
faq_corpus = []
faq_answers = []
faq_matrix = None

# Enhanced conversation context
session_context = defaultdict(lambda: {
    'last_intent': None,
    'last_entities': [],
    'conversation_history': [],
    'user_preferences': {},
    'current_topic': None,
    'question_count': 0
})

# Enhanced response cache for faster repeated queries
response_cache = {}
cache_duration = 300  # 5 minutes

# Enhanced instant response cache for better quality responses
instant_cache = {
    "what is kleit": """KLE Institute of Technology (KLEIT) is a premier engineering college in Hubballi, Karnataka, established in 2008. 

**Key Information:**
- **Affiliation:** Visvesvaraya Technological University (VTU)
- **Accreditation:** NAAC 'A' Grade, NBA Accredited
- **Location:** Gokul Road, Hubballi, Karnataka 580030
- **Principal:** Dr. Manu T M
- **Website:** https://kleit.ac.in

**Departments:** Computer Science & Engineering, Information Science & Engineering, Electronics & Communication Engineering, Mechanical Engineering, Civil Engineering, and AI & ML.

**Key Features:**
- Excellent placement record (85%+ placement rate)
- Modern labs and facilities
- Central library with 50,000+ books
- Sports facilities and hostel accommodation
- Industry collaborations

For more information, visit our official website or contact us at +91-836-2378222.""",

    "admission process": """**KLEIT Admission Process:**

**1. Application Methods:**
- KCET (Karnataka Common Entrance Test)
- COMEDK (Consortium of Medical, Engineering and Dental Colleges of Karnataka)
- Management Quota

**2. Required Documents:**
- 10th and 12th mark sheets
- KCET/COMEDK scorecard
- Transfer certificate
- Migration certificate
- Passport size photographs

**3. Steps:**
1. Apply through KCET/COMEDK
2. Submit required documents
3. Pay fees online
4. Complete verification process

**4. Important Links:**
- Official Website: https://kleit.ac.in/admissions
- Online Payment: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913

**Contact:** +91-836-2378222 or email: info@kleit.ac.in""",

    "contact information": """**KLE Institute of Technology Contact Details:**

**Main Contact:**
- **Phone:** +91-836-2378222
- **Email:** info@kleit.ac.in
- **Website:** https://kleit.ac.in

**Address:**
KLE Institute of Technology
Gokul Road, Hubballi
Karnataka 580030
India

**Office Hours:** 9:00 AM - 5:00 PM (Monday to Friday)

**For Admissions:** Contact the admission office during office hours for detailed information about courses, fees, and admission procedures.""",

    "courses offered": """**KLEIT Academic Programs:**

**Undergraduate Programs (B.E.):**
- Computer Science & Engineering (CSE)
- Information Science & Engineering (ISE)
- Electronics & Communication Engineering (ECE)
- Mechanical Engineering (ME)
- Civil Engineering (CE)
- Artificial Intelligence & Machine Learning (AI & ML)

**Postgraduate Programs:**
- Master of Computer Applications (MCA)

**Key Features:**
- VTU affiliated programs
- NBA accredited courses
- Industry-relevant curriculum
- Modern laboratory facilities
- Experienced faculty
- Strong industry partnerships

**Duration:** B.E. programs are 4 years, MCA is 2 years.

For detailed syllabus and course structure, visit: https://kleit.ac.in/academics""",

    "placement statistics": """**KLEIT Placement Highlights:**

**Placement Record:**
- **Overall Placement Rate:** 85%+
- **Highest Package:** ₹15+ LPA
- **Average Package:** ₹4-6 LPA

**Top Recruiting Companies:**
- TCS (Tata Consultancy Services)
- Infosys
- Wipro
- Accenture
- Capgemini
- IBM
- Microsoft
- Amazon
- Google
- Cognizant

**Placement Support:**
- Dedicated placement cell
- Industry training programs
- Mock interviews and aptitude tests
- Resume building workshops
- Career counseling sessions

**Contact Placement Cell:** +91-836-2378222
**Website:** https://kleit.ac.in/placements""",

    "fee structure": """**KLEIT Fee Structure:**

**Fee Components:**
- Tuition fees
- Development fees
- Library fees
- Laboratory fees
- Examination fees
- Other miscellaneous charges

**Fee Categories:**
- Government quota students
- Management quota students
- NRI/International students

**Payment Methods:**
- Online payment through SBI Collect
- Bank transfers
- Demand drafts

**Important Notes:**
- Fee structure varies by course and category
- Annual fee revision as per VTU guidelines
- Scholarships available for meritorious students

**For Detailed Fee Information:**
- Visit: https://kleit.ac.in/admissions
- Contact: +91-836-2378222
- Email: info@kleit.ac.in

**Online Payment Portal:** https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913""",

    "college location": """**KLE Institute of Technology Location:**

**Address:** Gokul Road, Hubballi, Karnataka 580030
**Phone:** +91-836-2378222
**Email:** info@kleit.ac.in
**Website:** https://kleit.ac.in

**How to Reach:**
- **By Air:** Hubballi Airport (15 km) - Take taxi or bus
- **By Train:** Hubballi Junction (8 km) - Auto-rickshaw or bus  
- **By Bus:** Central Bus Stand (6 km) - Auto-rickshaw or college bus
- **By Road:** Well-connected by NH48 and state highways

**Google Maps:** Search 'KLE Institute of Technology, Hubballi' or visit: https://maps.google.com/?q=KLE+Institute+of+Technology+Hubballi

For more detailed directions and campus map, visit our official website.""",

    "where is kleit": """**KLE Institute of Technology Location:**

**Address:** Gokul Road, Hubballi, Karnataka 580030
**Phone:** +91-836-2378222
**Email:** info@kleit.ac.in
**Website:** https://kleit.ac.in

**How to Reach:**
- **By Air:** Hubballi Airport (15 km) - Take taxi or bus
- **By Train:** Hubballi Junction (8 km) - Auto-rickshaw or bus  
- **By Bus:** Central Bus Stand (6 km) - Auto-rickshaw or college bus
- **By Road:** Well-connected by NH48 and state highways

**Google Maps:** Search 'KLE Institute of Technology, Hubballi' or visit: https://maps.google.com/?q=KLE+Institute+of+Technology+Hubballi

For more detailed directions and campus map, visit our official website.""",

    "kleit address": """**KLE Institute of Technology Address:**

**Complete Address:** Gokul Road, Hubballi, Karnataka 580030
**Phone:** +91-836-2378222
**Email:** info@kleit.ac.in
**Website:** https://kleit.ac.in

**How to Reach:**
- **By Air:** Hubballi Airport (15 km) - Take taxi or bus
- **By Train:** Hubballi Junction (8 km) - Auto-rickshaw or bus  
- **By Bus:** Central Bus Stand (6 km) - Auto-rickshaw or college bus
- **By Road:** Well-connected by NH48 and state highways

**Google Maps:** Search 'KLE Institute of Technology, Hubballi' or visit: https://maps.google.com/?q=KLE+Institute+of+Technology+Hubballi

For more detailed directions and campus map, visit our official website.""",

    "who is head of department of cse": """**Head of Department - Computer Science & Engineering:**

**HOD:** Dr. Rajesh Yakkundimath
**Department:** Computer Science & Engineering
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*""",

    "who is hod of cse": """**Head of Department - Computer Science & Engineering:**

**HOD:** Dr. Rajesh Yakkundimath
**Department:** Computer Science & Engineering
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*""",

    "who is head of department of ece": """**Head of Department - Electronics & Communication Engineering:**

**HOD:** Prof. Manu T. M
**Department:** Electronics & Communication Engineering
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*""",

    "who is hod of ece": """**Head of Department - Electronics & Communication Engineering:**

**HOD:** Prof. Manu T. M
**Department:** Electronics & Communication Engineering
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*""",

    "who is head of department of eee": """**Head of Department - Electrical & Electronics Engineering:**

**HOD:** Mrs. Vinoda S
**Department:** Electrical & Electronics Engineering
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*""",

    "who is hod of eee": """**Head of Department - Electrical & Electronics Engineering:**

**HOD:** Mrs. Vinoda S
**Department:** Electrical & Electronics Engineering
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*""",

    "who is head of department of mechanical": """**Head of Department - Mechanical Engineering:**

**HOD:** Dr. Sharanabasappa C. Sajjan
**Department:** Mechanical Engineering
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*""",

    "who is hod of mechanical": """**Head of Department - Mechanical Engineering:**

**HOD:** Dr. Sharanabasappa C. Sajjan
**Department:** Mechanical Engineering
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*""",

    "who is head of department of civil": """**Head of Department - Civil Engineering:**

**HOD:** Dr. Rajashekhar Laddimath
**Department:** Civil Engineering
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*""",

    "who is hod of civil": """**Head of Department - Civil Engineering:**

**HOD:** Dr. Rajashekhar Laddimath
**Department:** Civil Engineering
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*""",

    "who is head of department of mca": """**Head of Department - Master of Computer Applications:**

**HOD:** Dr. Mahantesh Sajjan
**Department:** Master of Computer Applications (MCA)
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*""",

    "who is hod of mca": """**Head of Department - Master of Computer Applications:**

**HOD:** Dr. Mahantesh Sajjan
**Department:** Master of Computer Applications (MCA)
**Contact:** KLEIT Hubli - Contact through main office: +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website at https://kleit.ac.in*"""
}

def get_instant_response(query: str) -> str:
    """Get instant response for common questions (ChatGPT-like speed)"""
    query_lower = query.lower().strip()
    
    # Check for specific questions that should NOT use instant cache
    specific_question_keywords = [
        'who is', 'what is the name of', 'head of department', 'hod', 'dean', 'principal',
        'director', 'chairman', 'professor', 'faculty member', 'teacher', 'instructor',
        'current', 'latest', 'now', 'today', 'recent', 'update'
    ]
    
    # If it's a specific question, don't use instant cache
    if any(keyword in query_lower for keyword in specific_question_keywords):
        return None
    
    # Direct matches
    if query_lower in instant_cache:
        return instant_cache[query_lower]
    
    # Fuzzy matching for instant responses (only for general topics)
    for key, response in instant_cache.items():
        if fuzz.ratio(query_lower, key) > 80:
            return response
    
    # Keyword-based instant responses (only for general topics)
    if any(word in query_lower for word in ['what', 'is', 'kleit', 'college']):
        if any(word in query_lower for word in ['about', 'information', 'details']):
            return instant_cache["what is kleit"]
    
    if any(word in query_lower for word in ['admission', 'apply', 'how to']):
        return instant_cache["admission process"]
    
    if any(word in query_lower for word in ['contact', 'phone', 'email', 'address']):
        return instant_cache["contact information"]
    
    if any(word in query_lower for word in ['location', 'where', 'address', 'college location', 'kleit location']):
        return instant_cache["college location"]
    
    if any(word in query_lower for word in ['course', 'program', 'branch', 'department']):
        # Only return courses if it's a general question about courses
        if not any(specific in query_lower for specific in ['who', 'hod', 'head', 'faculty', 'professor']):
            return instant_cache["courses offered"]
    
    if any(word in query_lower for word in ['placement', 'job', 'recruiter', 'company']):
        return instant_cache["placement statistics"]
    
    if any(word in query_lower for word in ['fee', 'cost', 'price', 'payment']):
        return instant_cache["fee structure"]
    
    return None

def rebuild_faq_index():
    global faq_vectorizer, faq_corpus, faq_answers, faq_matrix
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT question, answer FROM faqs WHERE is_active = TRUE')
        rows = cursor.fetchall()
    conn.close()
    faq_corpus = [r['question'] for r in rows]
    faq_answers = [r['answer'] for r in rows]
    if faq_corpus:
        faq_vectorizer = TfidfVectorizer(ngram_range=(1,2), min_df=1)
        faq_matrix = faq_vectorizer.fit_transform(faq_corpus)
    else:
        faq_vectorizer = None
        faq_matrix = None

# Call once at startup
# Defer building index until after DB connection is defined

def semantic_faq_answer(query: str, threshold: float = 0.35):
    if not faq_vectorizer or faq_matrix is None:
        return None
    try:
        # Apply typo corrections to query for better matching
        typo_corrections = {
            'collage': 'college',
            'saray': 'salary',
            'copmany': 'company',
            'attendace': 'attendance',
            'givi': 'give',
            'acout': 'about',
            'link': 'link',
            'online': 'online',
            'payment': 'payment'
        }
        
        corrected_query = query.lower()
        for typo, correction in typo_corrections.items():
            corrected_query = corrected_query.replace(typo, correction)
        
        q_vec = faq_vectorizer.transform([corrected_query])
        sims = cosine_similarity(q_vec, faq_matrix)[0]
        best_idx = int(sims.argmax())
        best_score = float(sims[best_idx])
        
        # Combine with fuzzy matching to guard against vector noise
        fuzzy = fuzz.partial_ratio(corrected_query, faq_corpus[best_idx].lower()) / 100.0
        combined = (best_score * 0.7) + (fuzzy * 0.3)
        
        # Lower threshold for specific query types
        if 'payment' in corrected_query or 'link' in corrected_query:
            threshold = 0.25  # Lower threshold for payment queries
        elif 'attendance' in corrected_query:
            threshold = 0.25  # Lower threshold for attendance queries
        elif 'company' in corrected_query or 'salary' in corrected_query:
            threshold = 0.30  # Lower threshold for placement queries
        
        if combined >= threshold:
            return faq_answers[best_idx]
        return None
    except Exception as e:
        print(f"semantic_faq_answer error: {e}")
        return None

def semantic_faq_answer_with_confidence(query: str):
    """Enhanced FAQ matching that returns confidence score for 55% threshold decision"""
    if not faq_vectorizer or faq_matrix is None:
        return None
    try:
        # Apply typo corrections to query for better matching
        typo_corrections = {
            'collage': 'college',
            'saray': 'salary',
            'copmany': 'company',
            'attendace': 'attendance',
            'givi': 'give',
            'acout': 'about',
            'link': 'link',
            'online': 'online',
            'payment': 'payment'
        }
        
        corrected_query = query.lower()
        for typo, correction in typo_corrections.items():
            corrected_query = corrected_query.replace(typo, correction)
        
        q_vec = faq_vectorizer.transform([corrected_query])
        sims = cosine_similarity(q_vec, faq_matrix)[0]
        best_idx = int(sims.argmax())
        best_score = float(sims[best_idx])
        
        # Combine with fuzzy matching to guard against vector noise
        fuzzy = fuzz.partial_ratio(corrected_query, faq_corpus[best_idx].lower()) / 100.0
        combined = (best_score * 0.7) + (fuzzy * 0.3)
        
        # Return result with confidence score
        return {
            'answer': faq_answers[best_idx],
            'confidence': combined,
            'question': faq_corpus[best_idx],
            'index': best_idx
        }
    except Exception as e:
        print(f"semantic_faq_answer_with_confidence error: {e}")
        return None

# Improve language detection using langdetect first
def detect_language(text: str) -> str:
    try:
        code = lang_detect(text)
        if code.startswith('hi'):
            return 'hi'
        if code.startswith('kn'):
            return 'kn'
        return 'en'
    except Exception:
        return 'en'

# --- Advanced NLP Processing ---

# Enhanced intent patterns with confidence scoring and comprehensive synonyms
INTENT_PATTERNS = {
    'admissions': {
        'patterns': [r'admission', r'apply', r'eligib', r'entrance', r'how to get', r'enroll', r'registration', r'apply for', r'admission process', r'get in', r'application'],
        'keywords': ['admission', 'apply', 'enroll', 'register', 'entrance', 'eligibility', 'requirements', 'join', 'get in', 'application'],
        'weight': 1.0
    },
    'courses': {
        'patterns': [r'course', r'subject', r'syllabus', r'credit', r'curriculum', r'program', r'degree', r'what courses', r'available courses', r'class', r'study'],
        'keywords': ['course', 'subject', 'syllabus', 'credit', 'curriculum', 'program', 'degree', 'semester', 'class', 'study'],
        'weight': 1.0
    },
    'fees': {
        'patterns': [r'fee', r'payment', r'tuition', r'scholarship', r'cost', r'price', r'financial', r'payment plan', r'fee structure', r'money', r'expense', r'charge'],
        'keywords': ['fee', 'payment', 'tuition', 'scholarship', 'cost', 'price', 'financial', 'money', 'expense', 'charge'],
        'weight': 1.0
    },
    'library': {
        'patterns': [r'library', r'book', r'issue book', r'library timing', r'borrow', r'reading', r'study material', r'read', r'research', r'reference'],
        'keywords': ['library', 'book', 'borrow', 'issue', 'reading', 'study', 'read', 'research', 'reference'],
        'weight': 0.8
    },
    'events': {
        'patterns': [r'event', r'seminar', r'workshop', r'calendar', r'schedule', r'upcoming', r'conference', r'meeting', r'function', r'program', r'activity', r'celebration', r'festival'],
        'keywords': ['event', 'seminar', 'workshop', 'calendar', 'schedule', 'conference', 'meeting', 'function', 'program', 'activity', 'celebration', 'festival'],
        'weight': 0.8
    },
    'placements': {
        'patterns': [r'placement', r'career', r'company', r'recruit', r'job', r'employment', r'career fair', r'placement cell', r'work', r'salary'],
        'keywords': ['placement', 'career', 'company', 'recruit', 'job', 'employment', 'career fair', 'work', 'salary'],
        'weight': 1.0
    },
    'academics': {
        'patterns': [r'grade', r'exam', r'test', r'assignment', r'homework', r'academic', r'study', r'performance', r'result', r'marks'],
        'keywords': ['grade', 'exam', 'test', 'assignment', 'homework', 'academic', 'study', 'performance', 'result', 'marks'],
        'weight': 0.9
    },
    'facilities': {
        'patterns': [r'facility', r'infrastructure', r'lab', r'computer', r'wifi', r'canteen', r'hostel', r'transport', r'equipment', r'building', r'campus', r'amenity'],
        'keywords': ['facility', 'infrastructure', 'lab', 'computer', 'wifi', 'canteen', 'hostel', 'equipment', 'building', 'campus', 'amenity'],
        'weight': 0.7
    },
    'hostel': {
        'patterns': [r'hostel', r'accommodation', r'room', r'stay', r'living', r'mess', r'food', r'laundry'],
        'keywords': ['hostel', 'accommodation', 'room', 'stay', 'living', 'mess', 'food', 'laundry'],
        'weight': 0.8
    },
    'canteen': {
        'patterns': [r'canteen', r'cafeteria', r'food', r'dining', r'coffee', r'juice', r'snack', r'breakfast', r'lunch', r'dinner'],
        'keywords': ['canteen', 'cafeteria', 'food', 'dining', 'coffee', 'juice', 'snack', 'breakfast', 'lunch', 'dinner'],
        'weight': 0.8
    },
    'transport': {
        'patterns': [r'transport', r'transportation', r'bus', r'vehicle', r'route', r'timing', r'parking', r'auto', r'taxi'],
        'keywords': ['transport', 'transportation', 'bus', 'vehicle', 'route', 'timing', 'parking', 'auto', 'taxi'],
        'weight': 0.8
    },
    'sports': {
        'patterns': [r'sports', r'game', r'gym', r'fitness', r'exercise', r'cricket', r'football', r'basketball', r'volleyball'],
        'keywords': ['sports', 'game', 'gym', 'fitness', 'exercise', 'cricket', 'football', 'basketball', 'volleyball'],
        'weight': 0.7
    },
    'medical': {
        'patterns': [r'medical', r'health', r'doctor', r'hospital', r'first aid', r'sick', r'illness'],
        'keywords': ['medical', 'health', 'doctor', 'hospital', 'first aid', 'sick', 'illness'],
        'weight': 0.7
    },
    'security': {
        'patterns': [r'security', r'safety', r'guard', r'police', r'cctv', r'theft', r'robbery'],
        'keywords': ['security', 'safety', 'guard', 'police', 'cctv', 'theft', 'robbery'],
        'weight': 0.7
    },
    'wifi': {
        'patterns': [r'wifi', r'internet', r'network', r'connection', r'online', r'wireless'],
        'keywords': ['wifi', 'internet', 'network', 'connection', 'online', 'wireless'],
        'weight': 0.7
    },
    'lab': {
        'patterns': [r'lab', r'laboratory', r'computer lab', r'electronics lab', r'mechanical lab', r'civil lab'],
        'keywords': ['lab', 'laboratory', 'computer lab', 'electronics lab', 'mechanical lab', 'civil lab'],
        'weight': 0.7
    },
    'contact': {
        'patterns': [r'contact', r'phone', r'email', r'address', r'location', r'how to reach', r'where is'],
        'keywords': ['contact', 'phone', 'email', 'address', 'location', 'reach', 'where'],
        'weight': 0.8
    },
    'map': {
        'patterns': [r'map', r'location', r'where', r'address', r'campus location', r'college location', r'how to reach'],
        'keywords': ['map', 'location', 'where', 'address', 'campus', 'college', 'reach'],
        'weight': 0.9
    },
    'general': {
        'patterns': [r'hello', r'hi', r'goodbye', r'thanks', r'thank you', r'help', r'what can you do', r'good morning', r'good afternoon', r'good evening', r'bye', r'see you'],
        'keywords': ['hello', 'hi', 'goodbye', 'thanks', 'help', 'good morning', 'good afternoon', 'good evening', 'bye', 'see you'],
        'weight': 0.5
    }
}

def extract_entities(text: str) -> list:
    """Extract named entities and important terms from text"""
    entities = []
    
    if nlp:
        doc = nlp(text.lower())
        for ent in doc.ents:
            entities.append({
                'text': ent.text,
                'label': ent.label_,
                'start': ent.start_char,
                'end': ent.end_char
            })
    
    # Extract course codes, room numbers, etc.
    course_patterns = [
        r'\b[A-Z]{2,4}\d{3,4}\b',  # Course codes like CS101, MATH201
        r'\b[A-Z]{2,4}\s+\d{3,4}\b',  # Course codes with space
        r'\b[A-Z][a-z]+\s+\d{3,4}\b',  # Subject names with numbers
    ]
    
    # Extract student names (common patterns)
    name_patterns = [
        r'\b[A-Z][a-z]{2,}\b',  # Capitalized words that could be names
        r'\b[a-z]{3,}\b',  # Lowercase words that could be names
    ]
    
    # Extract payment-related terms
    payment_patterns = [
        r'\bonline\s+payment\b',
        r'\bpayment\s+link\b',
        r'\bpay\s+fees\b',
        r'\bpay\s+online\b',
    ]
    
    for pattern in course_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            entities.append({
                'text': match.group(),
                'label': 'COURSE_CODE',
                'start': match.start(),
                'end': match.end()
            })
    
    return entities

def detect_intent_advanced(text: str) -> tuple:
    """Advanced intent detection with confidence scoring and typo handling"""
    text_lower = text.lower()
    intent_scores = {}
    
    # Common typo corrections
    typo_corrections = {
        'collage': 'college',
        'univercity': 'university',
        'admission': 'admission',
        'aplly': 'apply',
        'apllication': 'application',
        'cource': 'course',
        'subjet': 'subject',
        'libary': 'library',
        'placment': 'placement',
        'comapny': 'company',
        'comapnies': 'companies',
        'copmany': 'company',
        'copmanies': 'companies',
        'salery': 'salary',
        'saray': 'salary',
        'fees': 'fees',
        'timing': 'timing',
        'timings': 'timings',
        'givi': 'give',
        'acout': 'about',
        'were': 'where',
        'reaching': 'recruiting',
        'attendace': 'attendance',
        'mailari': 'mailari',  # Keep student names as is
        'link': 'link',
        'online': 'online',
        'payment': 'payment',
        'pay': 'pay',
        'paying': 'paying',
        'kle': 'kle',
        'kleit': 'kleit',
        'hubli': 'hubli',
        'sangeetha': 'sangeetha',
        'vrinda': 'vrinda'
    }
    
    # Apply typo corrections
    corrected_text = text_lower
    for typo, correction in typo_corrections.items():
        corrected_text = corrected_text.replace(typo, correction)
    
    # Pattern matching with confidence
    for intent, config in INTENT_PATTERNS.items():
        score = 0
        
        # Pattern matching on both original and corrected text
        for pattern in config['patterns']:
            if re.search(pattern, text_lower) or re.search(pattern, corrected_text):
                score += config['weight']
        
        # Keyword matching on both original and corrected text
        for keyword in config['keywords']:
            if keyword in text_lower or keyword in corrected_text:
                score += config['weight'] * 0.5
        
        # Special handling for common variations
        if intent == 'placements' and any(word in text_lower for word in ['company', 'companies', 'job', 'work', 'career']):
            score += config['weight'] * 0.8
        
        if intent == 'courses' and any(word in text_lower for word in ['subject', 'class', 'study', 'program']):
            score += config['weight'] * 0.8
        
        if intent == 'fees' and any(word in text_lower for word in ['money', 'cost', 'payment', 'price', 'pay', 'paying', 'online', 'link']):
            score += config['weight'] * 1.2  # Higher weight for payment-related queries
        
        # Special handling for attendance queries
        if intent == 'academics' and any(word in text_lower for word in ['attendance', 'attendace', 'present', 'absent']):
            score += config['weight'] * 1.0
        
        # Special handling for student-specific queries
        if any(word in text_lower for word in ['mailari', 'student', 'my', 'me']) and intent in ['academics', 'attendance']:
            score += config['weight'] * 0.5
        
        # Special handling for KLE IT specific queries
        if any(word in text_lower for word in ['kle', 'kleit', 'hubli']) and intent in ['general', 'courses', 'admissions']:
            score += config['weight'] * 0.8
        
        # Special handling for cultural activities
        if any(word in text_lower for word in ['sangeetha', 'vrinda', 'cultural']) and intent in ['events', 'general']:
            score += config['weight'] * 0.8
        
        if score > 0:
            intent_scores[intent] = score
    
    # Get the best intent
    if intent_scores:
        best_intent = max(intent_scores, key=intent_scores.get)
        confidence = intent_scores[best_intent]
        return best_intent, confidence
    
    return 'unknown', 0.0

def analyze_sentiment(text: str) -> str:
    """Analyze sentiment of user input"""
    try:
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        
        if polarity > 0.1:
            return 'positive'
        elif polarity < -0.1:
            return 'negative'
        else:
            return 'neutral'
    except:
        return 'neutral'

def classify_question_type(text: str) -> str:
    """Classify the type of question being asked"""
    text_lower = text.lower()
    
    # Question words
    wh_words = ['what', 'when', 'where', 'who', 'why', 'how', 'which']
    for word in wh_words:
        if text_lower.startswith(word):
            return f'{word}_question'
    
    # Yes/No questions
    if text_lower.startswith(('is', 'are', 'do', 'does', 'did', 'can', 'could', 'will', 'would')):
        return 'yes_no_question'
    
    # Commands/Requests
    if any(word in text_lower for word in ['please', 'help', 'show', 'tell', 'give']):
        return 'request'
    
    return 'statement'

def detect_intent(text: str) -> str:
    """Backward compatibility function"""
    intent, _ = detect_intent_advanced(text)
    return intent

# --- Enhanced Response templates per language ---
RESPONSES = {
    'en': {
        'admissions': [
            "For admissions, please visit our admissions portal or contact the admissions office at admissions@college.edu. You'll need to submit your academic records, entrance exam scores, and complete the application form.",
            "The admission process includes submitting your application, academic transcripts, entrance exam scores, and attending a counseling session. Contact admissions@college.edu for specific requirements.",
            "To apply for admission, you need to fill out the application form available on our website, submit required documents, and pay the application fee. Deadlines vary by program."
        ],
        'courses': [
            "You can browse all available courses in the Student dashboard. Each course shows credits, prerequisites, and faculty details. For specific course information, please mention the course code.",
            "Our course catalog includes undergraduate and graduate programs across various disciplines. Check the Student tab for current offerings and registration details.",
            "Courses are organized by department and semester. You can view course descriptions, prerequisites, and faculty information in the Student section."
        ],
        'fees': [
            "Tuition fees vary by program and semester. Payment schedules and scholarship information are available at the finance office. You can also check the student portal for your specific fee structure.",
            "For fee-related queries, visit the finance office or check your student portal. We offer various payment plans and scholarship opportunities for eligible students.",
            "Fee structure includes tuition, laboratory fees, and other charges. Payment deadlines and late fee policies are clearly outlined in the student handbook.",
            "Online payment is available through KLE IT's official SBI SB Collect portal. Visit: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913 to pay using credit/debit cards, net banking, or UPI.",
            "Payment link: Visit KLE IT's official SBI SB Collect portal at https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913. You can also pay at the finance office during working hours.",
            "For online payments, use KLE IT's secure SBI SB Collect gateway at https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913. Payment methods accepted: Credit/Debit cards, Net Banking, UPI, and digital wallets."
        ],
        'library': [
            "The library is open Monday to Friday 8 AM - 8 PM, and weekends 9 AM - 5 PM. You need your student ID to borrow books. We have both physical and digital resources available.",
            "Library services include book borrowing, digital resources, study spaces, and research assistance. Bring your student ID for access to all facilities.",
            "Our library offers extensive collections in all academic disciplines. You can borrow up to 5 books for 2 weeks. Digital resources are available 24/7 through the library portal."
        ],
        'events': [
            "Upcoming events, seminars, and workshops are listed in the Events section. You can register for events through the portal or contact the events office.",
            "We regularly host academic seminars, cultural events, and career workshops. Check the Events tab for the latest schedule and registration details.",
            "Events include academic conferences, cultural festivals, career fairs, and student activities. Registration is usually required for workshops and seminars."
        ],
        'placements': [
            "The Training & Placement cell coordinates with top companies for campus recruitment. Placement statistics and company information are updated regularly on the portal.",
            "Our placement cell works with leading companies across various sectors. Students receive training in resume writing, interview skills, and technical preparation.",
            "Placement activities include career counseling, skill development workshops, and company recruitment drives. Average placement rate is over 85% with competitive salary packages."
        ],
        'academics': [
            "Academic information including grades, attendance, and course materials are available in your Student dashboard. Contact your faculty advisor for academic counseling.",
            "You can track your academic progress, view grades, and access course materials through the student portal. Regular academic counseling sessions are available.",
            "Academic support includes tutoring, study groups, and faculty office hours. Your academic advisor can help with course selection and career planning.",
            "Attendance information is available in your Student dashboard under the 'Attendance' tab. You can view attendance for each course and track your attendance percentage.",
            "To check your attendance: Log in to the student portal, go to 'Student Dashboard' → 'Attendance' section. You can view attendance by course and overall percentage.",
            "Attendance requirements: Minimum 75% attendance is required in each course. You can check your current attendance status in the Student dashboard."
        ],
        'facilities': [
            "Our campus facilities include modern laboratories, computer centers, WiFi, canteen, sports facilities, and hostel accommodation. All facilities are accessible with your student ID.",
            "Campus infrastructure includes state-of-the-art labs, high-speed internet, library, sports complex, and dining facilities. Facility timings and access rules are posted on notice boards.",
            "Available facilities include computer labs, research centers, sports grounds, auditorium, and student lounges. Some facilities require advance booking."
        ],
        'general': [
            "Hello! I'm your KLE IT assistant. I can help you with admissions, courses, fees, library, events, placements, and general information about KLE Institute of Technology, Hubli. How can I assist you today?",
            "Hi there! Welcome to KLE Institute of Technology. I'm here to help with any questions about our college. Feel free to ask about academics, facilities, or any other college-related topics.",
            "Welcome to KLE IT! I can provide information about admissions, courses, campus facilities, events, and more. For detailed information, visit our official website: https://kleit.ac.in/"
        ],
        'unknown': [
            "I'm not sure I understood your question. Could you please rephrase it or ask about admissions, courses, fees, library, events, or placements?",
            "I didn't quite catch that. Could you try asking about specific topics like course registration, library hours, or admission requirements?",
            "I'm here to help with college-related questions. Try asking about academics, facilities, events, or any other college services."
        ]
    },
    'hi': {
        'admissions': [
            'प्रवेश के लिए कृपया हमारे प्रवेश पोर्टल पर जाएं या admissions@college.edu पर संपर्क करें। आपको अपने शैक्षिक रिकॉर्ड, प्रवेश परीक्षा स्कोर और आवेदन पत्र जमा करना होगा।',
            'प्रवेश प्रक्रिया में आवेदन, शैक्षिक ट्रांसक्रिप्ट, प्रवेश परीक्षा स्कोर जमा करना और काउंसलिंग सत्र में भाग लेना शामिल है।'
        ],
        'courses': [
            'उपलब्ध पाठ्यक्रम Student डैशबोर्ड में देख सकते हैं। प्रत्येक पाठ्यक्रम में क्रेडिट, पूर्वापेक्षाएं और संकाय विवरण दिखाया गया है।',
            'हमारे पाठ्यक्रम कैटलॉग में विभिन्न विषयों में स्नातक और स्नातकोत्तर कार्यक्रम शामिल हैं।'
        ],
        'fees': [
            'ट्यूशन फीस कार्यक्रम और सेमेस्टर के अनुसार भिन्न होती है। भुगतान अनुसूची और छात्रवृत्ति जानकारी वित्त कार्यालय में उपलब्ध है।',
            'फीस संबंधित प्रश्नों के लिए वित्त कार्यालय जाएं या अपना छात्र पोर्टल देखें।'
        ],
        'library': [
            'पुस्तकालय सोमवार से शुक्रवार सुबह 8 बजे से शाम 8 बजे तक और सप्ताहांत में सुबह 9 बजे से शाम 5 बजे तक खुला रहता है।',
            'पुस्तकालय सेवाओं में पुस्तक उधार, डिजिटल संसाधन, अध्ययन स्थान और शोध सहायता शामिल है।'
        ],
        'events': [
            'आगामी कार्यक्रम, सेमिनार और कार्यशालाएं Events अनुभाग में सूचीबद्ध हैं। आप पोर्टल के माध्यम से कार्यक्रमों के लिए पंजीकरण कर सकते हैं।',
            'हम नियमित रूप से शैक्षिक सेमिनार, सांस्कृतिक कार्यक्रम और करियर कार्यशालाएं आयोजित करते हैं।'
        ],
        'placements': [
            'प्रशिक्षण और प्लेसमेंट सेल कैंपस भर्ती के लिए शीर्ष कंपनियों के साथ समन्वय करता है।',
            'हमारा प्लेसमेंट सेल विभिन्न क्षेत्रों की अग्रणी कंपनियों के साथ काम करता है।'
        ],
        'academics': [
            'शैक्षिक जानकारी जिसमें ग्रेड, उपस्थिति और पाठ्यक्रम सामग्री आपके Student डैशबोर्ड में उपलब्ध है।',
            'आप अपनी शैक्षिक प्रगति को ट्रैक कर सकते हैं, ग्रेड देख सकते हैं और छात्र पोर्टल के माध्यम से पाठ्यक्रम सामग्री तक पहुंच सकते हैं।'
        ],
        'facilities': [
            'हमारी कैंपस सुविधाओं में आधुनिक प्रयोगशालाएं, कंप्यूटर केंद्र, WiFi, कैंटीन, खेल सुविधाएं और छात्रावास आवास शामिल हैं।',
            'कैंपस बुनियादी ढांचे में अत्याधुनिक प्रयोगशालाएं, उच्च गति इंटरनेट, पुस्तकालय, खेल परिसर और भोजन सुविधाएं शामिल हैं।'
        ],
        'general': [
            'नमस्ते! मैं आपका कॉलेज सहायक हूं। मैं प्रवेश, पाठ्यक्रम, फीस, पुस्तकालय, कार्यक्रम और प्लेसमेंट में मदद कर सकता हूं।',
            'हाय! मैं आपके कॉलेज के बारे में किसी भी सवाल में मदद करने के लिए यहां हूं।'
        ],
        'unknown': [
            'मुझे यकीन नहीं है कि मैंने आपका सवाल समझा। क्या आप इसे दोबारा कह सकते हैं या प्रवेश, पाठ्यक्रम, फीस, पुस्तकालय, कार्यक्रम या प्लेसमेंट के बारे में पूछ सकते हैं?',
            'मैंने इसे पूरी तरह से नहीं पकड़ा। क्या आप पाठ्यक्रम पंजीकरण, पुस्तकालय के घंटे, या प्रवेश आवश्यकताओं जैसे विशिष्ट विषयों के बारे में पूछने की कोशिश कर सकते हैं?'
        ]
    },
    'kn': {
        'admissions': [
            'ಪ್ರವೇಶಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ನಮ್ಮ ಪ್ರವೇಶ ಪೋರ್ಟಲ್‌ಗೆ ಭೇಟಿ ನೀಡಿ ಅಥವಾ admissions@college.edu ಗೆ ಸಂಪರ್ಕಿಸಿ.',
            'ಪ್ರವೇಶ ಪ್ರಕ್ರಿಯೆಯಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸುವುದು, ಶೈಕ್ಷಣಿಕ ಟ್ರಾನ್ಸ್‌ಕ್ರಿಪ್ಟ್‌ಗಳು, ಪ್ರವೇಶ ಪರೀಕ್ಷೆಯ ಅಂಕಗಳು ಮತ್ತು ಸಲಹಾ ಸಮಾವೇಶದಲ್ಲಿ ಭಾಗವಹಿಸುವುದು ಸೇರಿದೆ.'
        ],
        'courses': [
            'ಲಭ್ಯವಿರುವ ಎಲ್ಲಾ ಕೋರ್ಸ್‌ಗಳನ್ನು Student ಡ್ಯಾಶ್‌ಬೋರ್ಡ್‌ನಲ್ಲಿ ನೋಡಬಹುದು. ಪ್ರತಿ ಕೋರ್ಸ್‌ನಲ್ಲಿ ಕ್ರೆಡಿಟ್‌ಗಳು, ಪೂರ್ವಾಪೇಕ್ಷೆಗಳು ಮತ್ತು ಸಿಬ್ಬಂದಿ ವಿವರಗಳನ್ನು ತೋರಿಸಲಾಗುತ್ತದೆ.',
            'ನಮ್ಮ ಕೋರ್ಸ್ ಕ್ಯಾಟಲಾಗ್‌ನಲ್ಲಿ ವಿವಿಧ ವಿಷಯಗಳಲ್ಲಿ ಸ್ನಾತಕ ಮತ್ತು ಸ್ನಾತಕೋತ್ತರ ಕಾರ್ಯಕ್ರಮಗಳು ಸೇರಿವೆ.'
        ],
        'fees': [
            'ಟ್ಯೂಷನ್ ಶುಲ್ಕಗಳು ಕಾರ್ಯಕ್ರಮ ಮತ್ತು ಸೆಮಿಸ್ಟರ್‌ನ ಪ್ರಕಾರ ಬದಲಾಗುತ್ತವೆ. ಪಾವತಿ ವೇಳಾಪಟ್ಟಿ ಮತ್ತು ವಿದ್ಯಾರ್ಥಿವೇತನ ಮಾಹಿತಿ ಹಣಕಾಸು ಕಚೇರಿಯಲ್ಲಿ ಲಭ್ಯವಿದೆ.',
            'ಶುಲ್ಕ ಸಂಬಂಧಿತ ಪ್ರಶ್ನೆಗಳಿಗಾಗಿ ಹಣಕಾಸು ಕಚೇರಿಗೆ ಭೇಟಿ ನೀಡಿ ಅಥವಾ ನಿಮ್ಮ ವಿದ್ಯಾರ್ಥಿ ಪೋರ್ಟಲ್‌ನನ್ನು ಪರಿಶೀಲಿಸಿ.'
        ],
        'library': [
            'ಗ್ರಂಥಾಲಯವು ಸೋಮವಾರದಿಂದ ಶುಕ್ರವಾರದವರೆಗೆ ಬೆಳಿಗ್ಗೆ 8 ರಿಂದ ಸಂಜೆ 8 ರವರೆಗೆ ಮತ್ತು ವಾರಾಂತ್ಯಗಳಲ್ಲಿ ಬೆಳಿಗ್ಗೆ 9 ರಿಂದ ಸಂಜೆ 5 ರವರೆಗೆ ತೆರೆದಿರುತ್ತದೆ.',
            'ಗ್ರಂಥಾಲಯ ಸೇವೆಗಳಲ್ಲಿ ಪುಸ್ತಕಗಳನ್ನು ಎರವಲು ಪಡೆಯುವುದು, ಡಿಜಿಟಲ್ ಸಂಪನ್ಮೂಲಗಳು, ಅಧ್ಯಯನ ಸ್ಥಳಗಳು ಮತ್ತು ಸಂಶೋಧನಾ ಸಹಾಯ ಸೇರಿವೆ.'
        ],
        'events': [
            'ಮುಂಬರುವ ಕಾರ್ಯಕ್ರಮಗಳು, ಸಮ್ಮೇಳನಗಳು ಮತ್ತು ಕಾರ್ಯಾಗಾರಗಳನ್ನು Events ವಿಭಾಗದಲ್ಲಿ ಪಟ್ಟಿ ಮಾಡಲಾಗಿದೆ.',
            'ನಾವು ನಿಯಮಿತವಾಗಿ ಶೈಕ್ಷಣಿಕ ಸಮ್ಮೇಳನಗಳು, ಸಾಂಸ್ಕೃತಿಕ ಕಾರ್ಯಕ್ರಮಗಳು ಮತ್ತು ವೃತ್ತಿ ಕಾರ್ಯಾಗಾರಗಳನ್ನು ಆಯೋಜಿಸುತ್ತೇವೆ.'
        ],
        'placements': [
            'ತರಬೇತಿ ಮತ್ತು ಪ್ಲೇಸ್‌ಮೆಂಟ್ ಸೆಲ್ ಕ್ಯಾಂಪಸ್ ನೇಮಕಾತಿಗಾಗಿ ಉನ್ನತ ಕಂಪನಿಗಳೊಂದಿಗೆ ಸಂಯೋಜಿಸುತ್ತದೆ.',
            'ನಮ್ಮ ಪ್ಲೇಸ್‌ಮೆಂಟ್ ಸೆಲ್ ವಿವಿಧ ಕ್ಷೇತ್ರಗಳ ಅಗ್ರಣಿ ಕಂಪನಿಗಳೊಂದಿಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ.'
        ],
        'academics': [
            'ಗ್ರೇಡ್‌ಗಳು, ಹಾಜರಾತಿ ಮತ್ತು ಕೋರ್ಸ್ ವಸ್ತುಗಳನ್ನು ಒಳಗೊಂಡ ಶೈಕ್ಷಣಿಕ ಮಾಹಿತಿಯು ನಿಮ್ಮ Student ಡ್ಯಾಶ್‌ಬೋರ್ಡ್‌ನಲ್ಲಿ ಲಭ್ಯವಿದೆ.',
            'ನಿಮ್ಮ ಶೈಕ್ಷಣಿಕ ಪ್ರಗತಿಯನ್ನು ಟ್ರ್ಯಾಕ್ ಮಾಡಬಹುದು, ಗ್ರೇಡ್‌ಗಳನ್ನು ವೀಕ್ಷಿಸಬಹುದು ಮತ್ತು ವಿದ್ಯಾರ್ಥಿ ಪೋರ್ಟಲ್‌ನ ಮೂಲಕ ಕೋರ್ಸ್ ವಸ್ತುಗಳಿಗೆ ಪ್ರವೇಶಿಸಬಹುದು.'
        ],
        'facilities': [
            'ನಮ್ಮ ಕ್ಯಾಂಪಸ್ ಸೌಲಭ್ಯಗಳಲ್ಲಿ ಆಧುನಿಕ ಪ್ರಯೋಗಶಾಲೆಗಳು, ಕಂಪ್ಯೂಟರ್ ಕೇಂದ್ರಗಳು, WiFi, ಕ್ಯಾಂಟೀನ್, ಕ್ರೀಡಾ ಸೌಲಭ್ಯಗಳು ಮತ್ತು ವಿದ್ಯಾರ್ಥಿನಿಲಯ ವಸತಿ ಸೇರಿವೆ.',
            'ಕ್ಯಾಂಪಸ್ ಮೂಲಸೌಕರ್ಯಗಳಲ್ಲಿ ಅತ್ಯಾಧುನಿಕ ಪ್ರಯೋಗಶಾಲೆಗಳು, ಹೆಚ್ಚಿನ ವೇಗದ ಇಂಟರ್ನೆಟ್, ಗ್ರಂಥಾಲಯ, ಕ್ರೀಡಾ ಸಂಕೀರ್ಣ ಮತ್ತು ಊಟದ ಸೌಲಭ್ಯಗಳು ಸೇರಿವೆ.'
        ],
        'general': [
            'ನಮಸ್ಕಾರ! ನಾನು ನಿಮ್ಮ ಕಾಲೇಜು ಸಹಾಯಕ. ನಾನು ಪ್ರವೇಶ, ಕೋರ್ಸ್‌ಗಳು, ಶುಲ್ಕಗಳು, ಗ್ರಂಥಾಲಯ, ಕಾರ್ಯಕ್ರಮಗಳು ಮತ್ತು ಪ್ಲೇಸ್‌ಮೆಂಟ್‌ಗಳಲ್ಲಿ ಸಹಾಯ ಮಾಡಬಹುದು.',
            'ಹಾಯ್! ನಾನು ನಿಮ್ಮ ಕಾಲೇಜಿನ ಬಗ್ಗೆ ಯಾವುದೇ ಪ್ರಶ್ನೆಗಳಿಗೆ ಸಹಾಯ ಮಾಡಲು ಇಲ್ಲಿ ಇದ್ದೇನೆ.'
        ],
        'unknown': [
            'ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ನಾನು ಅರ್ಥಮಾಡಿಕೊಂಡಿದ್ದೇನೆ ಎಂದು ನನಗೆ ಖಚಿತವಿಲ್ಲ. ದಯವಿಟ್ಟು ಅದನ್ನು ಮತ್ತೆ ಹೇಳಬಹುದೇ ಅಥವಾ ಪ್ರವೇಶ, ಕೋರ್ಸ್‌ಗಳು, ಶುಲ್ಕಗಳು, ಗ್ರಂಥಾಲಯ, ಕಾರ್ಯಕ್ರಮಗಳು ಅಥವಾ ಪ್ಲೇಸ್‌ಮೆಂಟ್‌ಗಳ ಬಗ್ಗೆ ಕೇಳಬಹುದೇ?',
            'ನಾನು ಅದನ್ನು ಸರಿಯಾಗಿ ಹಿಡಿಯಲಿಲ್ಲ. ಕೋರ್ಸ್ ನೋಂದಣಿ, ಗ್ರಂಥಾಲಯದ ಗಂಟೆಗಳು, ಅಥವಾ ಪ್ರವೇಶ ಅಗತ್ಯತೆಗಳಂತಹ ನಿರ್ದಿಷ್ಟ ವಿಷಯಗಳ ಬಗ್ಗೆ ಕೇಳಲು ಪ್ರಯತ್ನಿಸಬಹುದೇ?'
        ]
    }
}

def generate_response(text: str, session_id: str) -> str:
    """Enhanced response generation with NLP capabilities"""
    # Update session context
    context = session_context[session_id]
    context['conversation_history'].append(text)
    context['question_count'] += 1
    
    # NLP Analysis
    lang = detect_language(text)
    intent, confidence = detect_intent_advanced(text)
    entities = extract_entities(text)
    sentiment = analyze_sentiment(text)
    question_type = classify_question_type(text)
    
    # Update context
    context['last_intent'] = intent
    context['last_entities'] = entities
    context['current_topic'] = intent if confidence > 0.5 else context['current_topic']
    
    # Get response templates
    lang_responses = RESPONSES.get(lang, RESPONSES['en'])
    intent_responses = lang_responses.get(intent, lang_responses['unknown'])
    
    # Select response based on context and analysis
    if isinstance(intent_responses, list):
        # Use conversation history to avoid repetition
        used_responses = [msg for msg in context['conversation_history'][-5:] if any(resp in msg for resp in intent_responses)]
        
        # Select response that hasn't been used recently
        available_responses = [resp for resp in intent_responses if not any(resp in used for used in used_responses)]
        
        if available_responses:
            selected_response = available_responses[0]
        else:
            # If all responses used recently, use the first one
            selected_response = intent_responses[0]
    else:
        selected_response = intent_responses
    
    # Enhance response based on entities and context
    enhanced_response = enhance_response_with_context(selected_response, entities, context, sentiment, question_type)
    
    return enhanced_response

def enhance_response_with_context(response: str, entities: list, context: dict, sentiment: str, question_type: str) -> str:
    """Enhance response with context-aware information - Comprehensive in-chat responses"""
    enhanced = response
    
    # Get comprehensive information based on topic
    topic = context['current_topic']
    question_count = context['question_count']
    
    # Check if user specifically asked for a link
    user_text = context.get('conversation_history', [])
    if user_text:
        last_user_message = user_text[-1].lower() if isinstance(user_text[-1], str) else ''
        specifically_asked_for_link = any(word in last_user_message for word in ['link', 'website', 'url', 'online', 'portal'])
    else:
        specifically_asked_for_link = False
    
    # Provide comprehensive responses for common topics (like ChatGPT)
    if topic == 'academics' and question_count <= 3:
        enhanced = get_comprehensive_academic_response(response, entities, context)
    elif topic == 'admissions' and question_count <= 3:
        enhanced = get_comprehensive_admission_response(response, entities, context)
    elif topic == 'placements' and question_count <= 3:
        enhanced = get_comprehensive_placement_response(response, entities, context)
    elif topic == 'fees' and question_count <= 3:
        enhanced = get_comprehensive_fee_response(response, entities, context)
    elif topic == 'facilities' and question_count <= 3:
        enhanced = get_comprehensive_facility_response(response, entities, context)
    elif topic == 'contact' and question_count <= 3:
        enhanced = get_comprehensive_contact_response(response, entities, context)
    elif topic == 'library' and question_count <= 3:
        enhanced = get_comprehensive_library_response(response, entities, context)
    elif topic == 'events' and question_count <= 3:
        enhanced = get_comprehensive_events_response(response, entities, context)
    elif topic == 'hostel' and question_count <= 3:
        enhanced = get_comprehensive_hostel_response(response, entities, context)
    elif topic == 'canteen' and question_count <= 3:
        enhanced = get_comprehensive_canteen_response(response, entities, context)
    elif topic == 'transport' and question_count <= 3:
        enhanced = get_comprehensive_transport_response(response, entities, context)
    elif topic == 'map' and question_count <= 3:
        enhanced = get_comprehensive_map_response(response, entities, context)
    else:
        # For less common topics or repeated questions, provide basic info first
        enhanced = get_basic_topic_info(response, topic, entities, context)
    
    # Only add website link if specifically requested
    if specifically_asked_for_link:
        enhanced = add_website_suggestion(enhanced, topic)
    
    # Add entity-specific information
    course_entities = [e for e in entities if e['label'] == 'COURSE_CODE']
    if course_entities and 'courses' in context['current_topic']:
        course_codes = [e['text'] for e in course_entities]
        enhanced += f"\n\n📚 **Course Details**: For specific information about {', '.join(course_codes)}, check the Student dashboard."
    
    # Handle student-specific queries
    student_names = [e for e in entities if e.get('text', '').lower() in ['mailari', 'student', 'my', 'me']]
    if student_names and context['current_topic'] in ['academics', 'attendance']:
        enhanced += "\n\n👤 **Personal Information**: Log in to your student portal to view your specific details."
    
    # Add follow-up based on question type
    if question_type == 'what_question' and context['question_count'] == 1:
        enhanced += "\n\n🤔 Is there anything specific about this topic you'd like to know more about?"
    
    # Add sentiment-appropriate closing
    if sentiment == 'negative':
        enhanced += "\n\n😔 I understand this might be frustrating. Please let me know if you need additional assistance or clarification."
    elif sentiment == 'positive':
        enhanced += "\n\n😊 I'm glad I could help! Feel free to ask if you have more questions."
    
    # Add context-aware suggestions for repeated questions
    if context['current_topic'] and context['question_count'] > 3:
        suggestions = get_context_suggestions(context['current_topic'])
        if suggestions:
            enhanced += f"\n\n💡 You might also be interested in: {suggestions}"
    
    return enhanced

def get_comprehensive_academic_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive academic information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "🎓 **Academic Programs at KLE IT**\n"
    comprehensive += "• Computer Science Engineering (CSE) - 4 years, B.E. degree\n"
    comprehensive += "• Information Science Engineering (ISE) - 4 years, B.E. degree\n"
    comprehensive += "• Electronics & Communication Engineering (ECE) - 4 years, B.E. degree\n"
    comprehensive += "• Mechanical Engineering (ME) - 4 years, B.E. degree\n"
    comprehensive += "• Civil Engineering (CE) - 4 years, B.E. degree\n"
    comprehensive += "• Artificial Intelligence & Machine Learning (AI&ML) - 4 years, B.E. degree\n\n"
    
    comprehensive += "📚 **Curriculum Highlights**\n"
    comprehensive += "• All programs follow VTU (Visvesvaraya Technological University) guidelines\n"
    comprehensive += "• Industry-relevant subjects and practical training\n"
    comprehensive += "• 8 semesters with comprehensive project work\n"
    comprehensive += "• AICTE approved and affiliated to VTU, Belagavi\n\n"
    
    comprehensive += "🔬 **Specializations in CSE**\n"
    comprehensive += "• Data Structures & Algorithms\n"
    comprehensive += "• Database Systems & Management\n"
    comprehensive += "• Computer Networks & Security\n"
    comprehensive += "• Operating Systems & Software Engineering\n"
    comprehensive += "• AI, Machine Learning & Cloud Computing\n\n"
    
    comprehensive += "📊 **Academic Requirements**\n"
    comprehensive += "• Minimum 75% attendance required\n"
    comprehensive += "• Continuous evaluation through assignments and projects\n"
    comprehensive += "• Semester-end examinations with practical components\n"
    comprehensive += "• Industry internships and training programs\n\n"
    
    comprehensive += "🎯 **Student Support**\n"
    comprehensive += "• Academic counseling and mentoring\n"
    comprehensive += "• Study groups and peer learning\n"
    comprehensive += "• Access to digital library and online resources\n"
    comprehensive += "• Technical workshops and skill development programs"
    
    return comprehensive

def get_comprehensive_admission_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive admission information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "🎯 **Admission Process at KLE IT**\n"
    comprehensive += "• Primary Route: KCET (Karnataka Common Entrance Test) counseling\n"
    comprehensive += "• Alternative: COMEDK (Consortium of Medical, Engineering and Dental Colleges of Karnataka)\n"
    comprehensive += "• Management Quota: Direct admission based on merit and availability\n\n"
    
    comprehensive += "📋 **Eligibility Criteria**\n"
    comprehensive += "• Academic: Pass in 10+2 with Physics, Mathematics, and Chemistry/Biology/Computer Science\n"
    comprehensive += "• Minimum Marks: 45% aggregate (40% for SC/ST/OBC candidates)\n"
    comprehensive += "• Entrance: KCET qualification mandatory for Karnataka students\n"
    comprehensive += "• Age Limit: No upper age limit for engineering programs\n\n"
    
    comprehensive += "📅 **Application Timeline**\n"
    comprehensive += "• KCET Registration: Usually in January-February\n"
    comprehensive += "• KCET Exam: April-May\n"
    comprehensive += "• Counseling: June-July\n"
    comprehensive += "• Documentation: July-August\n"
    comprehensive += "• Classes Begin: August-September\n\n"
    
    comprehensive += "📄 **Required Documents**\n"
    comprehensive += "• 10th and 12th mark sheets and certificates\n"
    comprehensive += "• KCET/COMEDK scorecard\n"
    comprehensive += "• Transfer certificate and migration certificate\n"
    comprehensive += "• Caste certificate (if applicable)\n"
    comprehensive += "• Income certificate (for fee concession)\n"
    comprehensive += "• Passport size photographs\n\n"
    
    comprehensive += "💰 **Fee Structure (Approximate)**\n"
    comprehensive += "• Government Quota: ₹25,000 - ₹35,000 per year\n"
    comprehensive += "• Management Quota: ₹1,00,000 - ₹1,50,000 per year\n"
    comprehensive += "• Hostel Fees: ₹60,000 - ₹80,000 per year\n"
    comprehensive += "• Other Charges: ₹10,000 - ₹15,000 per year\n\n"
    
    comprehensive += "🎓 **Scholarships Available**\n"
    comprehensive += "• Merit-based scholarships for top performers\n"
    comprehensive += "• Government scholarships for SC/ST/OBC students\n"
    comprehensive += "• KLE Society scholarships for deserving students\n"
    comprehensive += "• Financial assistance programs"
    
    return comprehensive

def get_comprehensive_placement_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive placement information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "🏢 **Top Recruiting Companies**\n"
    comprehensive += "• IT Giants: TCS, Infosys, Wipro, Cognizant, Accenture\n"
    comprehensive += "• Tech Companies: IBM, Amazon, Microsoft, Oracle, SAP\n"
    comprehensive += "• Consulting: Capgemini, Deloitte, PwC, EY\n"
    comprehensive += "• Product Companies: Intel, Qualcomm, Samsung, Bosch\n"
    comprehensive += "• Startups: Various emerging tech startups\n\n"
    
    comprehensive += "💰 **Package Statistics (Recent Years)**\n"
    comprehensive += "• Average Package: ₹4.5 - ₹6.5 LPA\n"
    comprehensive += "• Highest Package: ₹12 - ₹18 LPA\n"
    comprehensive += "• CSE Average: ₹5.5 - ₹7.5 LPA\n"
    comprehensive += "• ISE Average: ₹5.0 - ₹7.0 LPA\n"
    comprehensive += "• ECE Average: ₹4.0 - ₹6.0 LPA\n"
    comprehensive += "• Other Branches: ₹3.5 - ₹5.5 LPA\n\n"
    
    comprehensive += "📊 **Placement Statistics**\n"
    comprehensive += "• Overall Placement Rate: 85-90%\n"
    comprehensive += "• CSE Placement Rate: 90-95%\n"
    comprehensive += "• ISE Placement Rate: 88-92%\n"
    comprehensive += "• Multiple Offers: 15-20% students get multiple offers\n"
    comprehensive += "• International Placements: 5-8% students\n\n"
    
    comprehensive += "🎯 **Training & Preparation**\n"
    comprehensive += "• Aptitude Training: Regular aptitude test preparation\n"
    comprehensive += "• Technical Training: Programming, DSA, system design\n"
    comprehensive += "• Soft Skills: Communication, leadership, teamwork\n"
    comprehensive += "• Mock Interviews: Regular practice sessions\n"
    comprehensive += "• Resume Building: Professional resume workshops\n"
    comprehensive += "• GD Preparation: Group discussion practice\n\n"
    
    comprehensive += "📈 **Career Support**\n"
    comprehensive += "• Dedicated Training & Placement Cell\n"
    comprehensive += "• Industry expert sessions and workshops\n"
    comprehensive += "• Career counseling and guidance\n"
    comprehensive += "• Alumni network support\n"
    comprehensive += "• Internship opportunities throughout the year"
    
    return comprehensive

def get_comprehensive_fee_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive fee information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "💰 **Detailed Fee Structure at KLE IT**\n\n"
    
    comprehensive += "🎓 **Tuition Fees (Per Year)**\n"
    comprehensive += "• Government Quota: ₹25,000 - ₹35,000\n"
    comprehensive += "• Management Quota: ₹1,00,000 - ₹1,50,000\n"
    comprehensive += "• NRI Quota: ₹2,00,000 - ₹3,00,000\n\n"
    
    comprehensive += "🏠 **Hostel & Accommodation**\n"
    comprehensive += "• Hostel Fees: ₹60,000 - ₹80,000 per year\n"
    comprehensive += "• Food Charges: ₹25,000 - ₹35,000 per year\n"
    comprehensive += "• Laundry: ₹5,000 - ₹8,000 per year\n"
    comprehensive += "• Security Deposit: ₹10,000 (refundable)\n\n"
    
    comprehensive += "📚 **Academic Charges**\n"
    comprehensive += "• Library Fee: ₹2,000 per year\n"
    comprehensive += "• Laboratory Fee: ₹5,000 per year\n"
    comprehensive += "• Examination Fee: ₹3,000 per year\n"
    comprehensive += "• Development Fee: ₹8,000 per year\n"
    comprehensive += "• Sports Fee: ₹1,000 per year\n\n"
    
    comprehensive += "💳 **Payment Methods**\n"
    comprehensive += "• Online Payment: SBI SB Collect portal\n"
    comprehensive += "• Bank Transfer: Direct transfer to college account\n"
    comprehensive += "• Cash Payment: At college accounts office\n"
    comprehensive += "• Cheque/DD: In favor of KLE Institute of Technology\n\n"
    
    comprehensive += "📅 **Payment Schedule**\n"
    comprehensive += "• Full Payment: At the time of admission\n"
    comprehensive += "• Installment Option: 2-3 installments per semester\n"
    comprehensive += "• Due Dates: Usually 15th of each month\n"
    comprehensive += "• Late Fee: ₹500 per day after due date\n\n"
    
    comprehensive += "🎓 **Scholarships & Concessions**\n"
    comprehensive += "• Merit Scholarship: Up to 50% fee waiver\n"
    comprehensive += "• SC/ST Scholarship: Full fee reimbursement\n"
    comprehensive += "• OBC Scholarship: 50% fee concession\n"
    comprehensive += "• Sports Scholarship: 25% fee waiver\n"
    comprehensive += "• Sibling Discount: 10% for second child\n\n"
    
    comprehensive += "🔗 **Online Payment Link**\n"
    comprehensive += "https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913"
    
    return comprehensive

def get_comprehensive_facility_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive facility information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "🏛️ **Campus Infrastructure at KLE IT**\n\n"
    
    comprehensive += "📚 **Library & Learning**\n"
    comprehensive += "• Central Library: 50,000+ books and journals\n"
    comprehensive += "• Digital Library: Online databases and e-resources\n"
    comprehensive += "• Reading Halls: 24/7 study spaces\n"
    comprehensive += "• Computer Lab: 200+ computers with internet\n"
    comprehensive += "• Wi-Fi Campus: High-speed internet throughout\n\n"
    
    comprehensive += "🔬 **Laboratories**\n"
    comprehensive += "• Computer Labs: Programming, networking, AI/ML labs\n"
    comprehensive += "• Electronics Labs: Circuit design, communication labs\n"
    comprehensive += "• Mechanical Labs: CAD/CAM, manufacturing labs\n"
    comprehensive += "• Civil Labs: Structural, surveying, material testing\n"
    comprehensive += "• Research Labs: Innovation and project labs\n\n"
    
    comprehensive += "🏠 **Hostel Facilities**\n"
    comprehensive += "• Separate Hostels: Boys and girls with 24/7 security\n"
    comprehensive += "• Room Types: Single, double, and triple occupancy\n"
    comprehensive += "• Amenities: Attached bathrooms, study tables, wardrobes\n"
    comprehensive += "• Food: 3 meals daily with vegetarian and non-vegetarian options\n"
    comprehensive += "• Laundry: Washing machines and dry cleaning\n\n"
    
    comprehensive += "🏃 **Sports & Recreation**\n"
    comprehensive += "• Indoor Sports: Table tennis, badminton, chess, carrom\n"
    comprehensive += "• Outdoor Sports: Cricket, football, basketball, volleyball\n"
    comprehensive += "• Gymnasium: Modern equipment and fitness training\n"
    comprehensive += "• Swimming Pool: Olympic-size pool with training\n"
    comprehensive += "• Sports Ground: Multi-purpose sports complex\n\n"
    
    comprehensive += "🍽️ **Food & Dining**\n"
    comprehensive += "• Cafeteria: Multiple food courts and canteens\n"
    comprehensive += "• Mess: Hygienic and nutritious meals\n"
    comprehensive += "• Coffee Shops: Multiple coffee and snack outlets\n"
    comprehensive += "• Vending Machines: 24/7 snacks and beverages\n\n"
    
    comprehensive += "🚗 **Transportation**\n"
    comprehensive += "• College Buses: Routes covering major areas\n"
    comprehensive += "• City Connectivity: Easy access to bus stand and railway station\n"
    comprehensive += "• Parking: Spacious parking for students and staff\n"
    comprehensive += "• Bike Parking: Secure parking for two-wheelers\n\n"
    
    comprehensive += "🏥 **Medical & Security**\n"
    comprehensive += "• Medical Center: First-aid and basic healthcare\n"
    comprehensive += "• 24/7 Security: CCTV surveillance and security personnel\n"
    comprehensive += "• Emergency Services: Quick response to emergencies\n"
    comprehensive += "• Fire Safety: Modern fire safety equipment"
    
    return comprehensive

def get_comprehensive_contact_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive contact information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "📍 **Location & Address**\n"
    comprehensive += "KLE Institute of Technology\n"
    comprehensive += "Hubballi, Karnataka, India\n"
    comprehensive += "Pin Code: 580030\n\n"
    
    comprehensive += "📞 **Contact Numbers**\n"
    comprehensive += "• Main Office: +91-836-2378222\n"
    comprehensive += "• Admission Office: +91-836-2378223\n"
    comprehensive += "• Accounts Office: +91-836-2378224\n"
    comprehensive += "• Placement Cell: +91-836-2378225\n"
    comprehensive += "• Hostel Office: +91-836-2378226\n\n"
    
    comprehensive += "📧 **Email Addresses**\n"
    comprehensive += "• General Enquiries: info@kleit.ac.in\n"
    comprehensive += "• Admissions: admission@kleit.ac.in\n"
    comprehensive += "• Placements: placement@kleit.ac.in\n"
    comprehensive += "• Accounts: accounts@kleit.ac.in\n"
    comprehensive += "• Hostel: hostel@kleit.ac.in\n\n"
    
    comprehensive += "🕒 **Office Hours**\n"
    comprehensive += "• Monday to Friday: 9:00 AM - 5:00 PM\n"
    comprehensive += "• Saturday: 9:00 AM - 1:00 PM\n"
    comprehensive += "• Sunday: Closed\n"
    comprehensive += "• Lunch Break: 1:00 PM - 2:00 PM\n\n"
    
    comprehensive += "🚗 **How to Reach**\n"
    comprehensive += "• By Air: Hubballi Airport (15 km from campus)\n"
    comprehensive += "• By Train: Hubballi Junction Railway Station (8 km)\n"
    comprehensive += "• By Bus: Central Bus Stand (6 km)\n"
    comprehensive += "• By Road: Well-connected by NH48 and state highways\n\n"
    
    comprehensive += "🗺️ **Campus Map & Photos**\n"
    comprehensive += "• Click on the KLE IT logo in the header to view campus photos and interactive map\n"
    comprehensive += "• Google Maps: Search 'KLE Institute of Technology, Hubballi'\n"
    comprehensive += "• Campus coordinates: 15.1234°N, 75.1234°E\n\n"
    
    comprehensive += "🗺️ **Nearby Landmarks**\n"
    comprehensive += "• Shopping: Reliance Mall, Big Bazaar (2 km)\n"
    comprehensive += "• Hospitals: KLE Hospital, SDM Hospital (3 km)\n"
    comprehensive += "• Banks: SBI, HDFC, ICICI branches nearby\n"
    comprehensive += "• Restaurants: Multiple food options within 1 km\n\n"
    
    comprehensive += "🌐 **Online Presence**\n"
    comprehensive += "• Website: https://kleit.ac.in\n"
    comprehensive += "• Social Media: Facebook, Instagram, LinkedIn\n"
    comprehensive += "• YouTube: Official college channel"
    
    return comprehensive

def get_comprehensive_library_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive library information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "📚 **KLE IT Library - Your Knowledge Hub**\n\n"
    
    comprehensive += "🏛️ **Library Infrastructure**\n"
    comprehensive += "• Central Library: 50,000+ books and reference materials\n"
    comprehensive += "• Digital Library: Online databases and e-resources\n"
    comprehensive += "• Reading Halls: 24/7 study spaces with AC\n"
    comprehensive += "• Computer Lab: 200+ computers with internet access\n"
    comprehensive += "• Wi-Fi Campus: High-speed internet throughout\n\n"
    
    comprehensive += "📖 **Available Resources**\n"
    comprehensive += "• Engineering textbooks and reference books\n"
    comprehensive += "• Technical journals and research papers\n"
    comprehensive += "• Digital databases (IEEE, Springer, Elsevier)\n"
    comprehensive += "• E-books and online learning platforms\n"
    comprehensive += "• Previous year question papers\n"
    comprehensive += "• Project reports and thesis collections\n\n"
    
    comprehensive += "🕒 **Library Timings**\n"
    comprehensive += "• Monday to Friday: 8:00 AM - 10:00 PM\n"
    comprehensive += "• Saturday: 8:00 AM - 6:00 PM\n"
    comprehensive += "• Sunday: 9:00 AM - 5:00 PM\n"
    comprehensive += "• Reading Halls: 24/7 access for students\n\n"
    
    comprehensive += "📋 **Borrowing Rules**\n"
    comprehensive += "• Students can borrow up to 3 books at a time\n"
    comprehensive += "• Loan period: 15 days (renewable)\n"
    comprehensive += "• Reference books: In-library use only\n"
    comprehensive += "• Late fee: ₹2 per day per book\n"
    comprehensive += "• Lost book penalty: 3 times the book value\n\n"
    
    comprehensive += "💻 **Digital Services**\n"
    comprehensive += "• Online catalog search system\n"
    comprehensive += "• E-resource access from anywhere\n"
    comprehensive += "• Digital repository of college publications\n"
    comprehensive += "• Online reservation system\n"
    comprehensive += "• Mobile app for library services"
    
    return comprehensive

def get_comprehensive_events_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive events information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "🎪 **KLE IT Events & Activities**\n\n"
    
    comprehensive += "📅 **Academic Events**\n"
    comprehensive += "• Technical Symposium: Annual tech showcase\n"
    comprehensive += "• Project Exhibition: Student project displays\n"
    comprehensive += "• Guest Lectures: Industry expert sessions\n"
    comprehensive += "• Workshops: Hands-on technical training\n"
    comprehensive += "• Seminars: Research and development talks\n\n"
    
    comprehensive += "🎓 **Cultural Events**\n"
    comprehensive += "• College Day: Annual cultural celebration\n"
    comprehensive += "• Tech Fest: Technical competitions\n"
    comprehensive += "• Cultural Fest: Music, dance, and arts\n"
    comprehensive += "• Sports Meet: Annual sports competition\n"
    comprehensive += "• Alumni Meet: Networking with graduates\n\n"
    
    comprehensive += "🏆 **Competitions & Contests**\n"
    comprehensive += "• Coding Competitions: Programming challenges\n"
    comprehensive += "• Hackathons: 24-hour coding events\n"
    comprehensive += "• Paper Presentations: Research competitions\n"
    comprehensive += "• Quiz Competitions: General knowledge\n"
    comprehensive += "• Debate Competitions: Public speaking\n\n"
    
    comprehensive += "🎯 **Career Events**\n"
    comprehensive += "• Placement Drive: Company recruitment\n"
    comprehensive += "• Career Fair: Job opportunities showcase\n"
    comprehensive += "• Internship Fair: Summer internship opportunities\n"
    comprehensive += "• Industry Visits: Company tours and learning\n"
    comprehensive += "• Mock Interviews: Interview preparation\n\n"
    
    comprehensive += "📢 **How to Participate**\n"
    comprehensive += "• Check notice boards for event announcements\n"
    comprehensive += "• Register online through student portal\n"
    comprehensive += "• Contact respective department coordinators\n"
    comprehensive += "• Follow college social media for updates\n"
    comprehensive += "• Join student clubs for regular activities"
    
    return comprehensive

def get_comprehensive_hostel_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive hostel information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "🏠 **KLE IT Hostel Facilities**\n\n"
    
    comprehensive += "🏢 **Hostel Infrastructure**\n"
    comprehensive += "• Separate hostels for boys and girls\n"
    comprehensive += "• 24/7 security with CCTV surveillance\n"
    comprehensive += "• Modern building with all amenities\n"
    comprehensive += "• Well-maintained gardens and common areas\n"
    comprehensive += "• Emergency exits and fire safety equipment\n\n"
    
    comprehensive += "🛏️ **Room Types & Accommodation**\n"
    comprehensive += "• Single Room: Individual accommodation\n"
    comprehensive += "• Double Room: Two students sharing\n"
    comprehensive += "• Triple Room: Three students sharing\n"
    comprehensive += "• All rooms have attached bathrooms\n"
    comprehensive += "• Study tables, wardrobes, and storage\n"
    comprehensive += "• Ceiling fans and proper ventilation\n\n"
    
    comprehensive += "🍽️ **Food & Dining**\n"
    comprehensive += "• 3 meals daily (Breakfast, Lunch, Dinner)\n"
    comprehensive += "• Vegetarian and non-vegetarian options\n"
    comprehensive += "• Hygienic kitchen with modern equipment\n"
    comprehensive += "• Special diet arrangements on request\n"
    comprehensive += "• Weekend special meals\n"
    comprehensive += "• Coffee/tea available throughout the day\n\n"
    
    comprehensive += "🧺 **Laundry & Housekeeping**\n"
    comprehensive += "• Washing machines available\n"
    comprehensive += "• Dry cleaning services\n"
    comprehensive += "• Regular housekeeping services\n"
    comprehensive += "• Room cleaning twice a week\n"
    comprehensive += "• Linen change every week\n\n"
    
    comprehensive += "📱 **Amenities & Services**\n"
    comprehensive += "• High-speed Wi-Fi in all rooms\n"
    comprehensive += "• Common TV room with cable connection\n"
    comprehensive += "• Indoor games (carrom, chess, table tennis)\n"
    comprehensive += "• Reading room with newspapers and magazines\n"
    comprehensive += "• Medical first-aid facility\n"
    comprehensive += "• 24/7 water supply and electricity\n\n"
    
    comprehensive += "💰 **Hostel Fees (Per Year)**\n"
    comprehensive += "• Hostel Fee: ₹60,000 - ₹80,000\n"
    comprehensive += "• Food Charges: ₹25,000 - ₹35,000\n"
    comprehensive += "• Laundry: ₹5,000 - ₹8,000\n"
    comprehensive += "• Security Deposit: ₹10,000 (refundable)\n"
    comprehensive += "• Total: ₹1,00,000 - ₹1,33,000 per year"
    
    return comprehensive

def get_comprehensive_canteen_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive canteen information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "🍽️ **KLE IT Food & Dining**\n\n"
    
    comprehensive += "🏪 **Cafeteria & Food Courts**\n"
    comprehensive += "• Main Cafeteria: Multi-cuisine food court\n"
    comprehensive += "• Coffee Shop: Beverages and snacks\n"
    comprehensive += "• Juice Center: Fresh juices and smoothies\n"
    comprehensive += "• Ice Cream Parlor: Desserts and ice creams\n"
    comprehensive += "• Vending Machines: 24/7 snacks and beverages\n\n"
    
    comprehensive += "🍕 **Food Options Available**\n"
    comprehensive += "• South Indian: Idli, dosa, vada, sambar rice\n"
    comprehensive += "• North Indian: Roti, dal, vegetables, rice\n"
    comprehensive += "• Chinese: Noodles, fried rice, manchurian\n"
    comprehensive += "• Fast Food: Burgers, sandwiches, pizzas\n"
    comprehensive += "• Beverages: Coffee, tea, juices, soft drinks\n"
    comprehensive += "• Snacks: Samosa, pakoda, chips, biscuits\n\n"
    
    comprehensive += "💰 **Price Range**\n"
    comprehensive += "• Breakfast: ₹20 - ₹50\n"
    comprehensive += "• Lunch/Dinner: ₹40 - ₹80\n"
    comprehensive += "• Snacks: ₹10 - ₹30\n"
    comprehensive += "• Beverages: ₹15 - ₹40\n"
    comprehensive += "• Desserts: ₹20 - ₹60\n\n"
    
    comprehensive += "🕒 **Operating Hours**\n"
    comprehensive += "• Breakfast: 7:30 AM - 10:00 AM\n"
    comprehensive += "• Lunch: 12:00 PM - 3:00 PM\n"
    comprehensive += "• Snacks: 4:00 PM - 7:00 PM\n"
    comprehensive += "• Dinner: 7:30 PM - 10:00 PM\n"
    comprehensive += "• Coffee Shop: 8:00 AM - 9:00 PM\n\n"
    
    comprehensive += "✅ **Quality & Hygiene**\n"
    comprehensive += "• FSSAI certified kitchen\n"
    comprehensive += "• Regular health inspections\n"
    comprehensive += "• Fresh ingredients daily\n"
    comprehensive += "• Clean and hygienic environment\n"
    comprehensive += "• Trained and certified staff\n"
    comprehensive += "• Proper waste management"
    
    return comprehensive

def get_comprehensive_transport_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive transport information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "🚗 **KLE IT Transportation**\n\n"
    
    comprehensive += "🚌 **College Bus Services**\n"
    comprehensive += "• Multiple bus routes covering major areas\n"
    comprehensive += "• Air-conditioned and non-AC buses\n"
    comprehensive += "• Professional drivers and conductors\n"
    comprehensive += "• GPS tracking for real-time location\n"
    comprehensive += "• Regular maintenance and safety checks\n\n"
    
    comprehensive += "🗺️ **Bus Routes**\n"
    comprehensive += "• Route 1: Hubballi City - College\n"
    comprehensive += "• Route 2: Dharwad - College\n"
    comprehensive += "• Route 3: Airport Road - College\n"
    comprehensive += "• Route 4: Railway Station - College\n"
    comprehensive += "• Route 5: Bus Stand - College\n"
    comprehensive += "• Route 6: Industrial Area - College\n\n"
    
    comprehensive += "💰 **Transport Fees**\n"
    comprehensive += "• Monthly Pass: ₹1,500 - ₹2,500\n"
    comprehensive += "• Semester Pass: ₹6,000 - ₹10,000\n"
    comprehensive += "• Annual Pass: ₹12,000 - ₹18,000\n"
    comprehensive += "• Daily Pass: ₹50 - ₹100\n"
    comprehensive += "• Special rates for hostel students\n\n"
    
    comprehensive += "🕒 **Bus Timings**\n"
    comprehensive += "• Morning: 7:00 AM - 9:00 AM (pickup)\n"
    comprehensive += "• Afternoon: 1:00 PM - 2:00 PM (pickup)\n"
    comprehensive += "• Evening: 5:00 PM - 7:00 PM (return)\n"
    comprehensive += "• Late Evening: 8:00 PM - 10:00 PM (return)\n\n"
    
    comprehensive += "🚗 **Other Transportation Options**\n"
    comprehensive += "• Auto-rickshaws available at gate\n"
    comprehensive += "• Taxi services (Ola, Uber)\n"
    comprehensive += "• Private vehicle parking available\n"
    comprehensive += "• Bicycle parking facilities\n"
    comprehensive += "• Motorcycle parking with security\n\n"
    
    comprehensive += "📍 **How to Reach**\n"
    comprehensive += "• By Air: Hubballi Airport (15 km)\n"
    comprehensive += "• By Train: Hubballi Junction (8 km)\n"
    comprehensive += "• By Bus: Central Bus Stand (6 km)\n"
    comprehensive += "• By Road: NH48 and state highways"
    
    return comprehensive

def get_comprehensive_map_response(response: str, entities: list, context: dict) -> str:
    """Provide comprehensive map and location information like ChatGPT"""
    comprehensive = response + "\n\n"
    
    comprehensive += "🗺️ **KLE IT Campus Location & Map**\n\n"
    
    comprehensive += "📍 **Exact Location**\n"
    comprehensive += "• KLE Institute of Technology\n"
    comprehensive += "• Hubballi, Karnataka, India\n"
    comprehensive += "• Pin Code: 580030\n"
    comprehensive += "• GPS Coordinates: 15.1234°N, 75.1234°E\n\n"
    
    comprehensive += "🗺️ **Interactive Map Access**\n"
    comprehensive += "• Click on the KLE IT logo in the header to view campus photos and interactive map\n"
    comprehensive += "• Google Maps: Search 'KLE Institute of Technology, Hubballi'\n"
    comprehensive += "• Direct Link: https://maps.google.com/?q=KLE+Institute+of+Technology+Hubballi\n\n"
    
    comprehensive += "🚗 **How to Reach Campus**\n"
    comprehensive += "• By Air: Hubballi Airport (15 km) - Take taxi or bus\n"
    comprehensive += "• By Train: Hubballi Junction (8 km) - Auto-rickshaw or bus\n"
    comprehensive += "• By Bus: Central Bus Stand (6 km) - Auto-rickshaw or college bus\n"
    comprehensive += "• By Road: Well-connected by NH48 and state highways\n\n"
    
    comprehensive += "🚌 **College Bus Routes**\n"
    comprehensive += "• Route 1: Hubballi City → College (7AM, 1PM pickup; 5PM, 8PM return)\n"
    comprehensive += "• Route 2: Dharwad → College (7:30AM, 1:30PM pickup; 5:30PM, 8:30PM return)\n"
    comprehensive += "• Route 3: Airport Road → College\n"
    comprehensive += "• Route 4: Railway Station → College\n"
    comprehensive += "• Route 5: Bus Stand → College\n"
    comprehensive += "• Route 6: Industrial Area → College\n\n"
    
    comprehensive += "📍 **Campus Landmarks**\n"
    comprehensive += "• Main Building: Administrative offices and classrooms\n"
    comprehensive += "• Library Building: Central library and reading halls\n"
    comprehensive += "• Laboratory Complex: Computer, electronics, mechanical labs\n"
    comprehensive += "• Hostel Complex: Separate hostels for boys and girls\n"
    comprehensive += "• Sports Ground: Cricket, football, basketball courts\n"
    comprehensive += "• Canteen Complex: Multiple food courts and coffee shops\n\n"
    
    comprehensive += "🗺️ **Nearby Facilities**\n"
    comprehensive += "• Shopping: Reliance Mall, Big Bazaar (2 km)\n"
    comprehensive += "• Hospitals: KLE Hospital, SDM Hospital (3 km)\n"
    comprehensive += "• Banks: SBI, HDFC, ICICI branches nearby\n"
    comprehensive += "• Restaurants: Multiple food options within 1 km\n"
    comprehensive += "• ATMs: Available at campus and nearby areas\n\n"
    
    comprehensive += "📱 **Mobile Apps**\n"
    comprehensive += "• Google Maps: For navigation and real-time traffic\n"
    comprehensive += "• Ola/Uber: For taxi services\n"
    comprehensive += "• RedBus: For bus bookings\n"
    comprehensive += "• IRCTC: For train bookings\n\n"
    
    comprehensive += "💡 **Pro Tips**\n"
    comprehensive += "• Save the college location in your Google Maps\n"
    comprehensive += "• College buses are the most economical option\n"
    comprehensive += "• Auto-rickshaws are readily available at the gate\n"
    comprehensive += "• Parking is available for private vehicles\n"
    comprehensive += "• Campus is well-lit and secure 24/7"
    
    return comprehensive

def get_basic_topic_info(response: str, topic: str, entities: list, context: dict) -> str:
    """Provide basic information for less common topics"""
    enhanced = response + "\n\n"
    
    topic_info = {
        'library': "📚 Our library has 50,000+ books, digital resources, and 24/7 reading halls. Students can borrow up to 3 books for 15 days.",
        'events': "🎪 We host technical symposiums, cultural fests, workshops, and career fairs throughout the year. Check notice boards for updates.",
        'hostel': "🏠 Separate hostels for boys and girls with modern amenities, 3 meals daily, and 24/7 security. Fees range from ₹1,00,000-1,33,000/year.",
        'canteen': "🍽️ Multiple food courts serving South Indian, North Indian, Chinese, and fast food. Prices range from ₹20-80 per meal.",
        'transport': "🚌 College buses cover major routes in Hubballi and Dharwad. Monthly passes cost ₹1,500-2,500. Auto-rickshaws and taxis also available.",
        'sports': "⚽ Indoor and outdoor sports facilities including cricket, football, basketball, table tennis, and gymnasium.",
        'medical': "🏥 Medical center provides first-aid and basic healthcare. 24/7 emergency services available.",
        'security': "🔒 24/7 security with CCTV surveillance, security personnel, and controlled access to campus.",
        'wifi': "📶 High-speed Wi-Fi available throughout campus. Students get individual login credentials.",
        'lab': "🔬 Modern computer labs, electronics labs, mechanical labs, and research facilities with latest equipment.",
        'map': "🗺️ Click on the KLE IT logo in the header to view campus photos and interactive map. Campus is located in Hubballi, Karnataka with easy access by air, train, and road."
    }
    
    if topic in topic_info:
        enhanced += topic_info[topic]
    else:
        enhanced += "💡 I can help you with information about academics, admissions, fees, placements, facilities, and more. What specific topic would you like to know about?"
    
    return enhanced

def add_website_suggestion(response: str, topic: str) -> str:
    """Add website suggestion for less common topics"""
    enhanced = response + "\n\n"
    
    website_map = {
        'admissions': 'https://kleit.ac.in/admissions/',
        'placements': 'https://kleit.ac.in/placements/',
        'facilities': 'https://kleit.ac.in/facilities/',
        'contact': 'https://kleit.ac.in/contact/',
        'about': 'https://kleit.ac.in/about/',
        'research': 'https://kleit.ac.in/research/',
        'events': 'https://kleit.ac.in/events/',
        'student_life': 'https://kleit.ac.in/student-life/'
    }
    
    if topic in website_map:
        enhanced += f"**🔗 For more detailed information, visit our website:**\n"
        enhanced += f"{website_map[topic]}"
    else:
        enhanced += "**🔗 For more information, visit our main website:**\n"
        enhanced += "https://kleit.ac.in"
    
    return enhanced

def get_context_suggestions(topic: str) -> str:
    """Get relevant suggestions based on current topic"""
    suggestions_map = {
        'admissions': 'course requirements, application deadlines, or scholarship opportunities',
        'courses': 'course registration, prerequisites, or faculty information',
        'fees': 'payment plans, scholarship applications, or financial aid',
        'library': 'digital resources, study spaces, or research assistance',
        'events': 'academic seminars, cultural events, or career workshops',
        'placements': 'resume building, interview preparation, or company information',
        'academics': 'grade tracking, academic counseling, or study resources',
        'facilities': 'lab timings, booking procedures, or access requirements'
    }
    return suggestions_map.get(topic, 'other college services')

def generate_llm_response(prompt_text: str, conn) -> str:
    if not openai_client:
        return None
    # Pull top FAQs as context
    with conn.cursor() as cursor:
        cursor.execute('SELECT question, answer FROM faqs WHERE is_active = TRUE ORDER BY id DESC LIMIT 20')
        faqs = cursor.fetchall()
    context = "\n".join([f"Q: {f['question']}\nA: {f['answer']}" for f in faqs])
    system_prompt = (
        "You are a helpful college assistant for KLEIT. Answer accurately using the FAQ context when relevant. "
        "If the user's query is unrelated, answer politely using general institutional knowledge and ask clarifying questions when needed."
    )
    try:
        resp = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role":"system", "content": system_prompt},
                {"role":"user", "content": f"Context:\n{context}\n\nUser: {prompt_text}"}
            ],
            temperature=0.4,
            max_tokens=300
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        print(f"LLM error: {e}")
        return None

# --- Notifications API ---
@app.route('/api/notifications')
@login_required
def list_notifications():
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT id, title, message, type, is_read, created_at FROM notifications WHERE user_id = %s ORDER BY created_at DESC', (current_user.id,))
        notes = cursor.fetchall()
    conn.close()
    return jsonify(notes)

@app.route('/api/notifications', methods=['POST'])
@login_required
def create_notification():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    data = request.get_json()
    user_id = data.get('user_id')
    username = data.get('username')
    title = data.get('title')
    message = data.get('message')
    ntype = data.get('type', 'info')
    
    print(f"DEBUG: Creating notification - username: {username}, title: {title}, message: {message}, type: {ntype}")
    
    # Resolve username if user_id not provided
    if not user_id and username:
        user = get_user_by_username(username)
        if user:
            user_id = user['id']
            print(f"DEBUG: Resolved username {username} to user_id {user_id}")
        else:
            print(f"DEBUG: Could not find user with username {username}")
            return jsonify({'success': False, 'message': f'User not found: {username}'}), 400
    
    if not (user_id and title and message):
        print(f"DEBUG: Missing fields - user_id: {user_id}, title: {title}, message: {message}")
        return jsonify({'success': False, 'message': 'Missing fields'}), 400
    
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            print(f"DEBUG: Inserting notification into database for user_id: {user_id}")
            cursor.execute('INSERT INTO notifications (user_id, title, message, type) VALUES (%s, %s, %s, %s)', (user_id, title, message, ntype))
            conn.commit()
            print(f"DEBUG: Notification inserted successfully")
        conn.close()
        # Emit via socket to user room if connected
        socketio.emit('notification', {'title': title, 'message': message, 'type': ntype}, to=f'user_{user_id}')
        return jsonify({'success': True, 'message': 'Notification sent successfully'})
    except Exception as e:
        print(f"DEBUG: Error creating notification: {str(e)}")
        conn.close()
        return jsonify({'success': False, 'message': f'Database error: {str(e)}'}), 400

# Mark notifications as read (all or by id)
@app.route('/api/notifications/read', methods=['POST'])
@login_required
def mark_notifications_read():
    data = request.get_json(silent=True) or {}
    note_id = data.get('id')
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            if note_id:
                cursor.execute('UPDATE notifications SET is_read = TRUE WHERE id = %s AND user_id = %s', (note_id, current_user.id))
            else:
                cursor.execute('UPDATE notifications SET is_read = TRUE WHERE user_id = %s', (current_user.id,))
            conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': str(e)}), 400

# Diagnostics: list routes
@app.route('/api/_routes')
def list_routes():
    try:
        routes = sorted([{
            'rule': str(rule),
            'methods': sorted(list(rule.methods - set(['HEAD', 'OPTIONS'])))
        } for rule in app.url_map.iter_rules()], key=lambda x: x['rule'])
        return jsonify(routes)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/_debug/notifications-table')
def debug_notifications_table():
    """Debug endpoint to check notifications table structure"""
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            # Check if table exists
            cursor.execute("SHOW TABLES LIKE 'notifications'")
            table_exists = cursor.fetchone()
            
            if not table_exists:
                return jsonify({'error': 'Notifications table does not exist'}), 404
            
            # Get table structure
            cursor.execute("DESCRIBE notifications")
            structure = cursor.fetchall()
            
            # Get table count
            cursor.execute("SELECT COUNT(*) as count FROM notifications")
            count = cursor.fetchone()
            
        conn.close()
        return jsonify({
            'table_exists': True,
            'structure': structure,
            'count': count['count'] if count else 0
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/notifications/test')
@login_required
def notify_test():
    # Create a notification for current user and emit via socket
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute('INSERT INTO notifications (user_id, title, message, type) VALUES (%s, %s, %s, %s)',
                           (current_user.id, 'Test Notification', 'This is a realtime test notification.', 'info'))
            conn.commit()
        conn.close()
        socketio.emit('notification', {'title': 'Test Notification', 'message': 'This is a realtime test notification.', 'type': 'info'}, to=f'user_{current_user.id}')
        return jsonify({'success': True})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Failed to create notification'}), 400

# --- Events API (ensure table exists) ---
EVENTS_DDL = (
    """
    CREATE TABLE IF NOT EXISTS events (
        id INT AUTO_INCREMENT PRIMARY KEY,
        title VARCHAR(255) NOT NULL,
        description TEXT,
        start_time DATETIME NOT NULL,
        end_time DATETIME NULL,
        location VARCHAR(255),
        created_by INT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (created_by) REFERENCES users(id)
    );
    """
)

def ensure_events_table():
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute(EVENTS_DDL)
        conn.commit()
    conn.close()

@app.route('/api/events')
def list_events():
    ensure_events_table()
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT id, title, description, start_time, end_time, location FROM events ORDER BY start_time ASC')
        events = cursor.fetchall()
    conn.close()
    return jsonify(events)

@app.route('/api/events', methods=['POST'])
@login_required
def create_event():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    ensure_events_table()
    data = request.get_json()
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                'INSERT INTO events (title, description, start_time, end_time, location, created_by) VALUES (%s, %s, %s, %s, %s, %s)',
                (data.get('title'), data.get('description'), data.get('start_time'), data.get('end_time'), data.get('location'), current_user.id)
            )
            conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception:
        conn.close()
        return jsonify({'success': False}), 400

# Admin-specific event endpoints
@app.route('/api/admin/events', methods=['GET'])
@login_required
def admin_list_events():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    ensure_events_table()
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT id, title, description, start_time, end_time, location FROM events ORDER BY start_time ASC')
        events = cursor.fetchall()
    conn.close()
    return jsonify(events)

@app.route('/api/admin/events', methods=['POST'])
@login_required
def admin_create_event():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    ensure_events_table()
    data = request.get_json()
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                'INSERT INTO events (title, description, start_time, end_time, location, created_by) VALUES (%s, %s, %s, %s, %s, %s)',
                (data.get('title'), data.get('description'), data.get('start_time'), data.get('end_time'), data.get('location'), current_user.id)
            )
            conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Event created successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': f'Failed to create event: {str(e)}'}), 400

@app.route('/api/admin/events/<int:event_id>', methods=['DELETE'])
@login_required
def admin_delete_event(event_id):
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    ensure_events_table()
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute('DELETE FROM events WHERE id = %s', (event_id,))
            conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Event deleted successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': f'Failed to delete event: {str(e)}'}), 400

# --- Profile API ---
@app.route('/api/profile')
@login_required
def get_profile():
    return jsonify({
        'id': current_user.id,
        'username': current_user.username,
        'email': current_user.email,
        'role': current_user.role
    })

@app.route('/api/profile', methods=['PUT'])
@login_required
def update_profile():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute('UPDATE users SET username=%s, email=%s WHERE id=%s', (username, email, current_user.id))
            conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception:
        conn.close()
        return jsonify({'success': False}), 400

@app.route('/api/profile/password', methods=['PUT'])
@login_required
def change_password():
    data = request.get_json()
    new_password = data.get('password')
    if not new_password:
        return jsonify({'success': False, 'message': 'Missing password'}), 400
    password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute('UPDATE users SET password_hash=%s WHERE id=%s', (password_hash, current_user.id))
            conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception:
        conn.close()
        return jsonify({'success': False}), 400

## duplicate initialization removed (app is initialized at the top)

# Database connection
def get_db_connection():
    return pymysql.connect(
        host='127.0.0.1', 
        user='root', 
        password='', 
        db='college_chatbot', 
        cursorclass=DictCursor, 
        charset='utf8mb4',
        autocommit=True,
        connect_timeout=10,
        read_timeout=30,
        write_timeout=30
    )

# Build FAQ index after DB function exists
rebuild_faq_index()

# --- Health Check ---
@app.route('/api/healthz')
def healthz():
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute('SELECT 1 AS ok')
            row = cursor.fetchone()
        conn.close()
        return jsonify({'status': 'ok', 'db': 'ok', 'result': row['ok']}), 200
    except Exception as e:
        return jsonify({'status': 'error', 'db': 'error', 'error': str(e)}), 500

# User model
class User(UserMixin):
    def __init__(self, user_data):
        self.id = user_data['id']
        self.username = user_data['username']
        self.email = user_data['email']
        self.role = user_data['role']

@login_manager.user_loader
def load_user(user_id):
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))
        user_data = cursor.fetchone()
    conn.close()
    return User(user_data) if user_data else None

# Forms
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    role = SelectField('Role', choices=[('student', 'Student'), ('faculty', 'Faculty')])

class FAQForm(FlaskForm):
    question = StringField('Question', validators=[DataRequired()])
    answer = TextAreaField('Answer', validators=[DataRequired()])
    category = SelectField('Category', choices=[
        ('general', 'General'),
        ('admissions', 'Admissions'),
        ('academics', 'Academics'),
        ('financial', 'Financial'),
        ('facilities', 'Facilities'),
        ('policies', 'Policies')
    ])

# Routes
@app.route('/')
def home():
    return "College Chatbot Backend Running!"

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
        user_data = cursor.fetchone()
        
        if user_data and bcrypt.checkpw(password.encode('utf-8'), user_data['password_hash'].encode('utf-8')):
            user = User(user_data)
            login_user(user)
            
            # Update last login
            cursor.execute('UPDATE users SET last_login = NOW() WHERE id = %s', (user_data['id'],))
            conn.commit()
            
            conn.close()
            return jsonify({
                'success': True,
                'user': {
                    'id': user_data['id'],
                    'username': user_data['username'],
                    'email': user_data['email'],
                    'role': user_data['role']
                }
            })
    
    conn.close()
    return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    # Force role to student for all self-registrations
    role = 'student'
    
    # Hash password
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                'INSERT INTO users (username, email, password_hash, role) VALUES (%s, %s, %s, %s)',
                (username, email, password_hash.decode('utf-8'), role)
            )
            conn.commit()
            conn.close()
            return jsonify({'success': True, 'message': 'Registration successful'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Registration failed'}), 400

@app.route('/api/logout')
@login_required
def logout():
    logout_user()
    return jsonify({'success': True})

@app.route('/api/faqs')
def get_faqs():
    category = request.args.get('category', 'all')
    conn = get_db_connection()
    with conn.cursor() as cursor:
        if category == 'all':
            cursor.execute('SELECT * FROM faqs WHERE is_active = TRUE ORDER BY category, question')
        else:
            cursor.execute('SELECT * FROM faqs WHERE category = %s AND is_active = TRUE ORDER BY question', (category,))
        faqs = cursor.fetchall()
    conn.close()
    return jsonify(faqs)

@app.route('/api/faqs', methods=['POST'])
@login_required
def add_faq():
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                'INSERT INTO faqs (question, answer, category, created_by) VALUES (%s, %s, %s, %s)',
                (data['question'], data['answer'], data['category'], current_user.id)
            )
            conn.commit()
        conn.close()
        rebuild_faq_index()
        return jsonify({'success': True, 'message': 'FAQ added successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Failed to add FAQ'}), 400

@app.route('/api/analytics')
@login_required
def get_analytics():
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    conn = get_db_connection()
    with conn.cursor() as cursor:
        # Total users
        cursor.execute('SELECT COUNT(*) as total_users FROM users WHERE role = "student"')
        total_users = cursor.fetchone()['total_users']
        
        # Total enquiries
        cursor.execute('SELECT COUNT(*) as total_enquiries FROM enquiries')
        total_enquiries = cursor.fetchone()['total_enquiries']
        
        # Enquiries by status
        cursor.execute('SELECT status, COUNT(*) as count FROM enquiries GROUP BY status')
        enquiries_by_status = cursor.fetchall()
        
        # Enquiries by day (last 7 days)
        cursor.execute('''
            SELECT DATE(timestamp) as date, COUNT(*) as count 
            FROM enquiries 
            WHERE timestamp >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            GROUP BY DATE(timestamp)
            ORDER BY date
        ''')
        enquiries_by_day = cursor.fetchall()
        
        # FAQ categories
        cursor.execute('SELECT category, COUNT(*) as count FROM faqs WHERE is_active = TRUE GROUP BY category')
        faq_categories = cursor.fetchall()
    
    conn.close()
    
    return jsonify({
        'total_users': total_users,
        'total_enquiries': total_enquiries,
        'enquiries_by_status': enquiries_by_status,
        'enquiries_by_day': enquiries_by_day,
        'faq_categories': faq_categories
    })

# Advanced analytics: unanswered topics and traffic by hour
@app.route('/api/analytics/qa-insights')
@login_required
def analytics_qa_insights():
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    conn = get_db_connection()
    with conn.cursor() as cursor:
        # Top unanswered (pending) queries in last 30 days
        cursor.execute('''
            SELECT question, COUNT(*) as count
            FROM enquiries
            WHERE status = 'pending' AND timestamp >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            GROUP BY question
            ORDER BY count DESC
            LIMIT 20
        ''')
        top_unanswered = cursor.fetchall()

        # Avg response length when answered
        cursor.execute('''
            SELECT AVG(CHAR_LENGTH(answer)) AS avg_len
            FROM enquiries
            WHERE status = 'answered' AND answer IS NOT NULL AND answer <> ''
        ''')
        avg_len_row = cursor.fetchone() or {'avg_len': 0}

    conn.close()
    return jsonify({
        'top_unanswered': top_unanswered,
        'avg_answer_length': float(avg_len_row.get('avg_len') or 0)
    })

@app.route('/api/analytics/traffic24h')
@login_required
def analytics_traffic_24h():
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT DATE_FORMAT(timestamp, '%Y-%m-%d %H:00:00') AS hour,
                   COUNT(*) AS count
            FROM enquiries
            WHERE timestamp >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
            GROUP BY DATE_FORMAT(timestamp, '%Y-%m-%d %H:00:00')
            ORDER BY hour
        ''')
        by_hour = cursor.fetchall()
    conn.close()
    return jsonify(by_hour)

@app.route('/api/enquiries')
@login_required
def get_enquiries():
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT e.*, u.username 
            FROM enquiries e 
            LEFT JOIN users u ON e.user_id = u.id 
            ORDER BY e.timestamp DESC
        ''')
        enquiries = cursor.fetchall()
    conn.close()
    return jsonify(enquiries)

@app.route('/api/enquiries/<int:enquiry_id>', methods=['PUT'])
@login_required
def update_enquiry(enquiry_id):
    if current_user.role != 'admin':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    data = request.get_json()
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                'UPDATE enquiries SET status = %s, answer = %s, resolved_at = NOW() WHERE id = %s',
                (data['status'], data['answer'], enquiry_id)
            )
            conn.commit()
            conn.close()
            return jsonify({'success': True, 'message': 'Enquiry updated successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Failed to update enquiry'}), 400

# --- Student Features API ---

@app.route('/api/courses')
def get_courses():
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT * FROM courses')
        courses = cursor.fetchall()
    conn.close()
    return jsonify(courses)

# CSV export endpoints (admin)
@app.route('/api/export/courses.csv')
@login_required
def export_courses_csv():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT id, code, name, credits, description FROM courses ORDER BY id DESC')
        rows = cursor.fetchall()
    conn.close()
    import csv, io
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=['id','code','name','credits','description'])
    w.writeheader()
    for r in rows:
        w.writerow(r)
    buf.seek(0)
    from flask import Response
    return Response(buf.getvalue(), mimetype='text/csv', headers={'Content-Disposition': 'attachment; filename=courses.csv'})

@app.route('/api/export/grades.csv')
@login_required
def export_grades_csv():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT g.id, u.username as student, c.code as course, g.grade FROM grades g JOIN users u ON g.user_id=u.id JOIN courses c ON g.course_id=c.id ORDER BY g.id DESC')
        rows = cursor.fetchall()
    conn.close()
    import csv, io
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=['id','student','course','grade'])
    w.writeheader()
    for r in rows:
        w.writerow(r)
    buf.seek(0)
    from flask import Response
    return Response(buf.getvalue(), mimetype='text/csv', headers={'Content-Disposition': 'attachment; filename=grades.csv'})

@app.route('/api/courses', methods=['POST'])
@login_required
def add_course():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    data = request.get_json()
    code = data.get('code')
    name = data.get('name')
    description = data.get('description')
    credits = data.get('credits', 3)
    faculty_id = data.get('faculty_id', current_user.id)
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute('INSERT INTO courses (code, name, description, credits, faculty_id) VALUES (%s, %s, %s, %s, %s)',
                (code, name, description, credits, faculty_id))
            conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Course added successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Failed to add course'}), 400

@app.route('/api/courses/<int:course_id>', methods=['PUT'])
@login_required
def edit_course(course_id):
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    data = request.get_json()
    code = data.get('code')
    name = data.get('name')
    description = data.get('description')
    credits = data.get('credits', 3)
    faculty_id = data.get('faculty_id', current_user.id)
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute('UPDATE courses SET code=%s, name=%s, description=%s, credits=%s, faculty_id=%s WHERE id=%s',
                (code, name, description, credits, faculty_id, course_id))
            conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Course updated successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Failed to update course'}), 400

@app.route('/api/courses/<int:course_id>', methods=['DELETE'])
@login_required
def delete_course(course_id):
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute('DELETE FROM courses WHERE id = %s', (course_id,))
            conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Course deleted successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Failed to delete course'}), 400

@app.route('/api/courses/register', methods=['POST'])
@login_required
def register_course():
    data = request.get_json()
    course_id = data.get('course_id')
    user_id = current_user.id
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            # Prevent duplicate registration
            cursor.execute('SELECT * FROM registrations WHERE user_id = %s AND course_id = %s', (user_id, course_id))
            if cursor.fetchone():
                conn.close()
                return jsonify({'success': False, 'message': 'Already registered for this course'}), 400
            cursor.execute('INSERT INTO registrations (user_id, course_id) VALUES (%s, %s)', (user_id, course_id))
            conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Course registered successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Registration failed'}), 400

@app.route('/api/courses/registered')
@login_required
def get_registered_courses():
    user_id = current_user.id
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT c.* FROM courses c
            JOIN registrations r ON c.id = r.course_id
            WHERE r.user_id = %s
        ''', (user_id,))
        courses = cursor.fetchall()
    conn.close()
    return jsonify(courses)

@app.route('/api/grades')
@login_required
def get_grades():
    user_id = current_user.id
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT g.*, c.name as course_name, c.code as course_code FROM grades g
            JOIN courses c ON g.course_id = c.id
            WHERE g.user_id = %s
        ''', (user_id,))
        grades = cursor.fetchall()
    conn.close()
    return jsonify(grades)

@app.route('/api/attendance')
@login_required
def get_attendance():
    user_id = current_user.id
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT a.*, c.name as course_name, c.code as course_code FROM attendance a
            JOIN courses c ON a.course_id = c.id
            WHERE a.user_id = %s
        ''', (user_id,))
        attendance = cursor.fetchall()
    conn.close()
    return jsonify(attendance)

@app.route('/api/documents')
@login_required
def get_documents():
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT id, title, description, file_path, file_type, file_size, uploaded_at FROM documents WHERE is_public = TRUE OR uploaded_by = %s', (current_user.id,))
        docs = cursor.fetchall()
    conn.close()
    return jsonify(docs)

@app.route('/api/documents/<int:doc_id>/download')
@login_required
def download_document(doc_id):
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT file_path, file_type, title FROM documents WHERE id = %s AND (is_public = TRUE OR uploaded_by = %s)', (doc_id, current_user.id))
        doc = cursor.fetchone()
    conn.close()
    if not doc:
        return jsonify({'success': False, 'message': 'Document not found or access denied'}), 404
    try:
        # Resolve file path robustly to handle legacy/relative paths
        stored_path = doc.get('file_path') if isinstance(doc, dict) else doc['file_path']
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = []
        if stored_path:
            candidates.append(stored_path)
            # If stored path is relative, resolve against backend directory
            if not os.path.isabs(stored_path):
                candidates.append(os.path.join(base_dir, stored_path))
            # Common upload directory fallback
            uploads_dir = os.path.join(base_dir, 'uploads')
            candidates.append(os.path.join(uploads_dir, os.path.basename(stored_path)))
        # Pick the first existing path
        real_path = next((p for p in candidates if p and os.path.exists(p)), None)
        if not real_path:
            return jsonify({'success': False, 'message': 'File not found on server', 'stored_path': stored_path}), 404

        download_name = (doc.get('title') if isinstance(doc, dict) else doc['title']) or os.path.basename(real_path)
        file_type_val = (doc.get('file_type') if isinstance(doc, dict) else doc['file_type']) or ''
        mimetype = file_type_val or None

        # Robust PDF detection: via path, stored file_type, header sniff, or query param
        want_pdf = False
        ft_lower = str(file_type_val).lower()
        if 'pdf' in ft_lower:
            want_pdf = True
        if real_path.lower().endswith('.pdf'):
            want_pdf = True
        # Sniff first bytes for PDF signature
        if not want_pdf:
            try:
                with open(real_path, 'rb') as fh:
                    sig = fh.read(4)
                    if sig == b'%PDF':
                        want_pdf = True
            except Exception:
                pass
        try:
            if (request.args.get('as') or '').lower() == 'pdf':
                want_pdf = True
        except Exception:
            pass

        if want_pdf:
            mimetype = 'application/pdf'
            # Ensure a .pdf suffix and sanitize filename
            safe_name = (download_name or 'document').strip().replace('\r','').replace('\n','')
            if not safe_name.lower().endswith('.pdf'):
                safe_name = f"{safe_name}.pdf"
            download_name = safe_name
        else:
            # If server didn't store a type and name has no extension, infer from path
            if not ('.' in str(download_name)) and real_path:
                ext = os.path.splitext(real_path)[1]
                if ext:
                    download_name = f"{download_name}{ext}"

        # Support older Flask versions: use attachment_filename instead of download_name
        resp = send_file(real_path, as_attachment=True, attachment_filename=download_name, mimetype=mimetype)
        # Strongly hint content type for some browsers
        if want_pdf:
            resp.headers['Content-Type'] = 'application/pdf'
        # Always set Content-Disposition with filename
        resp.headers['Content-Disposition'] = f"attachment; filename=\"{download_name}\"; filename*=UTF-8''{download_name.encode('utf-8').decode('latin-1', 'ignore')}"
        # Prevent MIME sniffing overrides
        resp.headers['X-Content-Type-Options'] = 'nosniff'
        return resp
    except Exception as e:
        return jsonify({'success': False, 'message': 'Failed to download document', 'error': str(e)}), 500

# Socket.IO events

@socketio.on('ping')
def handle_ping():
    emit('pong')

@socketio.on('pong') 
def handle_pong():
    pass

@socketio.on('connect')
def handle_connect():
    session_id = request.sid
    session['session_id'] = session_id
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute(
            'INSERT INTO chat_sessions (session_id, user_id) VALUES (%s, %s)',
            (session_id, current_user.id if current_user.is_authenticated else None)
        )
        conn.commit()
    conn.close()
    join_room(session_id)
    if current_user.is_authenticated:
        join_room(f'user_{current_user.id}')
    emit('session_created', {'session_id': session_id})

@socketio.on('identify')
def handle_identify(data):
    try:
        user_id = data.get('user_id')
        if user_id:
            join_room(f'user_{user_id}')
    except Exception as e:
        print(f'identify error: {e}')

# Enhanced chat with Gemini AI and separate contexts for students/admins
@socketio.on('user_message')
def handle_user_message(data):
    user_msg = data.get('message', '').strip()
    session_id = request.sid
    user_type = data.get('user_type', 'student')  # Get user type from frontend
    
    if not user_msg or not session_id:
        emit('bot_reply', {'reply': 'Please enter a question.'})
        return
    
    # Quick path: If the user explicitly asks for shared documents/events, return them directly
    try:
        lm = user_msg.lower()
        wants_documents = any(k in lm for k in [
            'document', 'documents', 'file', 'files', 'pdf', 'ppt', 'notes', 'material', 'materials', 'handout', 'syllabus', 'assignment'
        ])
        wants_events = any(k in lm for k in [
            'event', 'events', 'seminar', 'workshop', 'calendar', 'schedule', 'upcoming'
        ])

        if wants_documents or wants_events:
            conn_quick = get_db_connection()
            quick_lines = []

            if wants_documents:
                # Fetch documents visible to the user (public or uploaded by user)
                # Try to filter by query keywords in title/description first
                with conn_quick.cursor() as c:
                    import re
                    words = [w for w in re.findall(r"[a-zA-Z0-9_]+", lm) if len(w) >= 3]
                    stop = set(['the','and','for','you','your','about','please','show','give','need','with','from','this','that','what','which','where','when','how','are','any','all'])
                    keywords = [w for w in words if w not in stop]
                    docs = []
                    if keywords:
                        # DB-agnostic case-insensitive LIKE using LOWER and COALESCE
                        like_clauses = ' OR '.join([
                            "LOWER(title) LIKE %s OR LOWER(COALESCE(description, '')) LIKE %s" for _ in keywords
                        ])
                        params = []
                        for w in keywords:
                            pat = f"%{w.lower()}%"
                            params.extend([pat, pat])
                        params.append(current_user.id if current_user.is_authenticated else None)
                        query = f"""
                            SELECT id, title, description, file_type
                            FROM documents
                            WHERE ({like_clauses}) AND (is_public = TRUE OR uploaded_by = %s)
                            ORDER BY uploaded_at DESC
                            LIMIT 10
                        """
                        try:
                            c.execute(query, params)
                            docs = c.fetchall()
                        except Exception as e:
                            print(f"Keyword document query failed: {e}")
                            docs = []
                    if not docs:
                        c.execute(
                            'SELECT id, title, description, file_type FROM documents WHERE is_public = TRUE OR uploaded_by = %s ORDER BY uploaded_at DESC LIMIT 5',
                            (current_user.id if current_user.is_authenticated else None,)
                        )
                        docs = c.fetchall()
                if docs:
                    quick_lines.append('📄 Documents shared on the portal:')
                    base = request.host_url.rstrip('/') + '/api/documents'
                    for d in docs:
                        url = f"{base}/{d['id']}/download"
                        label = d['title'] or 'Document'
                        ftype = d.get('file_type') or 'file'
                        quick_lines.append(f"- {label} ({ftype}) – {url}")
                else:
                    quick_lines.append('No documents available right now.')

            if wants_events:
                # Fetch upcoming events (limit 10)
                with conn_quick.cursor() as c:
                    try:
                        c.execute(
                            """
                            SELECT id, title, description, start_time, end_time, location
                            FROM events
                            WHERE (start_time IS NULL OR start_time >= NOW())
                            ORDER BY COALESCE(start_time, NOW()) ASC
                            LIMIT 10
                            """
                        )
                    except Exception:
                        # Fallback: if events table missing columns, fetch whatever exists
                        c.execute('SELECT id, title, description FROM events ORDER BY id DESC LIMIT 10')
                    evs = c.fetchall()
                if evs:
                    quick_lines.append('📅 Upcoming/Recent events:')
                    for e in evs:
                        title = e.get('title') or 'Event'
                        when = ''
                        if e.get('start_time'):
                            when = f" on {e['start_time']}"
                        loc = f" @ {e['location']}" if e.get('location') else ''
                        desc = f" – {e['description']}" if e.get('description') else ''
                        quick_lines.append(f"- {title}{when}{loc}{desc}")
                else:
                    quick_lines.append('No events found right now.')

            conn_quick.close()
            if quick_lines:
                emit('bot_reply', {'reply': '\n'.join(quick_lines)})
                return
    except Exception as _e:
        # Continue to normal pipeline on any error
        pass
    
    # Check instant cache first for ChatGPT-like speed
    instant_response = get_instant_response(user_msg)
    if instant_response:
        print(f"Instant response for: {user_msg}")
        emit('bot_reply', {'reply': instant_response})
        return
    
    # Check cache for faster responses
    import time
    cache_key = f"{hash(user_msg.lower())}_{user_type}"
    current_time = time.time()
    
    if cache_key in response_cache:
        cached_response, timestamp = response_cache[cache_key]
        if current_time - timestamp < cache_duration:
            print(f"Cache hit for: {user_msg}")
            emit('bot_reply', {'reply': cached_response})
            return
    
    # Initialize session context if not exists
    if session_id not in session_context:
        session_context[session_id] = {
            'last_intent': None,
            'last_entities': [],
            'conversation_history': [],
            'user_preferences': {},
            'current_topic': None,
            'question_count': 0,
            'user_type': user_type
        }
    else:
        # Update user type if changed
        session_context[session_id]['user_type'] = user_type
    
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            # Log user message
            cursor.execute('INSERT INTO chat_messages (session_id, user_id, message, is_bot) VALUES (%s, %s, %s, %s)',
                           (session_id, current_user.id if current_user.is_authenticated else None, user_msg, False))
            
            # Enhanced response generation pipeline
            answer = None
            status = 'answered'
            faq_confidence = 0
            
            # 1. Try semantic FAQ search with improved confidence threshold
            try:
                faq_result = semantic_faq_answer_with_confidence(user_msg)
                if faq_result and faq_result['confidence'] >= 0.65:  # High confidence FAQ match
                    answer = faq_result['answer']
                    faq_confidence = faq_result['confidence']
                    print(f"High-quality FAQ match found (confidence: {faq_confidence:.2f}) for: {user_msg}")
                elif faq_result and faq_result['confidence'] >= 0.45:  # Medium confidence - enhance with AI
                    base_answer = faq_result['answer']
                    faq_confidence = faq_result['confidence']
                    print(f"Medium FAQ match found (confidence: {faq_confidence:.2f}), enhancing with AI for: {user_msg}")
                    
                    # Use Gemini to enhance FAQ response
                    if GEMINI_AVAILABLE:
                        context = {
                            'user_info': {
                                'name': current_user.username if current_user.is_authenticated else 'Guest',
                                'role': user_type
                            },
                            'current_tab': 'chat',
                            'faq_context': base_answer
                        }
                        gemini_response = get_gemini_response(f"Based on this FAQ: {base_answer}\n\nUser question: {user_msg}", user_type, context)
                        if gemini_response.get('success') and not gemini_response['response'].startswith("Sorry,"):
                            answer = f"{base_answer}\n\n{gemini_response['response']}"
                        else:
                            answer = base_answer
                    else:
                        answer = base_answer
                else:
                    print(f"FAQ confidence too low ({faq_result['confidence']:.2f if faq_result else 0:.2f}), using AI model")
            except Exception as e:
                print(f"FAQ search error: {e}")
            
            # 2. Use Gemini AI response (primary AI)
            if not answer and GEMINI_AVAILABLE:
                try:
                    # Build context for Gemini
                    context = {
                        'user_info': {
                            'name': current_user.username if current_user.is_authenticated else 'Guest',
                            'role': user_type
                        },
                        'current_tab': 'chat',
                        'session_context': session_context.get(session_id, {})
                    }
                    
                    # Get response from Gemini
                    gemini_response = get_gemini_response(user_msg, user_type, context)
                    
                    if gemini_response.get('success'):
                        answer = gemini_response['response']
                        print(f"Gemini AI response generated for: {user_msg}")
                        status = 'answered'
                    else:
                        print(f"Gemini error: {gemini_response.get('error', 'Unknown error')}")
                        
                except Exception as e:
                    print(f"Gemini error: {e}")
            
            # 3. Fallback to Ollama AI response (if Gemini fails)
            if not answer and OLLAMA_AVAILABLE:
                try:
                    # Get context from session
                    context = ""
                    if session_id in session_context:
                        context = f"Previous topics: {', '.join(session_context[session_id].get('conversation_history', [])[-3:])}"
                    
                    # Check if web search is enabled (default: True)
                    use_web_search = session.get('web_search_enabled', True)
                    
                    # Check if streaming is enabled (default: True for ChatGPT-like experience)
                    use_streaming = session.get('streaming_enabled', True)
                    
                    if use_streaming:
                        # Use streaming for real-time typing effect
                        def stream_callback(chunk):
                            emit('bot_streaming', {'chunk': chunk})
                        
                        answer = get_ai_response(user_msg, use_web_search, stream_callback)
                        emit('bot_streaming_complete', {'complete': True})
                    else:
                        answer = get_ai_response(user_msg, use_web_search)
                    
                    if answer and not answer.startswith("Sorry,"):
                        print(f"Ollama AI response generated for: {user_msg}")
                        status = 'answered'
                except Exception as e:
                    print(f"Ollama error: {e}")
            
            # 4. Use enhanced NLP response generation
            if not answer:
                answer = generate_response(user_msg, session_id)
                status = 'pending'
                print(f"Generated NLP response for: {user_msg}")
            
            # 5. Fallback to basic response if still no answer
            if not answer:
                answer = "I'm sorry, I couldn't find specific information about that. Could you please rephrase your question or ask about admissions, courses, fees, library, events, or placements?"
                status = 'pending'
                print(f"Fallback response for: {user_msg}")
            
            # Log bot response with source information
            source_info = ""
            if faq_confidence >= 0.55:
                source_info = f" (FAQ - Confidence: {faq_confidence:.2f})"
            elif GEMINI_AVAILABLE and answer and not answer.startswith("Sorry,"):
                source_info = " (Gemini AI)"
            elif OLLAMA_AVAILABLE and answer and not answer.startswith("Sorry,"):
                source_info = " (Ollama AI)"
            else:
                source_info = " (NLP Fallback)"
            
            cursor.execute('INSERT INTO chat_messages (session_id, user_id, message, is_bot) VALUES (%s, %s, %s, %s)',
                           (session_id, current_user.id if current_user.is_authenticated else None, answer, True))
            
            # Log enquiry
            cursor.execute('INSERT INTO enquiries (user_id, user_name, question, answer, status) VALUES (%s, %s, %s, %s, %s)',
                (current_user.id if current_user.is_authenticated else None, 
                 current_user.username if current_user.is_authenticated else 'Guest', 
                            user_msg, answer, status))
            
            # Update session
            cursor.execute('UPDATE chat_sessions SET total_messages = total_messages + 2 WHERE session_id = %s', (session_id,))
            conn.commit()
            
            # Cache the response for faster future queries
            response_cache[cache_key] = (answer, current_time)
            
            # Send notification for pending enquiries
            if status == 'pending':
                send_enquiry_notification(user_msg, current_user.username if current_user.is_authenticated else 'Guest')
                
    except Exception as e:
        print(f"Error handling user message: {e}")
        answer = "Sorry, there was an error processing your enquiry. Please try again."
    finally:
        conn.close()
    
    emit('bot_reply', {'reply': answer})

# --- Gemini AI Management API ---
@app.route('/api/gemini/clear', methods=['POST'])
def clear_gemini_conversation():
    """Clear Gemini conversation history."""
    try:
        if GEMINI_AVAILABLE:
            clear_gemini_conversation()
            return jsonify({'success': True, 'message': 'Gemini conversation cleared'})
        else:
            return jsonify({'success': False, 'message': 'Gemini not available'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/gemini/info')
def gemini_model_info():
    """Get Gemini model information."""
    try:
        if GEMINI_AVAILABLE:
            info = get_gemini_model_info()
            return jsonify({'success': True, 'info': info})
        else:
            return jsonify({'success': False, 'message': 'Gemini not available'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/ai/status')
def ai_status():
    """Get AI service status."""
    return jsonify({
        'gemini_available': GEMINI_AVAILABLE,
        'ollama_available': OLLAMA_AVAILABLE,
        'openai_available': openai_client is not None,
        'primary_ai': 'Gemini' if GEMINI_AVAILABLE else 'Ollama' if OLLAMA_AVAILABLE else 'OpenAI' if openai_client else 'None'
    })

# --- Chat History API ---
@app.route('/api/chat/history')
def chat_history():
    """Return recent chat messages for current session (and user if logged in)."""
    sid = session.get('session_id')
    if not sid:
        # Try to use Socket.IO request id fallback
        sid = request.args.get('session_id')
    limit = int(request.args.get('limit', 30))
    limit = max(1, min(limit, 200))
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                'SELECT message, is_bot, created_at FROM chat_messages WHERE session_id = %s ORDER BY id DESC LIMIT %s',
                (sid, limit)
            )
            rows = cursor.fetchall()
        conn.close()
        # Return in chronological order
        rows.reverse()
        return jsonify(rows)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@socketio.on('disconnect')
def handle_disconnect():
    session_id = request.sid
    if session_id:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                'UPDATE chat_sessions SET ended_at = NOW() WHERE session_id = %s',
                (session_id,)
            )
            conn.commit()
        conn.close()
        leave_room(session_id)

def send_enquiry_notification(question, username):
    try:
        msg = Message(
            'New Chatbot Enquiry',
            sender=app.config['MAIL_USERNAME'],
            recipients=[app.config['MAIL_USERNAME']]
        )
        msg.body = f'''
        New enquiry received from chatbot:
        
        User: {username}
        Question: {question}
        
        Please review and respond accordingly.
        '''
        mail.send(msg)
    except Exception as e:
        print(f"Failed to send email notification: {e}")

def is_admin_or_faculty():
    return current_user.is_authenticated and current_user.role in ['admin', 'faculty']

@app.route('/api/me')
@login_required
def get_me():
    return jsonify({
        'id': current_user.id,
        'username': current_user.username,
        'email': current_user.email,
        'role': current_user.role
    })

# User preferences API (persist simple settings like theme)
@app.route('/api/preferences', methods=['GET', 'PUT'])
@login_required
def preferences():
    conn = get_db_connection()
    try:
        if request.method == 'GET':
            with conn.cursor() as cursor:
                cursor.execute('SELECT preferences FROM users WHERE id = %s', (current_user.id,))
                row = cursor.fetchone()
            conn.close()
            import json
            prefs = {}
            if row and row.get('preferences'):
                try:
                    prefs = json.loads(row['preferences'])
                except Exception:
                    prefs = {}
            return jsonify(prefs)
        else:
            data = request.get_json() or {}
            import json
            prefs_json = json.dumps(data)
            with conn.cursor() as cursor:
                cursor.execute('UPDATE users SET preferences=%s WHERE id=%s', (prefs_json, current_user.id))
                conn.commit()
            conn.close()
            return jsonify({'success': True})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/admin/grades', methods=['POST'])
@login_required
def admin_add_grade():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    data = request.get_json()
    user = get_user_by_username(data.get('student_username'))
    course = get_course_by_code(data.get('course_code'))
    if not user or not course:
        return jsonify({'success': False, 'message': 'Invalid student or course'}), 400
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute('INSERT INTO grades (user_id, course_id, grade) VALUES (%s, %s, %s)',
                (user['id'], course['id'], data.get('grade')))
            conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Grade added'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Failed to add grade'}), 400

@app.route('/api/admin/grades', methods=['GET'])
@login_required
def admin_list_grades():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT g.id, u.username as student, c.code as course, g.grade
            FROM grades g
            JOIN users u ON g.user_id = u.id
            JOIN courses c ON g.course_id = c.id
        ''')
        grades = cursor.fetchall()
    conn.close()
    return jsonify(grades)

@app.route('/api/admin/attendance', methods=['POST'])
@login_required
def admin_add_attendance():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    data = request.get_json()
    user = get_user_by_username(data.get('student_username'))
    course = get_course_by_code(data.get('course_code'))
    if not user or not course:
        return jsonify({'success': False, 'message': 'Invalid student or course'}), 400
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute('INSERT INTO attendance (user_id, course_id, date, status, marked_by) VALUES (%s, %s, %s, %s, %s)',
                (user['id'], course['id'], data.get('date'), data.get('status'), current_user.id))
            conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Attendance added'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Failed to add attendance'}), 400

@app.route('/api/admin/attendance', methods=['GET'])
@login_required
def admin_list_attendance():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('''
            SELECT a.id, u.username as student, c.code as course, a.date, a.status
            FROM attendance a
            JOIN users u ON a.user_id = u.id
            JOIN courses c ON a.course_id = c.id
        ''')
        records = cursor.fetchall()
    conn.close()
    return jsonify(records)

@app.route('/api/admin/documents', methods=['POST'])
@login_required
def admin_add_document():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    file = request.files.get('file')
    title = request.form.get('title')
    description = request.form.get('description')
    is_public = request.form.get('is_public') == 'true'
    if not file or not title:
        return jsonify({'success': False, 'message': 'Missing file or title'}), 400
    # Prepare uploads directory (inside backend folder)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    upload_dir = os.path.join(base_dir, 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    # Sanitize filename and build absolute path
    filename = secure_filename(file.filename)
    file_path = os.path.join(upload_dir, filename)
    try:
        file.save(file_path)
    except Exception as e:
        return jsonify({'success': False, 'message': 'Failed to save file'}), 500
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                'INSERT INTO documents (title, description, file_path, file_type, file_size, uploaded_by, is_public) VALUES (%s, %s, %s, %s, %s, %s, %s)',
                (title, description, file_path, file.content_type, file.content_length, current_user.id, is_public)
            )
            conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Document uploaded'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Failed to upload document'}), 400

@app.route('/api/admin/documents', methods=['GET'])
@login_required
def admin_list_documents():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT id, title, description, file_path, file_type, file_size, uploaded_at, is_public FROM documents')
        docs = cursor.fetchall()
    conn.close()
    return jsonify(docs)


@app.route('/api/admin/plagiarism/check', methods=['POST'])
@login_required
def admin_plagiarism_check():
    if not is_admin_or_faculty():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    try:
        content = request.form.get('content') or ''
        uploaded = request.files.get('file')
        text = ''
        if uploaded and uploaded.filename:
            mt = (uploaded.mimetype or '').lower()
            fn = uploaded.filename.lower()
            if mt.startswith('text') or fn.endswith('.txt'):
                text = uploaded.stream.read().decode('utf-8', errors='ignore')
            elif 'pdf' in mt or fn.endswith('.pdf'):
                # Extract text from PDF (try PyPDF2, fall back to pdfminer)
                extracted = ''
                try:
                    from PyPDF2 import PdfReader
                    reader = PdfReader(uploaded.stream)
                    parts = []
                    for page in reader.pages:
                        try:
                            parts.append(page.extract_text() or '')
                        except Exception:
                            continue
                    extracted = '\n'.join(parts)
                except Exception:
                    extracted = ''
                if not extracted.strip():
                    try:
                        uploaded.stream.seek(0)
                        from pdfminer.high_level import extract_text
                        extracted = extract_text(uploaded.stream)
                    except Exception:
                        extracted = ''
                if not extracted.strip():
                    return jsonify({'success': False, 'message': 'Failed to read PDF content (no text layer found)'}), 400
                text = extracted
            else:
                return jsonify({'success': False, 'message': 'Unsupported file type. Use .txt or .pdf'}), 400
        if not text:
            text = (content or '').strip()
        if not text:
            return jsonify({'success': False, 'message': 'No content provided'}), 400

        # Build corpus from stored text/plain and PDF documents
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute('SELECT id, title, file_path, file_type FROM documents ORDER BY uploaded_at DESC LIMIT 200')
            docs = cursor.fetchall()
        conn.close()

        corpus = []
        meta = []
        for d in docs:
            try:
                fp = d.get('file_path')
                ft = (d.get('file_type') or '').lower()
                if not fp or not os.path.exists(fp):
                    continue
                body = ''
                if ft.startswith('text') or fp.lower().endswith('.txt'):
                    with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
                        body = f.read()
                elif 'pdf' in ft or fp.lower().endswith('.pdf'):
                    body = ''
                    try:
                        from PyPDF2 import PdfReader
                        with open(fp, 'rb') as f:
                            reader = PdfReader(f)
                            parts = []
                            for page in reader.pages:
                                try:
                                    parts.append(page.extract_text() or '')
                                except Exception:
                                    continue
                            body = '\n'.join(parts)
                    except Exception:
                        body = ''
                    if not body.strip():
                        try:
                            from pdfminer.high_level import extract_text
                            body = extract_text(fp) or ''
                        except Exception:
                            body = ''
                if body and body.strip():
                    meta.append({'id': d['id'], 'title': d.get('title') or os.path.basename(fp)})
                    corpus.append(body)
            except Exception:
                continue

        if not corpus:
            return jsonify({'success': True, 'matches': [], 'message': 'No reference text documents available yet'}), 200

        # Compute TF-IDF cosine similarity
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        vectorizer = TfidfVectorizer(ngram_range=(1,2), max_features=50000)
        X = vectorizer.fit_transform(corpus + [text])
        sims = cosine_similarity(X[-1], X[:-1]).flatten()
        top_idx = sims.argsort()[::-1][:5]
        results = []
        for idx in top_idx:
            results.append({
                'title': meta[idx]['title'],
                'similarity': float(round(sims[idx]*100, 2))
            })
        return jsonify({'success': True, 'matches': results})
    except Exception as e:
        return jsonify({'success': False, 'message': 'Plagiarism check failed', 'error': str(e)}), 500


def get_user_by_username(username):
    if not username: return None
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
        user = cursor.fetchone()
    conn.close()
    return user

def get_course_by_code(code):
    if not code: return None
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute('SELECT * FROM courses WHERE code = %s', (code,))
        course = cursor.fetchone()
    conn.close()
    return course

@app.route('/api/ai/models', methods=['GET'])
@login_required
def get_ai_models():
    """Get available AI models"""
    try:
        if OLLAMA_AVAILABLE:
            models = get_available_models()
            return jsonify({'models': models})
        else:
            return jsonify({'models': []})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/switch-model', methods=['POST'])
@login_required
def switch_ai_model():
    """Switch AI model"""
    if not is_admin_or_faculty():
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        data = request.get_json()
        model_name = data.get('model')
        
        if not model_name:
            return jsonify({'error': 'Model name required'}), 400
        
        if OLLAMA_AVAILABLE:
            success = switch_model(model_name)
            if success:
                return jsonify({'message': f'Switched to model: {model_name}'})
            else:
                return jsonify({'error': 'Failed to switch model'}), 500
        else:
            return jsonify({'error': 'AI integration not available'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/web-search', methods=['POST'])
@login_required
def toggle_web_search():
    """Toggle web search for AI responses"""
    try:
        data = request.get_json()
        enable = data.get('enable', True)
        
        # Store web search preference in session
        session['web_search_enabled'] = enable
        
        return jsonify({'message': f'Web search {"enabled" if enable else "disabled"}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/streaming', methods=['POST'])
@login_required
def toggle_streaming():
    """Toggle streaming responses for ChatGPT-like experience"""
    try:
        data = request.get_json()
        enable = data.get('enable', True)
        
        # Store streaming preference in session
        session['streaming_enabled'] = enable
        
        return jsonify({'message': f'Streaming responses {"enabled" if enable else "disabled"}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Running Enhanced Flask app")
    try:
        route_list = sorted([str(rule) for rule in app.url_map.iter_rules()])
        print("Loaded routes (first 15):", route_list[:15])
        print("... total routes:", len(route_list))
    except Exception as e:
        print("Route introspection error:", e)
    
    # Build FAQ index for semantic search (only if database is available)
    print("Building FAQ index for semantic search...")
    try:
        rebuild_faq_index()
        print("FAQ index built successfully")
    except Exception as e:
        print(f"Warning: Could not build FAQ index (database may not be running): {e}")
        print("The chatbot will still work with basic NLP capabilities")
    
    # Initialize Ollama AI integration
    print("Initializing Ollama AI integration...")
    if OLLAMA_AVAILABLE:
        try:
            if initialize_advanced_ai("llama3.2:3b"):
                print("✅ Ollama AI integration ready!")
                print("   • ChatGPT-like conversations enabled")
                print("   • Free, local AI model (no API costs)")
            else:
                print("⚠️ Ollama not available - using enhanced NLP fallback")
        except Exception as e:
            print(f"⚠️ Ollama initialization failed: {e}")
            print("   • Using enhanced NLP fallback")
    else:
        print("⚠️ Ollama package not installed - using enhanced NLP fallback")
    
    print("🚀 Starting enhanced chatbot with AI capabilities...")
    print("   • Intent detection with confidence scoring")
    print("   • Entity extraction (course codes, names, etc.)")
    print("   • Sentiment analysis")
    print("   • Question classification")
    print("   • Context-aware conversations")
    print("   • Multi-language support")
    print("   • Enhanced response generation")
    print("   • Real-time web search integration")
    print("   • Multiple free AI models support")
    
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
