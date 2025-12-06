#!/usr/bin/env python3
"""
Setup script for KLEIT College Chatbot
This script helps initialize the database and run the application.
"""

import os
import sys
import subprocess
import pymysql
from pymysql.cursors import DictCursor

def check_dependencies():
    """Check if required dependencies are installed"""
    print("Checking dependencies...")
    
    try:
        import flask
        import flask_socketio
        import flask_login
        import flask_mail
        import flask_wtf
        import flask_cors
        import pymysql
        import bcrypt
        print("✓ All Python dependencies are available")
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Please install dependencies using: pip install -r backend/requirements.txt")
        return False
    
    return True

def setup_database():
    """Initialize the database with schema and sample data"""
    print("Setting up database...")
    
    try:
        # Read the schema file
        with open('database/schema.sql', 'r') as f:
            schema = f.read()
        
        # Connect to MySQL (without specifying database first)
        conn = pymysql.connect(
            host='127.0.0.1',
            user='root',
            password='',
            charset='utf8mb4'
        )
        
        with conn.cursor() as cursor:
            # Execute the schema
            for statement in schema.split(';'):
                if statement.strip():
                    cursor.execute(statement)
            
            conn.commit()
        
        conn.close()
        print("✓ Database setup completed successfully")
        return True
        
    except Exception as e:
        print(f"✗ Database setup failed: {e}")
        print("Please make sure MySQL is running and accessible")
        return False

def run_backend():
    """Run the Flask backend server"""
    print("Starting backend server...")
    
    try:
        os.chdir('backend')
        subprocess.run([sys.executable, 'app.py'], check=True)
    except KeyboardInterrupt:
        print("\nBackend server stopped")
    except Exception as e:
        print(f"✗ Failed to start backend: {e}")

def run_frontend():
    """Run the frontend (simple HTTP server)"""
    print("Starting frontend server...")
    
    try:
        os.chdir('frontend')
        subprocess.run([sys.executable, '-m', 'http.server', '8080'], check=True)
    except KeyboardInterrupt:
        print("\nFrontend server stopped")
    except Exception as e:
        print(f"✗ Failed to start frontend: {e}")

def main():
    print("=== KLEIT College Chatbot Setup ===\n")
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Setup database
    if not setup_database():
        return
    
    print("\n=== Setup Complete ===")
    print("The application is ready to run!")
    print("\nTo start the backend server:")
    print("  cd backend && python app.py")
    print("\nTo start the frontend server:")
    print("  cd frontend && python -m http.server 8080")
    print("\nThen open http://localhost:8080 in your browser")
    
    # Ask if user wants to start servers
    response = input("\nWould you like to start the backend server now? (y/n): ")
    if response.lower() in ['y', 'yes']:
        run_backend()

if __name__ == "__main__":
    main() 