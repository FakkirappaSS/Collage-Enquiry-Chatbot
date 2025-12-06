#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive KLE Institute of Technology Data Collector
For Final Year Project - AI-Powered College Chatbot
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin, urlparse
import pymysql
from pymysql.cursors import DictCursor
import os

class KLEITDataCollector:
    def __init__(self):
        self.base_url = "https://kleit.ac.in"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.collected_data = {
            'academic_programs': [],
            'admissions': [],
            'facilities': [],
            'departments': [],
            'faculty': [],
            'research': [],
            'placements': [],
            'student_life': [],
            'events': [],
            'contact_info': [],
            'general_info': []
        }
        
    def get_db_connection(self):
        return pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='college_chatbot',
            cursorclass=DictCursor
        )
    
    def scrape_page(self, url, category):
        """Scrape content from a specific page"""
        try:
            full_url = urljoin(self.base_url, url)
            print(f"Scraping: {full_url}")
            
            response = self.session.get(full_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text content
            text_content = soup.get_text()
            
            # Clean up text
            lines = (line.strip() for line in text_content.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            # Extract headings
            headings = []
            for tag in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
                headings.append(tag.get_text().strip())
            
            # Extract links
            links = []
            for link in soup.find_all('a', href=True):
                href = link.get('href')
                text = link.get_text().strip()
                if text and href:
                    links.append({'text': text, 'url': urljoin(full_url, href)})
            
            return {
                'url': full_url,
                'title': soup.title.get_text().strip() if soup.title else '',
                'headings': headings,
                'content': text,
                'links': links,
                'category': category
            }
            
        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return None
    
    def collect_academic_programs(self):
        """Collect information about academic programs"""
        print("\n=== Collecting Academic Programs ===")
        
        # Main programs page
        programs_data = self.scrape_page('/academics/programs', 'academic_programs')
        if programs_data:
            self.collected_data['academic_programs'].append(programs_data)
        
        # Individual program pages
        program_urls = [
            '/academics/computer-science-engineering',
            '/academics/information-science-engineering',
            '/academics/electronics-communication-engineering',
            '/academics/mechanical-engineering',
            '/academics/civil-engineering',
            '/academics/artificial-intelligence-machine-learning'
        ]
        
        for url in program_urls:
            data = self.scrape_page(url, 'academic_programs')
            if data:
                self.collected_data['academic_programs'].append(data)
            time.sleep(1)  # Be respectful to the server
    
    def collect_admissions_info(self):
        """Collect admission-related information"""
        print("\n=== Collecting Admissions Information ===")
        
        admission_urls = [
            '/admissions',
            '/admissions/eligibility',
            '/admissions/application-process',
            '/admissions/fee-structure',
            '/admissions/scholarships'
        ]
        
        for url in admission_urls:
            data = self.scrape_page(url, 'admissions')
            if data:
                self.collected_data['admissions'].append(data)
            time.sleep(1)
    
    def collect_facilities_info(self):
        """Collect information about campus facilities"""
        print("\n=== Collecting Facilities Information ===")
        
        facility_urls = [
            '/facilities/library',
            '/facilities/laboratories',
            '/facilities/hostels',
            '/facilities/sports',
            '/facilities/transportation',
            '/facilities/cafeteria'
        ]
        
        for url in facility_urls:
            data = self.scrape_page(url, 'facilities')
            if data:
                self.collected_data['facilities'].append(data)
            time.sleep(1)
    
    def collect_departments_info(self):
        """Collect department-specific information"""
        print("\n=== Collecting Departments Information ===")
        
        department_urls = [
            '/departments/computer-science',
            '/departments/information-science',
            '/departments/electronics',
            '/departments/mechanical',
            '/departments/civil',
            '/departments/ai-ml'
        ]
        
        for url in department_urls:
            data = self.scrape_page(url, 'departments')
            if data:
                self.collected_data['departments'].append(data)
            time.sleep(1)
    
    def collect_placement_info(self):
        """Collect placement and career information"""
        print("\n=== Collecting Placement Information ===")
        
        placement_urls = [
            '/placements',
            '/placements/companies',
            '/placements/statistics',
            '/placements/training'
        ]
        
        for url in placement_urls:
            data = self.scrape_page(url, 'placements')
            if data:
                self.collected_data['placements'].append(data)
            time.sleep(1)
    
    def collect_student_life_info(self):
        """Collect student life and activities information"""
        print("\n=== Collecting Student Life Information ===")
        
        student_life_urls = [
            '/student-life',
            '/student-life/clubs',
            '/student-life/events',
            '/student-life/cultural-activities',
            '/student-life/technical-fests'
        ]
        
        for url in student_life_urls:
            data = self.scrape_page(url, 'student_life')
            if data:
                self.collected_data['student_life'].append(data)
            time.sleep(1)
    
    def collect_contact_info(self):
        """Collect contact and location information"""
        print("\n=== Collecting Contact Information ===")
        
        contact_urls = [
            '/contact',
            '/about/location',
            '/about/contact-details'
        ]
        
        for url in contact_urls:
            data = self.scrape_page(url, 'contact_info')
            if data:
                self.collected_data['contact_info'].append(data)
            time.sleep(1)
    
    def collect_general_info(self):
        """Collect general college information"""
        print("\n=== Collecting General Information ===")
        
        general_urls = [
            '/about',
            '/about/history',
            '/about/vision-mission',
            '/about/leadership',
            '/about/accreditations'
        ]
        
        for url in general_urls:
            data = self.scrape_page(url, 'general_info')
            if data:
                self.collected_data['general_info'].append(data)
            time.sleep(1)
    
    def generate_faqs_from_data(self):
        """Generate comprehensive FAQs from collected data"""
        print("\n=== Generating FAQs from Collected Data ===")
        
        faqs = []
        
        # Academic Programs FAQs
        for program in self.collected_data['academic_programs']:
            if 'Computer Science' in program.get('title', ''):
                faqs.extend([
                    {
                        'question': 'What are the computer science programs offered?',
                        'answer': f"KLE Institute of Technology offers Computer Science Engineering program. {program.get('content', '')[:200]}... For detailed information, visit: {program.get('url', '')}",
                        'category': 'academics'
                    },
                    {
                        'question': 'What is the duration of CSE program?',
                        'answer': 'The Computer Science Engineering program is a 4-year undergraduate program leading to B.E. degree.',
                        'category': 'academics'
                    }
                ])
        
        # Admissions FAQs
        for admission in self.collected_data['admissions']:
            faqs.extend([
                {
                    'question': 'How can I apply for admission?',
                    'answer': f"Admission process information: {admission.get('content', '')[:300]}... For complete details, visit: {admission.get('url', '')}",
                    'category': 'admissions'
                },
                {
                    'question': 'What is the fee structure?',
                    'answer': f"Fee structure details: {admission.get('content', '')[:300]}... For complete fee details, visit: {admission.get('url', '')}",
                    'category': 'admissions'
                }
            ])
        
        # Placement FAQs
        for placement in self.collected_data['placements']:
            faqs.extend([
                {
                    'question': 'Which companies visit for placements?',
                    'answer': f"Placement companies: {placement.get('content', '')[:300]}... For complete placement information, visit: {placement.get('url', '')}",
                    'category': 'placements'
                },
                {
                    'question': 'What is the average package?',
                    'answer': f"Placement statistics: {placement.get('content', '')[:300]}... For detailed placement statistics, visit: {placement.get('url', '')}",
                    'category': 'placements'
                }
            ])
        
        # Contact FAQs
        for contact in self.collected_data['contact_info']:
            faqs.extend([
                {
                    'question': 'How can I contact the college?',
                    'answer': f"Contact information: {contact.get('content', '')[:300]}... For complete contact details, visit: {contact.get('url', '')}",
                    'category': 'contact'
                },
                {
                    'question': 'Where is KLE Institute of Technology located?',
                    'answer': f"Location details: {contact.get('content', '')[:300]}... For location and directions, visit: {contact.get('url', '')}",
                    'category': 'contact'
                }
            ])
        
        return faqs
    
    def save_to_database(self, faqs):
        """Save generated FAQs to database"""
        print("\n=== Saving FAQs to Database ===")
        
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
            
            # Insert FAQs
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
    
    def save_raw_data(self):
        """Save raw collected data to JSON file"""
        print("\n=== Saving Raw Data ===")
        
        with open('kleit_raw_data.json', 'w', encoding='utf-8') as f:
            json.dump(self.collected_data, f, indent=2, ensure_ascii=False)
        
        print("✅ Raw data saved to kleit_raw_data.json")
    
    def run_complete_collection(self):
        """Run the complete data collection process"""
        print("🚀 Starting Comprehensive KLE IT Data Collection")
        print("=" * 60)
        
        # Collect all types of data
        self.collect_academic_programs()
        self.collect_admissions_info()
        self.collect_facilities_info()
        self.collect_departments_info()
        self.collect_placement_info()
        self.collect_student_life_info()
        self.collect_contact_info()
        self.collect_general_info()
        
        # Save raw data
        self.save_raw_data()
        
        # Generate and save FAQs
        faqs = self.generate_faqs_from_data()
        self.save_to_database(faqs)
        
        print("\n" + "=" * 60)
        print("🎉 Data Collection Complete!")
        print(f"📊 Collected data from {sum(len(v) for v in self.collected_data.values())} pages")
        print(f"❓ Generated {len(faqs)} FAQs")
        print("=" * 60)

if __name__ == "__main__":
    collector = KLEITDataCollector()
    collector.run_complete_collection()
