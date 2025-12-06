#!/usr/bin/env python3
"""
Add specific FAQs for common queries
"""
import pymysql
from datetime import datetime

# Database configuration
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '',
    'database': 'college_chatbot',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    return pymysql.connect(**DB_CONFIG)

def add_specific_faqs():
    """Add specific FAQs for common queries"""
    
    specific_faqs = [
        # Payment-related queries
        {
            'question': 'How to pay fees online?',
            'answer': 'To pay fees online: 1) Visit student.college.edu/fees, 2) Log in with your student ID, 3) Select the fee type, 4) Choose payment method (Credit/Debit card, Net Banking, UPI), 5) Complete payment. You will receive a payment confirmation email.',
            'category': 'fees'
        },
        {
            'question': 'What is the payment link?',
            'answer': 'The online payment link is: student.college.edu/fees. You can also pay at the finance office during working hours (9 AM - 5 PM, Monday to Friday).',
            'category': 'fees'
        },
        {
            'question': 'Can I pay fees online?',
            'answer': 'Yes, online fee payment is available through our secure payment gateway at student.college.edu/fees. Accepted payment methods: Credit/Debit cards, Net Banking, UPI, and digital wallets.',
            'category': 'fees'
        },
        {
            'question': 'Online payment link for fees',
            'answer': 'Online payment link: student.college.edu/fees. Log in with your student credentials and follow the payment process. For assistance, contact the finance office.',
            'category': 'fees'
        },
        
        # Attendance-related queries
        {
            'question': 'How to check attendance?',
            'answer': 'To check your attendance: 1) Log in to student portal, 2) Go to Student Dashboard, 3) Click on "Attendance" tab, 4) View attendance by course and overall percentage. Minimum 75% attendance is required.',
            'category': 'academics'
        },
        {
            'question': 'Where can I see my attendance?',
            'answer': 'Your attendance is available in the Student Dashboard under the "Attendance" section. You can view attendance for each course and track your overall attendance percentage.',
            'category': 'academics'
        },
        {
            'question': 'How to check student attendance?',
            'answer': 'Student attendance can be checked in the Student Dashboard → Attendance tab. You can view attendance by course, date-wise records, and overall attendance percentage.',
            'category': 'academics'
        },
        {
            'question': 'Attendance of student mailari',
            'answer': 'To check attendance for student Mailari or any specific student, please log in to your student portal and go to the Attendance section. For privacy reasons, individual student attendance is only visible to the student and authorized faculty.',
            'category': 'academics'
        },
        
        # Company/Placement queries
        {
            'question': 'Which companies will visit this college?',
            'answer': 'Companies visiting our campus include: TCS, Infosys, Wipro, Cognizant, Accenture, IBM, Amazon, Microsoft, Google, and many startups. The list is updated regularly on the placement portal.',
            'category': 'placements'
        },
        {
            'question': 'What companies visit for placements?',
            'answer': 'Top companies visiting for placements: TCS, Infosys, Wipro, Cognizant, Accenture, IBM, Amazon, Microsoft, Google, and various startups. Average placement rate is 85%.',
            'category': 'placements'
        },
        {
            'question': 'Salary package details',
            'answer': 'Average salary packages range from ₹3.5-8 LPA depending on the program and company. Computer Science students typically receive higher packages. Highest package offered was ₹18 LPA.',
            'category': 'placements'
        },
        {
            'question': 'What is the salary package?',
            'answer': 'Salary packages vary by company and role: Average 3.5-8 LPA, Highest 18 LPA. Computer Science and IT students typically receive higher packages. Detailed salary information is shared during company presentations.',
            'category': 'placements'
        },
        
        # General queries
        {
            'question': 'Hi',
            'answer': 'Hello! I\'m your college assistant. How can I help you today? I can provide information about admissions, courses, fees, library, placements, academics, facilities, and events.',
            'category': 'general'
        },
        {
            'question': 'Hello',
            'answer': 'Hi there! Welcome to our college. What would you like to know? I\'m here to help with any college-related questions.',
            'category': 'general'
        }
    ]
    
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            for faq in specific_faqs:
                # Check if FAQ already exists
                cursor.execute('SELECT id FROM faqs WHERE question = %s', (faq['question'],))
                if not cursor.fetchone():
                    # Get admin user ID
                    cursor.execute('SELECT id FROM users WHERE username = %s', ('admin',))
                    admin_user = cursor.fetchone()
                    admin_id = admin_user['id'] if admin_user else 1
                    
                    cursor.execute('''
                        INSERT INTO faqs (question, answer, category, created_by, created_at, updated_at, is_active) 
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ''', (
                        faq['question'], 
                        faq['answer'], 
                        faq['category'], 
                        admin_id,
                        datetime.now(),
                        datetime.now(),
                        True
                    ))
                    print(f"✅ Added specific FAQ: {faq['question']}")
                else:
                    print(f"⏭️  FAQ already exists: {faq['question']}")
        
        conn.commit()
        print(f"\n🎉 Successfully added {len(specific_faqs)} specific FAQs")
        
    except Exception as e:
        print(f"❌ Error adding specific FAQs: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    print("🚀 Adding specific FAQs for common queries...")
    add_specific_faqs()
    print("✅ Specific FAQs added successfully!")
