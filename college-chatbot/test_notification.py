#!/usr/bin/env python3
"""
Test script to debug notification system
"""
import requests
import json

BASE_URL = "http://localhost:5000"

def test_notifications_table():
    """Test if notifications table exists and is accessible"""
    print("1. Testing notifications table structure...")
    try:
        response = requests.get(f"{BASE_URL}/api/_debug/notifications-table")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Table exists with {data['count']} records")
            print(f"   Structure: {len(data['structure'])} columns")
            return True
        else:
            print(f"❌ Failed to access table: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_login():
    """Test admin login"""
    print("\n2. Testing admin login...")
    try:
        # Try to login with admin credentials
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        response = requests.post(f"{BASE_URL}/api/login", json=login_data)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"✅ Login successful for user: {data.get('user', {}).get('username')}")
                print(f"   Role: {data.get('user', {}).get('role')}")
                # Get cookies for authenticated requests
                cookies = response.cookies
                return cookies
            else:
                print(f"❌ Login failed: {data.get('message')}")
                return None
        else:
            print(f"❌ Login request failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_notification_creation(cookies):
    """Test notification creation with authentication"""
    print("\n3. Testing notification creation...")
    try:
        notification_data = {
            "username": "student1",
            "title": "Test Notification",
            "message": "This is a test notification from the debug script",
            "type": "info"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/notifications", 
            json=notification_data,
            cookies=cookies
        )
        
        print(f"Response status: {response.status_code}")
        print(f"Response body: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("✅ Notification created successfully!")
                return True
            else:
                print(f"❌ Notification creation failed: {data.get('message')}")
                return False
        else:
            print(f"❌ Request failed with status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("🔍 Testing Notification System\n")
    
    # Test 1: Check table structure
    if not test_notifications_table():
        print("❌ Cannot proceed - table issue")
        return
    
    # Test 2: Try to login
    cookies = test_login()
    if not cookies:
        print("❌ Cannot proceed - login failed")
        print("\n💡 Try these steps:")
        print("   1. Make sure you have an admin user in the database")
        print("   2. Check if the password is correct")
        print("   3. Verify the backend is running")
        return
    
    # Test 3: Try to create notification
    if test_notification_creation(cookies):
        print("\n✅ All tests passed! Notification system is working.")
    else:
        print("\n❌ Notification creation failed. Check backend logs for details.")

if __name__ == "__main__":
    main()
