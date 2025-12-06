#!/usr/bin/env python3
"""
Update FAQs with accurate KLE IT information and correct website links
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

def update_kleit_faqs():
    """Update FAQs with accurate KLE IT information"""
    
    kleit_faqs = [
        # College Information
        {
            'question': 'What is the full name of the college?',
            'answer': 'KLE Institute of Technology (KLE IT) is located in Hubli, Karnataka. It is a premier engineering institution offering undergraduate and postgraduate programs.',
            'category': 'general'
        },
        {
            'question': 'Where is KLE IT located?',
            'answer': 'KLE Institute of Technology is located in Hubli, Karnataka. For detailed location and contact information, visit: https://kleit.ac.in/contact',
            'category': 'general'
        },
        {
            'question': 'What is the official website?',
            'answer': 'The official website of KLE Institute of Technology is: https://kleit.ac.in/ You can find all information about admissions, academics, placements, and more on this website.',
            'category': 'general'
        },
        
        # Academic Programs
        {
            'question': 'What courses are available at KLE IT?',
            'answer': 'KLE IT offers the following programs:\n\n**Undergraduate Programs:**\n• Civil Engineering\n• Computer Science & Engineering\n• Electrical & Electronics Engineering\n• Electronics & Communication Engineering\n• Mechanical Engineering\n\n**Postgraduate Programs:**\n• Master of Computer Applications (MCA)\n\nFor detailed information, visit: https://kleit.ac.in/academics',
            'category': 'courses'
        },
        {
            'question': 'What engineering branches are available?',
            'answer': 'KLE IT offers 5 engineering branches:\n• Civil Engineering\n• Computer Science & Engineering\n• Electrical & Electronics Engineering\n• Electronics & Communication Engineering\n• Mechanical Engineering\n\nFor detailed curriculum and information, visit: https://kleit.ac.in/academics',
            'category': 'courses'
        },
        {
            'question': 'Do you offer MCA program?',
            'answer': 'Yes, KLE IT offers Master of Computer Applications (MCA) as a postgraduate program. For admission details and curriculum, visit: https://kleit.ac.in/academics',
            'category': 'courses'
        },
        
        # Admissions
        {
            'question': 'How to apply for admission?',
            'answer': 'For admission to KLE IT, visit the official website: https://kleit.ac.in/admissions\n\nAdmission process typically includes:\n• Online application submission\n• Document verification\n• Entrance exam scores (if applicable)\n• Counseling process\n\nFor specific admission requirements and deadlines, check the admissions page.',
            'category': 'admissions'
        },
        {
            'question': 'What are the admission requirements?',
            'answer': 'Admission requirements vary by program:\n\n**For Engineering Programs:**\n• 10+2 with Physics, Chemistry, Mathematics\n• Valid entrance exam scores (KCET/COMEDK)\n\n**For MCA:**\n• Bachelor\'s degree in relevant field\n• Valid entrance exam scores\n\nFor detailed requirements, visit: https://kleit.ac.in/admissions',
            'category': 'admissions'
        },
        
        # Online Payments
        {
            'question': 'How to pay fees online?',
            'answer': 'KLE IT provides online payment facility. Visit the official payment portal: https://kleit.ac.in/online-payments\n\nSteps:\n1. Visit the online payment page\n2. Enter your student details\n3. Select fee type and amount\n4. Choose payment method\n5. Complete payment\n\nFor assistance, contact the finance office.',
            'category': 'fees'
        },
        {
            'question': 'What is the payment link?',
            'answer': 'The online payment link for KLE IT is: https://kleit.ac.in/online-payments\n\nYou can also pay at the college finance office during working hours. For payment-related queries, contact the finance department.',
            'category': 'fees'
        },
        {
            'question': 'Can I pay fees online?',
            'answer': 'Yes, KLE IT provides online fee payment facility. Visit: https://kleit.ac.in/online-payments\n\nAccepted payment methods include:\n• Credit/Debit cards\n• Net Banking\n• UPI\n• Digital wallets\n\nFor payment assistance, contact the finance office.',
            'category': 'fees'
        },
        
        # Student Corner
        {
            'question': 'What facilities are available for students?',
            'answer': 'KLE IT provides comprehensive facilities:\n\n**Academic Facilities:**\n• Modern laboratories\n• Library with digital resources\n• Computer centers\n• Research facilities\n\n**Student Life:**\n• Sports facilities\n• Cultural activities (Sangeetha Vrinda)\n• Student clubs\n• Hostel accommodation\n\nFor detailed information, visit: https://kleit.ac.in/',
            'category': 'facilities'
        },
        {
            'question': 'What sports facilities are available?',
            'answer': 'KLE IT offers various sports facilities for students. For detailed information about sports infrastructure and activities, visit the Student Corner section: https://kleit.ac.in/\n\nSports facilities typically include indoor and outdoor games, gymnasium, and sports equipment.',
            'category': 'facilities'
        },
        {
            'question': 'What is Sangeetha Vrinda?',
            'answer': 'Sangeetha Vrinda is the cultural wing of KLE IT that promotes music and cultural activities. It includes programs like Khushi and Advitiya. For more information about cultural activities, visit: https://kleit.ac.in/',
            'category': 'events'
        },
        
        # Library
        {
            'question': 'What are the library facilities?',
            'answer': 'KLE IT has a well-equipped library with:\n• Extensive collection of books and journals\n• Digital resources and e-books\n• Study spaces\n• Research materials\n\nFor library timings and services, visit the Student Corner section: https://kleit.ac.in/',
            'category': 'library'
        },
        {
            'question': 'What are the library timings?',
            'answer': 'For library timings and access information, please visit the Student Corner section on the official website: https://kleit.ac.in/\n\nLibrary services are available to all enrolled students with proper identification.',
            'category': 'library'
        },
        
        # Placements
        {
            'question': 'What are the placement opportunities?',
            'answer': 'KLE IT has a dedicated placement cell that works with leading companies. For detailed placement information, statistics, and company details, visit: https://kleit.ac.in/placements\n\nPlacement activities include:\n• Company recruitment drives\n• Career counseling\n• Skill development workshops\n• Interview preparation',
            'category': 'placements'
        },
        {
            'question': 'Which companies visit for placements?',
            'answer': 'KLE IT attracts various companies for campus recruitment. For the complete list of visiting companies, placement statistics, and salary packages, visit the official placements page: https://kleit.ac.in/placements\n\nThe placement cell regularly updates information about upcoming recruitment drives.',
            'category': 'placements'
        },
        
        # Research and Development
        {
            'question': 'What research opportunities are available?',
            'answer': 'KLE IT promotes research and development activities. For information about research projects, collaborations, and development opportunities, visit: https://kleit.ac.in/research-and-development\n\nResearch areas include various engineering disciplines and emerging technologies.',
            'category': 'academics'
        },
        
        # Campus Life
        {
            'question': 'What is campus life like?',
            'answer': 'KLE IT offers a vibrant campus life with:\n• Academic excellence\n• Cultural activities (Sangeetha Vrinda)\n• Sports and recreation\n• Student clubs and organizations\n• Technical events and workshops\n\nFor campus life details, visit: https://kleit.ac.in/',
            'category': 'general'
        },
        
        # Contact Information
        {
            'question': 'How to contact KLE IT?',
            'answer': 'For contact information and office details, visit: https://kleit.ac.in/contact\n\nYou can reach KLE IT through:\n• Official website contact form\n• Phone numbers listed on the website\n• Email addresses for different departments\n• Physical address in Hubli, Karnataka',
            'category': 'general'
        },
        {
            'question': 'What is the contact number?',
            'answer': 'For contact numbers and office details, please visit the official contact page: https://kleit.ac.in/contact\n\nDifferent departments have specific contact numbers listed on the website.',
            'category': 'general'
        }
    ]
    
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            for faq in kleit_faqs:
                # Check if FAQ already exists
                cursor.execute('SELECT id FROM faqs WHERE question = %s', (faq['question'],))
                existing_faq = cursor.fetchone()
                
                if existing_faq:
                    # Update existing FAQ
                    cursor.execute('''
                        UPDATE faqs SET answer = %s, category = %s, updated_at = %s 
                        WHERE question = %s
                    ''', (
                        faq['answer'],
                        faq['category'],
                        datetime.now(),
                        faq['question']
                    ))
                    print(f"🔄 Updated FAQ: {faq['question']}")
                else:
                    # Get admin user ID
                    cursor.execute('SELECT id FROM users WHERE username = %s', ('admin',))
                    admin_user = cursor.fetchone()
                    admin_id = admin_user['id'] if admin_user else 1
                    
                    # Insert new FAQ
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
                    print(f"✅ Added new FAQ: {faq['question']}")
        
        conn.commit()
        print(f"\n🎉 Successfully updated {len(kleit_faqs)} FAQs with KLE IT information")
        
    except Exception as e:
        print(f"❌ Error updating FAQs: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    print("🚀 Updating FAQs with accurate KLE IT information...")
    update_kleit_faqs()
    print("✅ KLE IT FAQs updated successfully!")
