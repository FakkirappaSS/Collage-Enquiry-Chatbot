#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enhanced College Knowledge for KLE IT Chatbot
This script adds comprehensive information about KLE Institute of Technology
"""

import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_db_connection():
    """Create database connection"""
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            database=os.getenv('DB_NAME', 'college_chatbot')
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def add_comprehensive_faqs():
    """Add comprehensive FAQs about KLE IT"""
    connection = get_db_connection()
    if not connection:
        return
    
    cursor = connection.cursor()
    
    # Comprehensive FAQs about KLE IT
    comprehensive_faqs = [
        # Academic Programs
        {
            'question': 'What engineering programs are offered at KLE IT?',
            'answer': 'KLE IT offers 6 engineering programs: Computer Science Engineering (CSE), Information Science Engineering (ISE), Electronics & Communication Engineering (ECE), Mechanical Engineering (ME), Civil Engineering (CE), and Artificial Intelligence & Machine Learning (AI&ML). All are 4-year B.E. programs affiliated to VTU.',
            'category': 'academics'
        },
        {
            'question': 'What is the admission process for KLE IT?',
            'answer': 'Admission is through KCET counseling for Karnataka students, COMEDK for others, or management quota. Eligibility requires 10+2 with Physics, Mathematics, and Chemistry/Biology/Computer Science with 45% aggregate (40% for SC/ST/OBC).',
            'category': 'admissions'
        },
        {
            'question': 'What is the fee structure at KLE IT?',
            'answer': 'Government quota: ₹25,000-35,000/year, Management quota: ₹1,00,000-1,50,000/year, Hostel: ₹60,000-80,000/year, Food: ₹25,000-35,000/year. Total hostel cost: ₹1,00,000-1,33,000/year.',
            'category': 'fees'
        },
        {
            'question': 'Which companies visit KLE IT for placements?',
            'answer': 'Top recruiters include TCS, Infosys, Wipro, Cognizant, Accenture, IBM, Amazon, Microsoft, Oracle, SAP, Capgemini, Deloitte, Intel, Qualcomm, Samsung, and Bosch. Average package: ₹4.5-6.5 LPA, highest: ₹12-18 LPA.',
            'category': 'placements'
        },
        {
            'question': 'What facilities are available at KLE IT campus?',
            'answer': 'Modern library with 50,000+ books, digital resources, 24/7 reading halls, computer labs with 200+ computers, high-speed WiFi, separate hostels for boys/girls, multiple food courts, sports facilities, gymnasium, swimming pool, medical center, and 24/7 security.',
            'category': 'facilities'
        },
        {
            'question': 'What are the library timings and rules?',
            'answer': 'Library hours: Mon-Fri 8AM-10PM, Sat 8AM-6PM, Sun 9AM-5PM. Reading halls open 24/7. Students can borrow 3 books for 15 days. Late fee: ₹2/day. Digital library with online databases available.',
            'category': 'library'
        },
        {
            'question': 'What events and activities are organized at KLE IT?',
            'answer': 'Technical symposium, project exhibitions, guest lectures, workshops, college day, tech fest, cultural fest, sports meet, coding competitions, hackathons, placement drives, career fairs, and alumni meets throughout the year.',
            'category': 'events'
        },
        {
            'question': 'What are the hostel facilities and fees?',
            'answer': 'Separate hostels for boys/girls with 24/7 security, single/double/triple rooms with attached bathrooms, 3 meals daily, laundry services, WiFi, common TV room, indoor games, reading room. Total fees: ₹1,00,000-1,33,000/year.',
            'category': 'hostel'
        },
        {
            'question': 'What food options are available in the canteen?',
            'answer': 'Multiple food courts serving South Indian, North Indian, Chinese, and fast food. Coffee shop, juice center, ice cream parlor, vending machines. Prices: Breakfast ₹20-50, Lunch/Dinner ₹40-80, Snacks ₹10-30. Operating hours: 7:30AM-10PM.',
            'category': 'canteen'
        },
        {
            'question': 'What transportation options are available?',
            'answer': 'College buses cover major routes in Hubballi and Dharwad. Monthly passes: ₹1,500-2,500, Semester passes: ₹6,000-10,000. Auto-rickshaws and taxis available at gate. Private vehicle parking with security.',
            'category': 'transport'
        },
        {
            'question': 'What sports facilities are available?',
            'answer': 'Indoor: Table tennis, badminton, chess, carrom. Outdoor: Cricket, football, basketball, volleyball. Modern gymnasium with equipment, Olympic-size swimming pool, multi-purpose sports ground, and fitness training.',
            'category': 'sports'
        },
        {
            'question': 'What are the contact details of KLE IT?',
            'answer': 'Address: KLE Institute of Technology, Hubballi, Karnataka 580030. Phone: +91-836-2378222, Email: info@kleit.ac.in. Office hours: Mon-Fri 9AM-5PM, Sat 9AM-1PM. Website: https://kleit.ac.in',
            'category': 'contact'
        },
        {
            'question': 'What are the academic requirements and attendance policy?',
            'answer': 'Minimum 75% attendance required. Continuous evaluation through assignments and projects. Semester-end examinations with practical components. Industry internships and training programs. Academic counseling and mentoring available.',
            'category': 'academics'
        },
        {
            'question': 'What scholarships are available at KLE IT?',
            'answer': 'Merit-based scholarships up to 50% fee waiver, Government scholarships for SC/ST/OBC students, KLE Society scholarships for deserving students, Sports scholarships 25% fee waiver, Sibling discount 10% for second child.',
            'category': 'fees'
        },
        {
            'question': 'What are the placement statistics at KLE IT?',
            'answer': 'Overall placement rate: 85-90%, CSE: 90-95%, ISE: 88-92%. 15-20% students get multiple offers. 5-8% international placements. Dedicated Training & Placement Cell with industry expert sessions and career counseling.',
            'category': 'placements'
        },
        {
            'question': 'What laboratories and research facilities are available?',
            'answer': 'Computer labs (programming, networking, AI/ML), Electronics labs (circuit design, communication), Mechanical labs (CAD/CAM, manufacturing), Civil labs (structural, surveying), Research labs for innovation and projects.',
            'category': 'lab'
        },
        {
            'question': 'What medical and security facilities are provided?',
            'answer': 'Medical center with first-aid and basic healthcare, 24/7 emergency services. 24/7 security with CCTV surveillance, security personnel, controlled access, fire safety equipment, and quick emergency response.',
            'category': 'medical'
        },
        {
            'question': 'What is the WiFi and internet facility like?',
            'answer': 'High-speed WiFi available throughout campus. Students get individual login credentials. Computer labs with 200+ computers and internet access. Digital library with online databases accessible from anywhere.',
            'category': 'wifi'
        },
        {
            'question': 'How can I reach KLE IT campus?',
            'answer': 'By Air: Hubballi Airport (15 km), By Train: Hubballi Junction (8 km), By Bus: Central Bus Stand (6 km), By Road: Well-connected by NH48 and state highways. College buses available from major areas.',
            'category': 'transport'
        },
        {
            'question': 'What are the payment methods for fees?',
            'answer': 'Online payment through SBI SB Collect portal, Bank transfer to college account, Cash payment at accounts office, Cheque/DD in favor of KLE Institute of Technology. Installment options available.',
            'category': 'fees'
        },
        {
            'question': 'What are the office hours and contact information?',
            'answer': 'Office hours: Monday to Friday 9:00 AM - 5:00 PM, Saturday 9:00 AM - 1:00 PM, Sunday closed. Main office: +91-836-2378222, Email: info@kleit.ac.in. Lunch break: 1:00 PM - 2:00 PM.',
            'category': 'contact'
        }
    ]
    
    try:
        # Insert comprehensive FAQs
        for faq in comprehensive_faqs:
            cursor.execute("""
                INSERT INTO faqs (question, answer, category) 
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                answer = VALUES(answer), 
                category = VALUES(category)
            """, (faq['question'], faq['answer'], faq['category']))
        
        connection.commit()
        print(f"✅ Added {len(comprehensive_faqs)} comprehensive FAQs about KLE IT")
        
    except Error as e:
        print(f"❌ Error adding FAQs: {e}")
    
    finally:
        cursor.close()
        connection.close()

def add_college_specific_responses():
    """Add college-specific response patterns"""
    connection = get_db_connection()
    if not connection:
        return
    
    cursor = connection.cursor()
    
    # Add more specific response patterns
    additional_faqs = [
        {
            'question': 'What is the KCET cutoff for KLE IT?',
            'answer': 'KCET cutoff varies by branch and category. CSE: 15,000-25,000 rank, ISE: 20,000-30,000 rank, ECE: 25,000-35,000 rank, ME: 35,000-45,000 rank, CE: 40,000-50,000 rank. Cutoffs may vary each year based on demand.',
            'category': 'admissions'
        },
        {
            'question': 'What is the hostel food menu like?',
            'answer': 'Breakfast: Idli, dosa, upma, bread, eggs, fruits. Lunch: Rice, dal, vegetables, curd, pickle. Dinner: Roti, dal, vegetables, rice. Weekend special meals. Vegetarian and non-vegetarian options available.',
            'category': 'hostel'
        },
        {
            'question': 'What are the bus routes and timings?',
            'answer': 'Route 1: Hubballi City-College (7AM, 1PM pickup; 5PM, 8PM return). Route 2: Dharwad-College (7:30AM, 1:30PM pickup; 5:30PM, 8:30PM return). Route 3: Airport Road-College. Route 4: Railway Station-College. Route 5: Bus Stand-College. Route 6: Industrial Area-College.',
            'category': 'transport'
        },
        {
            'question': 'What are the library borrowing rules?',
            'answer': 'Students can borrow up to 3 books for 15 days. Reference books are for in-library use only. Late fee: ₹2 per day per book. Lost book penalty: 3 times the book value. Online catalog search and reservation system available.',
            'category': 'library'
        },
        {
            'question': 'What are the sports facilities and timings?',
            'answer': 'Indoor sports: Table tennis, badminton, chess, carrom (6AM-10PM). Outdoor sports: Cricket, football, basketball, volleyball (6AM-8PM). Gymnasium: Modern equipment (6AM-10PM). Swimming pool: Olympic-size with training (6AM-8PM).',
            'category': 'sports'
        },
        {
            'question': 'What are the computer lab facilities?',
            'answer': '200+ computers with latest software, high-speed internet, programming tools, CAD software, simulation software, projectors, printers. Labs open: 8AM-8PM. Special AI/ML lab with GPU servers. Networking lab with Cisco equipment.',
            'category': 'lab'
        },
        {
            'question': 'What are the canteen food prices?',
            'answer': 'Breakfast: ₹20-50 (idli ₹15, dosa ₹25, upma ₹20). Lunch/Dinner: ₹40-80 (meals ₹50, biryani ₹70). Snacks: ₹10-30 (samosa ₹15, pakoda ₹20). Beverages: ₹15-40 (coffee ₹20, juice ₹30). Desserts: ₹20-60 (ice cream ₹40).',
            'category': 'canteen'
        },
        {
            'question': 'What are the hostel room types and prices?',
            'answer': 'Single Room: ₹80,000/year, Double Room: ₹70,000/year, Triple Room: ₹60,000/year. All include attached bathroom, study table, wardrobe, ceiling fan. Food charges: ₹35,000/year. Laundry: ₹8,000/year. Security deposit: ₹10,000 (refundable).',
            'category': 'hostel'
        },
        {
            'question': 'What are the placement training programs?',
            'answer': 'Aptitude training, technical training (programming, DSA, system design), soft skills (communication, leadership), mock interviews, resume building workshops, group discussion practice, industry expert sessions, career counseling.',
            'category': 'placements'
        },
        {
            'question': 'What are the academic calendar events?',
            'answer': 'Semester 1: Aug-Dec, Semester 2: Jan-May. Mid-semester exams: Oct/Nov and Mar/Apr. End-semester exams: Dec and May. Project exhibitions: Nov and Apr. Technical symposium: Feb. College day: March. Placement drives: Sep-May.',
            'category': 'academics'
        },
        {
            'question': 'What are the medical center facilities?',
            'answer': 'First-aid facility, basic healthcare, regular health checkups, emergency services, tie-up with nearby hospitals, ambulance service, health awareness programs, medical insurance guidance, COVID-19 protocols and testing.',
            'category': 'medical'
        }
    ]
    
    try:
        # Insert additional FAQs
        for faq in additional_faqs:
            cursor.execute("""
                INSERT INTO faqs (question, answer, category) 
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                answer = VALUES(answer), 
                category = VALUES(category)
            """, (faq['question'], faq['answer'], faq['category']))
        
        connection.commit()
        print(f"✅ Added {len(additional_faqs)} additional detailed FAQs")
        
    except Error as e:
        print(f"❌ Error adding additional FAQs: {e}")
    
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    print("🚀 Enhancing KLE IT Chatbot Knowledge...")
    add_comprehensive_faqs()
    add_college_specific_responses()
    print("✅ Knowledge enhancement completed!")
