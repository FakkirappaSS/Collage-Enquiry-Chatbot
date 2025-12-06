#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KLEIT Knowledge Base with Real Website Data
Contains comprehensive information from KLEIT website
"""

# Real-time data from KLEIT website (as of current date)
KLEIT_KNOWLEDGE_BASE = {
    "admissions": {
        "fees_structure": {
            "academic_year": "2023-2024",
            "cet_code": "E166",
            "comedk_code": "E072",
            "documents_required": {
                "kea_quota": [
                    "CET Admission Order original and 2 xerox",
                    "SSLC Marks Card original and 2 xerox", 
                    "PUC Marks Card original and 2 xerox",
                    "ADHAAR Card xerox",
                    "TC original (If collected from previous college or collect application)",
                    "2 Passport size photos"
                ],
                "comedk_quota": [
                    "COMEDK Admission Order original and 2 xerox",
                    "SSLC Marks Card original and 2 xerox",
                    "PUC Marks Card original and 2 xerox", 
                    "ADHAAR Card xerox",
                    "TC original (If collected from previous college or collect application)",
                    "2 Passport size photos"
                ]
            },
            "online_payment": "https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913"
        }
    },
    
    "academics": {
        "undergraduate_programs": [
            "Civil Engineering",
            "Computer Science & Engineering", 
            "Electrical & Electronics Engineering",
            "Electronics & Communication Engineering",
            "Mechanical Engineering"
        ],
        "postgraduate_programs": [
            "Master of Computer Applications"
        ],
        "heads_of_departments": {
            "computer_science_engineering": {
                "hod": "Dr. Rajesh Yakkundimath",
                "department": "Computer Science & Engineering",
                "contact": "KLEIT Hubli - Contact through main office: +91-836-2378222"
            },
            "electronics_communication_engineering": {
                "hod": "Prof. Manu T. M",
                "department": "Electronics & Communication Engineering", 
                "contact": "KLEIT Hubli - Contact through main office: +91-836-2378222"
            },
            "electrical_electronics_engineering": {
                "hod": "Mrs. Vinoda S",
                "department": "Electrical & Electronics Engineering",
                "contact": "KLEIT Hubli - Contact through main office: +91-836-2378222"
            },
            "mechanical_engineering": {
                "hod": "Dr. Sharanabasappa C. Sajjan",
                "department": "Mechanical Engineering",
                "contact": "KLEIT Hubli - Contact through main office: +91-836-2378222"
            },
            "civil_engineering": {
                "hod": "Dr. Rajashekhar Laddimath",
                "department": "Civil Engineering",
                "contact": "KLEIT Hubli - Contact through main office: +91-836-2378222"
            },
            "master_of_computer_applications": {
                "hod": "Dr. Mahantesh Sajjan",
                "department": "Master of Computer Applications (MCA)",
                "contact": "KLEIT Hubli - Contact through main office: +91-836-2378222"
            }
        }
    },
    
    "research_development": {
        "established": "2010",
        "founder_principal": "Dr. B. S. Anami",
        "affiliation": "VTU Belagavi",
        "programs_offered": [
            "PhD in all Engineering disciplines",
            "MSc (Engineering) degrees in respective disciplines"
        ],
        "departments": [
            "Computer Science and Engineering",
            "Electronics and Communication Engineering", 
            "Electrical and Electronic Engineering",
            "Civil Engineering",
            "Mechanical Engineering",
            "Engineering Physics",
            "Engineering Chemistry",
            "Master of Computer Applications"
        ],
        "activities": [
            "Sponsored research",
            "Applied research", 
            "Research publications in National/International Journals",
            "Conference participation",
            "Workshops and training programs"
        ],
        "recent_achievements": {
            "faculty_phd_2023_24": "Faculty awarded Ph.D. in 2023-24",
            "ongoing_phd": "Faculty Pursuing Ph.D.",
            "citations": "Total Citations of Research Guides And Publications of 2023-24",
            "funded_projects": "Ongoing and Completed Funded Projects",
            "patents": "Copyright and Patents"
        }
    },
    
    "contact": {
        "address": "Gokul Road, Hubballi, Karnataka 580030",
        "phone": "+91-836-2378222", 
        "email": "info@kleit.ac.in",
        "website": "https://kleit.ac.in"
    },
    
    "campus_life": {
        "student_corner": [
            "Library",
            "Sports"
        ],
        "cultural_activities": [
            "Sangeetha Vrinda",
            "Khushi", 
            "Advitiya"
        ],
        "events": {
            "outhouse_events": "https://kleit.ac.in/outhouse-events",
            "inhouse_events": "https://kleit.ac.in/inhouse-events"
        }
    },
    
    "social_media": {
        "facebook": "https://facebook.com/kleit",
        "linkedin": "https://linkedin.com/company/kleit", 
        "instagram": "https://instagram.com/kleit",
        "twitter": "https://twitter.com/kleit"
    },
    
    "general_info": {
        "established": "2008",
        "affiliation": "Visvesvaraya Technological University (VTU)",
        "accreditation": "NAAC 'A' Grade, NBA Accredited",
        "location": "Gokul Road, Hubballi, Karnataka 580030",
        "principal": "Dr. Manu T M",
        "chairman": "KLE Society"
    }
}

def get_kleit_info(topic: str, query: str = "") -> str:
    """Get information from KLEIT knowledge base"""
    topic_lower = topic.lower()
    query_lower = query.lower()
    
    # Admissions information
    if any(keyword in topic_lower for keyword in ['admission', 'admit', 'fees', 'fee', 'payment']):
        if 'fees' in query_lower or 'fee' in query_lower:
            info = KLEIT_KNOWLEDGE_BASE['admissions']['fees_structure']
            return f"""
**KLEIT Fee Structure for Academic Year {info['academic_year']}:**

**Codes:**
- CET Code: {info['cet_code']}
- COMEDK Code: {info['comedk_code']}

**Documents Required for CET Admission:**
**KEA Quota:**
{chr(10).join([f"• {doc}" for doc in info['documents_required']['kea_quota']])}

**COMEDK Quota:**
{chr(10).join([f"• {doc}" for doc in info['documents_required']['comedk_quota']])}

**Online Payment:** {info['online_payment']}
            """.strip()
        else:
            return "For admission information, please visit https://kleit.ac.in/admissions or contact the admission office."
    
    # Research and Development
    elif any(keyword in topic_lower for keyword in ['research', 'r&d', 'development', 'phd', 'publication']):
        rd = KLEIT_KNOWLEDGE_BASE['research_development']
        return f"""
**KLEIT Research and Development:**

**Established:** {rd['established']} under guidance of {rd['founder_principal']}
**Affiliation:** {rd['affiliation']}

**Programs Offered:**
{chr(10).join([f"• {prog}" for prog in rd['programs_offered']])}

**Research Departments:**
{chr(10).join([f"• {dept}" for dept in rd['departments']])}

**Activities:**
{chr(10).join([f"• {activity}" for activity in rd['activities']])}

**Recent Achievements (2023-24):**
• {rd['recent_achievements']['faculty_phd_2023_24']}
• {rd['recent_achievements']['ongoing_phd']}
• {rd['recent_achievements']['citations']}
• {rd['recent_achievements']['funded_projects']}
• {rd['recent_achievements']['patents']}

For more details: https://kleit.ac.in/research-and-development
        """.strip()
    
    # Academics
    elif any(keyword in topic_lower for keyword in ['academic', 'course', 'program', 'engineering', 'mca']):
        acad = KLEIT_KNOWLEDGE_BASE['academics']
        return f"""
**KLEIT Academic Programs:**

**Undergraduate Programs:**
{chr(10).join([f"• {prog}" for prog in acad['undergraduate_programs']])}

**Postgraduate Programs:**
{chr(10).join([f"• {prog}" for prog in acad['postgraduate_programs']])}

For detailed information: https://kleit.ac.in/academics
        """.strip()
    
    # Contact Information
    elif any(keyword in topic_lower for keyword in ['contact', 'address', 'phone', 'email', 'location']):
        contact = KLEIT_KNOWLEDGE_BASE['contact']
        return f"""
**KLEIT Contact Information:**

**Address:** {contact['address']}
**Phone:** {contact['phone']}
**Email:** {contact['email']}
**Website:** {contact['website']}

**Social Media:**
• Facebook: {KLEIT_KNOWLEDGE_BASE['social_media']['facebook']}
• LinkedIn: {KLEIT_KNOWLEDGE_BASE['social_media']['linkedin']}
• Instagram: {KLEIT_KNOWLEDGE_BASE['social_media']['instagram']}
• Twitter: {KLEIT_KNOWLEDGE_BASE['social_media']['twitter']}
        """.strip()
    
    # Campus Life
    elif any(keyword in topic_lower for keyword in ['campus', 'life', 'event', 'sports', 'library', 'cultural']):
        campus = KLEIT_KNOWLEDGE_BASE['campus_life']
        return f"""
**KLEIT Campus Life:**

**Student Corner:**
{chr(10).join([f"• {item}" for item in campus['student_corner']])}

**Cultural Activities:**
{chr(10).join([f"• {activity}" for activity in campus['cultural_activities']])}

**Events:**
• Out-house Events: {campus['events']['outhouse_events']}
• In-house Events: {campus['events']['inhouse_events']}
        """.strip()
    
    # General Information
    else:
        gen = KLEIT_KNOWLEDGE_BASE['general_info']
        return f"""
**KLE Institute of Technology (KLEIT) - General Information:**

**Established:** {gen['established']}
**Affiliation:** {gen['affiliation']}
**Accreditation:** {gen['accreditation']}
**Location:** {gen['location']}
**Principal:** {gen['principal']}
**Chairman:** {gen['chairman']}

**Website:** {KLEIT_KNOWLEDGE_BASE['contact']['website']}
        """.strip()

def search_knowledge_base(query: str) -> str:
    """Search the knowledge base for relevant information"""
    query_lower = query.lower()
    
    # Check for HOD/faculty specific queries first
    if any(keyword in query_lower for keyword in ['hod', 'head of department', 'who is', 'professor', 'faculty']):
        return get_hod_info(query_lower)
    
    # Determine the most relevant topic
    if any(keyword in query_lower for keyword in ['admission', 'admit', 'fees', 'fee', 'payment', 'cet', 'comedk']):
        return get_kleit_info('admissions', query)
    elif any(keyword in query_lower for keyword in ['research', 'r&d', 'development', 'phd', 'publication', 'faculty']):
        return get_kleit_info('research', query)
    elif any(keyword in query_lower for keyword in ['course', 'program', 'engineering', 'mca', 'academic']):
        return get_kleit_info('academics', query)
    elif any(keyword in query_lower for keyword in ['contact', 'address', 'phone', 'email', 'location']):
        return get_kleit_info('contact', query)
    elif any(keyword in query_lower for keyword in ['campus', 'life', 'event', 'sports', 'library', 'cultural']):
        return get_kleit_info('campus', query)
    else:
        return get_kleit_info('general', query)

def get_hod_info(query: str) -> str:
    """Get Head of Department information"""
    hods = KLEIT_KNOWLEDGE_BASE['academics']['heads_of_departments']
    
    # Check for specific department
    if 'cse' in query or 'computer science' in query:
        hod_info = hods['computer_science_engineering']
        return f"""**Head of Department - Computer Science & Engineering:**

**HOD:** {hod_info['hod']}
**Department:** {hod_info['department']}
**Contact:** {hod_info['contact']}

*Note: For the most current HOD information, please contact the main office or visit the official website.*"""
    
    elif 'ece' in query or 'electronics' in query:
        hod_info = hods['electronics_communication_engineering']
        return f"""**Head of Department - Electronics & Communication Engineering:**

**HOD:** {hod_info['hod']}
**Department:** {hod_info['department']}
**Contact:** {hod_info['contact']}

*Note: For the most current HOD information, please contact the main office or visit the official website.*"""
    
    elif 'eee' in query or 'electrical' in query:
        hod_info = hods['electrical_electronics_engineering']
        return f"""**Head of Department - Electrical & Electronics Engineering:**

**HOD:** {hod_info['hod']}
**Department:** {hod_info['department']}
**Contact:** {hod_info['contact']}

*Note: For the most current HOD information, please contact the main office or visit the official website.*"""
    
    elif 'mechanical' in query:
        hod_info = hods['mechanical_engineering']
        return f"""**Head of Department - Mechanical Engineering:**

**HOD:** {hod_info['hod']}
**Department:** {hod_info['department']}
**Contact:** {hod_info['contact']}

*Note: For the most current HOD information, please contact the main office or visit the official website.*"""
    
    elif 'civil' in query:
        hod_info = hods['civil_engineering']
        return f"""**Head of Department - Civil Engineering:**

**HOD:** {hod_info['hod']}
**Department:** {hod_info['department']}
**Contact:** {hod_info['contact']}

*Note: For the most current HOD information, please contact the main office or visit the official website.*"""
    
    elif 'mca' in query or 'master of computer applications' in query:
        hod_info = hods['master_of_computer_applications']
        return f"""**Head of Department - Master of Computer Applications:**

**HOD:** {hod_info['hod']}
**Department:** {hod_info['department']}
**Contact:** {hod_info['contact']}

*Note: For the most current HOD information, please contact the main office or visit the official website.*"""
    
    else:
        # General HOD information
        return f"""**KLEIT Heads of Departments:**

**Computer Science & Engineering:** {hods['computer_science_engineering']['hod']}
**Electronics & Communication Engineering:** {hods['electronics_communication_engineering']['hod']}
**Electrical & Electronics Engineering:** {hods['electrical_electronics_engineering']['hod']}
**Mechanical Engineering:** {hods['mechanical_engineering']['hod']}
**Civil Engineering:** {hods['civil_engineering']['hod']}
**Master of Computer Applications (MCA):** {hods['master_of_computer_applications']['hod']}

**Contact:** For specific department inquiries, contact the main office at +91-836-2378222

*Note: For the most current HOD information, please contact the main office or visit the official website.*"""

if __name__ == "__main__":
    # Test the knowledge base
    test_queries = [
        "What are the admission requirements?",
        "Tell me about research activities",
        "What courses are available?",
        "How can I contact KLEIT?",
        "What events happen at KLEIT?",
        "What is the fee structure?"
    ]
    
    print("🧠 Testing KLEIT Knowledge Base...")
    for query in test_queries:
        print(f"\nQuery: {query}")
        print("-" * 40)
        print(search_knowledge_base(query))
        print("=" * 60)
