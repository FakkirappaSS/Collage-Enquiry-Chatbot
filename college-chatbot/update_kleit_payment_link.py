#!/usr/bin/env python3
"""
Update KLE IT payment FAQs with the correct SB Collect payment link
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

def update_payment_faqs():
    """Update payment FAQs with correct SB Collect link"""
    
    payment_faqs = [
        {
            'question': 'How to pay fees online?',
            'answer': 'KLE IT provides online payment facility through State Bank of India (SBI) SB Collect portal. Visit: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913\n\nSteps:\n1. Visit the SB Collect payment portal\n2. Select payment category (Admission, Examination, Hostel fees, etc.)\n3. Enter your student details\n4. Choose payment method\n5. Complete payment\n\nFor assistance, contact the finance office.',
            'category': 'fees'
        },
        {
            'question': 'What is the payment link?',
            'answer': 'The official online payment link for KLE IT is: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913\n\nThis is the State Bank of India (SBI) SB Collect portal specifically for KLE Institute of Technology. You can also pay at the college finance office during working hours.',
            'category': 'fees'
        },
        {
            'question': 'Can I pay fees online?',
            'answer': 'Yes, KLE IT provides online fee payment facility through SBI SB Collect portal. Visit: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913\n\nAvailable payment categories:\n• Admission - B.Engg\n• Admission - MCA/MTECH/PHD\n• Examination fees\n• Hostel and Mess fees\n• Convocation fees\n• Revaluation fees\n\nAccepted payment methods: Credit/Debit cards, Net Banking, UPI',
            'category': 'fees'
        },
        {
            'question': 'Online payment link for fees',
            'answer': 'Online payment link for KLE IT: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913\n\nThis is the official SBI SB Collect portal for KLE Institute of Technology, Hubli. Select your payment category and follow the payment process.',
            'category': 'fees'
        },
        {
            'question': 'How to pay admission fees online?',
            'answer': 'To pay admission fees online for KLE IT:\n\n1. Visit: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913\n2. Select "ADMISSION - B. Engg" or "Admission - MCA/MTECH/PHD"\n3. Enter your student details\n4. Choose payment method\n5. Complete payment\n\nFor admission-related queries, contact the admissions office.',
            'category': 'fees'
        },
        {
            'question': 'How to pay examination fees online?',
            'answer': 'To pay examination fees online for KLE IT:\n\n1. Visit: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913\n2. Select "EXAMINATION - B.Engg" or "Examination - MCA/MTECH/PHD"\n3. Enter your student details\n4. Choose payment method\n5. Complete payment\n\nFor examination-related queries, contact the examination office.',
            'category': 'fees'
        },
        {
            'question': 'How to pay hostel fees online?',
            'answer': 'To pay hostel fees online for KLE IT:\n\n1. Visit: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913\n2. Select "HOSTEL and MESS FEES"\n3. Enter your student details\n4. Choose payment method\n5. Complete payment\n\nFor hostel-related queries, contact the hostel office.',
            'category': 'fees'
        }
    ]
    
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            for faq in payment_faqs:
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
                    print(f"🔄 Updated payment FAQ: {faq['question']}")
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
                    print(f"✅ Added new payment FAQ: {faq['question']}")
        
        conn.commit()
        print(f"\n🎉 Successfully updated {len(payment_faqs)} payment FAQs with correct SB Collect link")
        
    except Exception as e:
        print(f"❌ Error updating payment FAQs: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    print("🚀 Updating payment FAQs with correct SB Collect link...")
    update_payment_faqs()
    print("✅ Payment FAQs updated successfully!")
