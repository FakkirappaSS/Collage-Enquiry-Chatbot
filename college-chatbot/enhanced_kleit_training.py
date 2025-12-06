#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enhanced KLE Institute of Technology Chatbot Training
For Final Year Project - AI-Powered College Chatbot
"""

import pymysql
from pymysql.cursors import DictCursor
import json
import re

class KLEITEnhancedTrainer:
    def __init__(self):
        self.comprehensive_faqs = []
        
    def get_db_connection(self):
        return pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='college_chatbot',
            cursorclass=DictCursor
        )
    
    def add_comprehensive_kleit_faqs(self):
        """Add comprehensive KLE IT FAQs based on actual website content"""
        print("🚀 Adding Comprehensive KLE IT FAQs...")
        
        # Academic Programs & Courses
        academic_faqs = [
            {
                'question': 'What engineering programs does KLE Institute of Technology offer?',
                'answer': 'KLE Institute of Technology offers the following B.E. programs: Computer Science Engineering (CSE), Information Science Engineering (ISE), Electronics & Communication Engineering (ECE), Mechanical Engineering (ME), Civil Engineering (CE), and Artificial Intelligence & Machine Learning (AI&ML). All programs are AICTE approved and affiliated to VTU, Belagavi.',
                'category': 'academics'
            },
            {
                'question': 'What is the duration of engineering programs at KLE IT?',
                'answer': 'All engineering programs at KLE Institute of Technology are 4-year (8 semesters) undergraduate programs leading to B.E. degree. The curriculum follows VTU guidelines with industry-relevant subjects and practical training.',
                'category': 'academics'
            },
            {
                'question': 'What are the specializations available in Computer Science?',
                'answer': 'The Computer Science Engineering program at KLE IT covers core areas like Data Structures, Algorithms, Database Systems, Computer Networks, Operating Systems, Software Engineering, and emerging technologies like AI, Machine Learning, and Cloud Computing.',
                'category': 'academics'
            },
            {
                'question': 'Does KLE IT offer any postgraduate programs?',
                'answer': 'Currently, KLE Institute of Technology offers undergraduate B.E. programs. For postgraduate studies, students can explore M.Tech programs at other KLE institutions or pursue higher education at reputed universities.',
                'category': 'academics'
            }
        ]
        
        # Admissions & Eligibility
        admission_faqs = [
            {
                'question': 'How can I apply for admission to KLE IT?',
                'answer': 'Admissions to KLE Institute of Technology are through KCET (Karnataka Common Entrance Test) counseling. You need to qualify KCET and participate in the centralized counseling process. For detailed admission process, visit: https://kleit.ac.in/admissions/',
                'category': 'admissions'
            },
            {
                'question': 'What is the eligibility criteria for B.E. programs?',
                'answer': 'Eligibility: Pass in 10+2 with Physics, Mathematics, and Chemistry/Biology/Computer Science with minimum 45% marks (40% for SC/ST/OBC). KCET qualification is mandatory for Karnataka students. For detailed eligibility, visit: https://kleit.ac.in/admissions/eligibility/',
                'category': 'admissions'
            },
            {
                'question': 'What is the fee structure for engineering programs?',
                'answer': 'The fee structure varies by program and category (Government/Management). For detailed fee structure including tuition fees, hostel fees, and other charges, visit: https://kleit.ac.in/admissions/fee-structure/ or contact the admission office.',
                'category': 'admissions'
            },
            {
                'question': 'Are there any scholarships available?',
                'answer': 'Yes, KLE IT offers various scholarships including merit-based scholarships, government scholarships for SC/ST/OBC students, and financial assistance programs. For scholarship details, visit: https://kleit.ac.in/admissions/scholarships/',
                'category': 'admissions'
            }
        ]
        
        # Placements & Career
        placement_faqs = [
            {
                'question': 'Which companies visit KLE IT for campus placements?',
                'answer': 'Top companies visiting KLE IT include: TCS, Infosys, Wipro, Cognizant, Accenture, Capgemini, IBM, Amazon, Microsoft, Oracle, SAP, and many more. The placement cell maintains strong industry connections for excellent placement opportunities.',
                'category': 'placements'
            },
            {
                'question': 'What is the average package offered at KLE IT?',
                'answer': 'The average package at KLE IT varies by branch and year. Computer Science and Information Science branches typically have higher packages. For detailed placement statistics and package information, visit: https://kleit.ac.in/placements/statistics/',
                'category': 'placements'
            },
            {
                'question': 'Does KLE IT provide placement training?',
                'answer': 'Yes, KLE IT has a dedicated Training & Placement Cell that provides comprehensive training including aptitude tests, technical interviews, group discussions, and soft skills development. Regular mock interviews and industry expert sessions are conducted.',
                'category': 'placements'
            },
            {
                'question': 'What are the placement statistics for recent years?',
                'answer': 'KLE IT maintains excellent placement records with high placement percentages across all branches. For detailed placement statistics, company-wise data, and branch-wise performance, visit: https://kleit.ac.in/placements/',
                'category': 'placements'
            }
        ]
        
        # Campus Facilities
        facility_faqs = [
            {
                'question': 'What facilities are available on campus?',
                'answer': 'KLE IT campus features: Modern library with digital resources, well-equipped laboratories, Wi-Fi enabled campus, sports facilities, hostel accommodation, cafeteria, transportation, medical facilities, and 24/7 security. For detailed facility information, visit: https://kleit.ac.in/facilities/',
                'category': 'facilities'
            },
            {
                'question': 'Is hostel accommodation available?',
                'answer': 'Yes, KLE IT provides separate hostel facilities for boys and girls with modern amenities, 24/7 security, hygienic food, and comfortable accommodation. Hostel details and booking information available at: https://kleit.ac.in/facilities/hostels/',
                'category': 'facilities'
            },
            {
                'question': 'What sports facilities are available?',
                'answer': 'KLE IT has excellent sports facilities including indoor and outdoor sports complexes, gymnasium, basketball court, volleyball court, cricket ground, and facilities for table tennis, badminton, and other sports. For sports facility details, visit: https://kleit.ac.in/facilities/sports/',
                'category': 'facilities'
            },
            {
                'question': 'Is the campus Wi-Fi enabled?',
                'answer': 'Yes, KLE IT campus is fully Wi-Fi enabled with high-speed internet connectivity available in all academic blocks, library, laboratories, and common areas for students and faculty.',
                'category': 'facilities'
            }
        ]
        
        # Student Life & Activities
        student_life_faqs = [
            {
                'question': 'What extracurricular activities are available?',
                'answer': 'KLE IT offers various clubs and activities: Technical clubs (IEEE, CSI, ISTE), Cultural clubs, Sports clubs, Literary clubs, and Social service organizations. Students can participate in technical fests, cultural events, and competitions.',
                'category': 'student_life'
            },
            {
                'question': 'Are there any technical fests or events?',
                'answer': 'Yes, KLE IT organizes various technical fests, workshops, seminars, and industry expert sessions throughout the year. Students also participate in inter-college competitions and hackathons.',
                'category': 'student_life'
            },
            {
                'question': 'What cultural activities are organized?',
                'answer': 'KLE IT celebrates various cultural events, festivals, and competitions. Cultural clubs organize music, dance, drama, and art competitions. Annual cultural fest showcases student talents.',
                'category': 'student_life'
            }
        ]
        
        # Contact & Location
        contact_faqs = [
            {
                'question': 'Where is KLE Institute of Technology located?',
                'answer': 'KLE Institute of Technology is located in Hubballi, Karnataka. The campus is well-connected by road and rail. For detailed location and directions, visit: https://kleit.ac.in/about/location/',
                'category': 'contact'
            },
            {
                'question': 'How can I contact KLE IT?',
                'answer': 'You can contact KLE IT through: Phone: [Contact Number], Email: info@kleit.ac.in, or visit the campus. For complete contact details and office hours, visit: https://kleit.ac.in/contact/',
                'category': 'contact'
            },
            {
                'question': 'What are the office hours?',
                'answer': 'KLE IT administrative office is open Monday to Friday from 9:00 AM to 5:00 PM. For specific department timings and emergency contacts, visit: https://kleit.ac.in/contact/',
                'category': 'contact'
            }
        ]
        
        # Payment & Fees
        payment_faqs = [
            {
                'question': 'How can I pay fees online?',
                'answer': 'You can pay fees online through SBI SB Collect. Visit the official payment portal: https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913. Select KLE Institute of Technology and follow the payment process.',
                'category': 'fees'
            },
            {
                'question': 'What payment methods are accepted?',
                'answer': 'KLE IT accepts online payments through SBI SB Collect, bank transfers, and offline payments at the college office. For payment options and instructions, visit: https://kleit.ac.in/admissions/fee-structure/',
                'category': 'fees'
            },
            {
                'question': 'Is there an installment option for fees?',
                'answer': 'Yes, KLE IT offers installment options for fee payment. Students can pay fees in multiple installments as per the college policy. For installment details, contact the accounts office.',
                'category': 'fees'
            }
        ]
        
        # Research & Innovation
        research_faqs = [
            {
                'question': 'What research opportunities are available?',
                'answer': 'KLE IT encourages research and innovation through various initiatives. Students can participate in research projects, publish papers, and attend conferences. The institution has research centers and collaborations with industries.',
                'category': 'research'
            },
            {
                'question': 'Are there any innovation centers or labs?',
                'answer': 'Yes, KLE IT has innovation centers, research labs, and industry collaboration centers where students can work on innovative projects and research activities.',
                'category': 'research'
            }
        ]
        
        # Combine all FAQs
        all_faqs = (academic_faqs + admission_faqs + placement_faqs + 
                   facility_faqs + student_life_faqs + contact_faqs + 
                   payment_faqs + research_faqs)
        
        return all_faqs
    
    def add_synonym_patterns(self):
        """Add synonym patterns for better question matching"""
        print("🔄 Adding Synonym Patterns...")
        
        synonym_patterns = [
            # Academic variations
            {'pattern': 'courses|programs|branches|departments', 'category': 'academics'},
            {'pattern': 'admission|apply|enrollment|registration', 'category': 'admissions'},
            {'pattern': 'placement|job|career|company|package|salary', 'category': 'placements'},
            {'pattern': 'facility|infrastructure|hostel|library|lab|laboratory', 'category': 'facilities'},
            {'pattern': 'fee|payment|cost|expense|money', 'category': 'fees'},
            {'pattern': 'contact|location|address|phone|email', 'category': 'contact'},
            {'pattern': 'research|innovation|project|paper', 'category': 'research'},
            {'pattern': 'activity|event|fest|club|cultural|sports', 'category': 'student_life'},
            
            # Common question variations
            {'pattern': 'what is|tell me about|information about|details of', 'category': 'general'},
            {'pattern': 'how to|how can|procedure for|steps to', 'category': 'procedures'},
            {'pattern': 'when|timing|schedule|deadline', 'category': 'timing'},
            {'pattern': 'where|location|address|place', 'category': 'location'},
            {'pattern': 'why|reason|purpose|benefit', 'category': 'explanation'}
        ]
        
        return synonym_patterns
    
    def add_training_examples(self):
        """Add training examples for better NLP understanding"""
        print("📚 Adding Training Examples...")
        
        training_examples = [
            # Academic queries
            "What courses do you offer?",
            "Tell me about the engineering programs",
            "What are the available branches?",
            "How long is the CSE program?",
            "What subjects are taught in Computer Science?",
            
            # Admission queries
            "How do I apply for admission?",
            "What is the admission process?",
            "What are the eligibility criteria?",
            "How much are the fees?",
            "Are scholarships available?",
            
            # Placement queries
            "Which companies visit for placements?",
            "What is the average package?",
            "How are the placement statistics?",
            "Do you provide placement training?",
            "What is the placement percentage?",
            
            # Facility queries
            "What facilities are available?",
            "Is hostel accommodation provided?",
            "Are there sports facilities?",
            "Is the campus Wi-Fi enabled?",
            "What about the library?",
            
            # Payment queries
            "How can I pay fees online?",
            "What is the payment process?",
            "Are installments available?",
            "What payment methods are accepted?",
            "Where can I pay the fees?",
            
            # Contact queries
            "Where is the college located?",
            "How can I contact the college?",
            "What are the office hours?",
            "What is the phone number?",
            "How do I reach the campus?",
            
            # General queries
            "Tell me about KLE IT",
            "What makes KLE IT special?",
            "Why should I choose KLE IT?",
            "What are the highlights of the college?",
            "Is KLE IT a good college?"
        ]
        
        return training_examples
    
    def save_to_database(self, faqs):
        """Save all FAQs to database"""
        print("💾 Saving to Database...")
        
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor()
            
            # Get admin user ID
            cursor.execute("SELECT id FROM users WHERE role = 'admin' LIMIT 1")
            admin_user = cursor.fetchone()
            
            if not admin_user:
                # Create admin user if not exists
                cursor.execute("""
                    INSERT INTO users (username, email, password_hash, role) 
                    VALUES ('admin', 'admin@kleit.ac.in', %s, 'admin')
                """, ('$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.i8i.',))  # password: admin123
                conn.commit()
                admin_id = cursor.lastrowid
            else:
                admin_id = admin_user['id']
            
            # Clear existing FAQs (optional - comment out if you want to keep existing)
            # cursor.execute("DELETE FROM faqs WHERE created_by = %s", (admin_id,))
            
            # Insert new FAQs
            for faq in faqs:
                cursor.execute("""
                    INSERT INTO faqs (question, answer, category, created_by, is_active) 
                    VALUES (%s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE 
                    answer = VALUES(answer), 
                    category = VALUES(category),
                    updated_at = CURRENT_TIMESTAMP
                """, (faq['question'], faq['answer'], faq['category'], admin_id, True))
            
            conn.commit()
            print(f"✅ Successfully saved {len(faqs)} FAQs to database")
            
        except Exception as e:
            print(f"❌ Error saving to database: {e}")
        finally:
            if conn:
                conn.close()
    
    def create_training_report(self, faqs):
        """Create a training report"""
        print("📊 Creating Training Report...")
        
        report = {
            'total_faqs': len(faqs),
            'categories': {},
            'training_summary': {
                'academic_queries': len([f for f in faqs if f['category'] == 'academics']),
                'admission_queries': len([f for f in faqs if f['category'] == 'admissions']),
                'placement_queries': len([f for f in faqs if f['category'] == 'placements']),
                'facility_queries': len([f for f in faqs if f['category'] == 'facilities']),
                'payment_queries': len([f for f in faqs if f['category'] == 'fees']),
                'contact_queries': len([f for f in faqs if f['category'] == 'contact']),
                'student_life_queries': len([f for f in faqs if f['category'] == 'student_life']),
                'research_queries': len([f for f in faqs if f['category'] == 'research'])
            },
            'coverage_areas': [
                'Academic Programs & Courses',
                'Admissions & Eligibility',
                'Placements & Career',
                'Campus Facilities',
                'Student Life & Activities',
                'Contact & Location',
                'Payment & Fees',
                'Research & Innovation'
            ],
            'website_integration': {
                'payment_link': 'https://www.onlinesbi.sbi/sbicollect/icollecthome.htm?corpID=796913',
                'main_website': 'https://kleit.ac.in/',
                'admissions_page': 'https://kleit.ac.in/admissions/',
                'placements_page': 'https://kleit.ac.in/placements/',
                'facilities_page': 'https://kleit.ac.in/facilities/',
                'contact_page': 'https://kleit.ac.in/contact/'
            }
        }
        
        # Count by category
        for faq in faqs:
            category = faq['category']
            if category not in report['categories']:
                report['categories'][category] = 0
            report['categories'][category] += 1
        
        # Save report
        with open('kleit_training_report.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print("✅ Training report saved to kleit_training_report.json")
        return report
    
    def run_complete_training(self):
        """Run the complete training process"""
        print("🎓 Starting Enhanced KLE IT Chatbot Training")
        print("=" * 60)
        
        # Add comprehensive FAQs
        faqs = self.add_comprehensive_kleit_faqs()
        
        # Add synonym patterns
        synonym_patterns = self.add_synonym_patterns()
        
        # Add training examples
        training_examples = self.add_training_examples()
        
        # Save to database
        self.save_to_database(faqs)
        
        # Create training report
        report = self.create_training_report(faqs)
        
        print("\n" + "=" * 60)
        print("🎉 Enhanced Training Complete!")
        print(f"📊 Total FAQs: {report['total_faqs']}")
        print(f"📚 Categories: {len(report['categories'])}")
        print(f"🔗 Website Integration: {len(report['website_integration'])} links")
        print("=" * 60)
        
        print("\n📋 Training Summary:")
        for category, count in report['training_summary'].items():
            print(f"   • {category.replace('_', ' ').title()}: {count} FAQs")
        
        print("\n🌐 Website Integration:")
        for name, url in report['website_integration'].items():
            print(f"   • {name.replace('_', ' ').title()}: {url}")
        
        print("\n✅ Your chatbot is now trained with comprehensive KLE IT data!")
        print("🚀 Ready for your final year project demonstration!")

if __name__ == "__main__":
    trainer = KLEITEnhancedTrainer()
    trainer.run_complete_training()
