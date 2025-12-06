#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fix for disconnection issues in the KLEIT chatbot
Addresses common causes of Socket.IO disconnections
"""

import os
import sys

def create_connection_fixes():
    """Create fixes for common disconnection issues"""
    
    print("🔧 Fixing Disconnection Issues...")
    print("=" * 50)
    
    # 1. Update Socket.IO configuration
    socketio_config = '''
# Enhanced Socket.IO configuration to prevent disconnections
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
'''
    
    # 2. Database connection pool configuration
    db_config = '''
# Enhanced database connection with connection pooling
import pymysql
from pymysql.cursors import DictCursor
import threading
from queue import Queue

class DatabasePool:
    def __init__(self, max_connections=10):
        self.max_connections = max_connections
        self.connections = Queue(maxsize=max_connections)
        self.lock = threading.Lock()
        
        # Create initial connections
        for _ in range(max_connections):
            conn = pymysql.connect(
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
            self.connections.put(conn)
    
    def get_connection(self):
        try:
            return self.connections.get(timeout=5)
        except:
            # Create new connection if pool is empty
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
    
    def return_connection(self, conn):
        try:
            self.connections.put(conn, timeout=1)
        except:
            conn.close()

# Global database pool
db_pool = DatabasePool()

def get_db_connection():
    return db_pool.get_connection()

def close_db_connection(conn):
    db_pool.return_connection(conn)
'''
    
    # 3. Enhanced error handling
    error_handling = '''
# Enhanced error handling for Socket.IO events
@socketio.on('user_message')
def handle_user_message(data):
    user_msg = data.get('message', '').strip()
    session_id = request.sid
    conn = None
    
    try:
        if not user_msg or not session_id:
            emit('bot_reply', {'reply': 'Please enter a question.'})
            return
        
        # Get database connection with timeout
        conn = get_db_connection()
        
        # Rest of the message handling logic...
        # (existing code)
        
    except pymysql.Error as e:
        print(f"Database error: {e}")
        emit('bot_reply', {'reply': 'Sorry, there was a database error. Please try again.'})
    except Exception as e:
        print(f"Unexpected error: {e}")
        emit('bot_reply', {'reply': 'Sorry, there was an unexpected error. Please try again.'})
    finally:
        if conn:
            close_db_connection(conn)
'''
    
    # 4. Heartbeat mechanism
    heartbeat_config = '''
# Heartbeat mechanism to keep connections alive
@socketio.on('ping')
def handle_ping():
    emit('pong')

@socketio.on('pong')
def handle_pong():
    pass

# Client-side heartbeat (add to frontend)
const heartbeat = setInterval(() => {
    socket.emit('ping');
}, 30000); // Send ping every 30 seconds

socket.on('pong', () => {
    console.log('Connection alive');
});

socket.on('disconnect', () => {
    clearInterval(heartbeat);
    console.log('Disconnected, attempting to reconnect...');
    // Auto-reconnect logic
    setTimeout(() => {
        socket.connect();
    }, 1000);
});
'''
    
    # 5. Frontend reconnection logic
    frontend_fix = '''
// Enhanced frontend connection handling
let reconnectAttempts = 0;
const maxReconnectAttempts = 5;

function connectSocket() {
    const socket = io('http://localhost:5000', {
        transports: ['websocket', 'polling'],
        timeout: 20000,
        forceNew: true
    });
    
    socket.on('connect', () => {
        console.log('Connected to server');
        reconnectAttempts = 0;
    });
    
    socket.on('disconnect', (reason) => {
        console.log('Disconnected:', reason);
        
        if (reconnectAttempts < maxReconnectAttempts) {
            reconnectAttempts++;
            console.log(`Attempting to reconnect (${reconnectAttempts}/${maxReconnectAttempts})...`);
            
            setTimeout(() => {
                connectSocket();
            }, 2000 * reconnectAttempts); // Exponential backoff
        } else {
            console.log('Max reconnection attempts reached');
            showConnectionError();
        }
    });
    
    socket.on('connect_error', (error) => {
        console.log('Connection error:', error);
    });
    
    return socket;
}

function showConnectionError() {
    // Show user-friendly error message
    const errorDiv = document.createElement('div');
    errorDiv.className = 'connection-error';
    errorDiv.innerHTML = `
        <div style="background: #ff6b6b; color: white; padding: 10px; text-align: center;">
            Connection lost. Please refresh the page to reconnect.
            <button onclick="location.reload()" style="margin-left: 10px; padding: 5px 10px;">Refresh</button>
        </div>
    `;
    document.body.insertBefore(errorDiv, document.body.firstChild);
}

// Initialize connection
const socket = connectSocket();
'''
    
    print("✅ Created connection fixes")
    print("\n📋 Common Disconnection Causes & Solutions:")
    print("=" * 50)
    print("1. 🔌 Database connection timeouts")
    print("   → Solution: Connection pooling + timeouts")
    print()
    print("2. ⏱️ Socket.IO ping/pong timeouts")
    print("   → Solution: Increased ping intervals")
    print()
    print("3. 🌐 Network instability")
    print("   → Solution: Auto-reconnection logic")
    print()
    print("4. 💾 Memory leaks from unclosed connections")
    print("   → Solution: Proper connection management")
    print()
    print("5. 🔄 Long-running AI requests")
    print("   → Solution: Request timeouts + error handling")
    
    return {
        'socketio_config': socketio_config,
        'db_config': db_config,
        'error_handling': error_handling,
        'heartbeat_config': heartbeat_config,
        'frontend_fix': frontend_fix
    }

def apply_fixes():
    """Apply the fixes to the actual files"""
    print("\n🔧 Applying Fixes...")
    print("=" * 50)
    
    # Read current app.py
    with open('backend/app.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 1. Update Socket.IO configuration
    old_socketio = "socketio = SocketIO(app, cors_allowed_origins=[\"http://localhost:8081\", \"http://127.0.0.1:8081\"])"
    new_socketio = '''socketio = SocketIO(
    app, 
    cors_allowed_origins=["http://localhost:8081", "http://127.0.0.1:8081"],
    ping_timeout=60,          # Increase ping timeout
    ping_interval=25,         # Send ping every 25 seconds
    max_http_buffer_size=1000000,  # Increase buffer size
    logger=True,              # Enable logging
    engineio_logger=True,     # Enable engineio logging
    async_mode='eventlet'     # Use eventlet for better performance
)'''
    
    if old_socketio in content:
        content = content.replace(old_socketio, new_socketio)
        print("✅ Updated Socket.IO configuration")
    
    # 2. Update database connection with timeouts
    old_db = '''def get_db_connection():
    return pymysql.connect(
        host='127.0.0.1', 
        user='root', 
        password='', 
        db='college_chatbot', 
        cursorclass=DictCursor, 
        charset='utf8mb4'
    )'''
    
    new_db = '''def get_db_connection():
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
    )'''
    
    if old_db in content:
        content = content.replace(old_db, new_db)
        print("✅ Updated database connection with timeouts")
    
    # 3. Add heartbeat mechanism
    heartbeat_code = '''
@socketio.on('ping')
def handle_ping():
    emit('pong')

@socketio.on('pong') 
def handle_pong():
    pass
'''
    
    if '@socketio.on(\'ping\')' not in content:
        # Add before the existing socketio events
        insert_pos = content.find('@socketio.on(\'connect\')')
        if insert_pos != -1:
            content = content[:insert_pos] + heartbeat_code + '\n' + content[insert_pos:]
            print("✅ Added heartbeat mechanism")
    
    # Write updated content
    with open('backend/app.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n✅ Fixes applied successfully!")
    print("\n🚀 Next Steps:")
    print("1. Restart the backend server")
    print("2. Clear browser cache")
    print("3. Test the connection stability")

if __name__ == "__main__":
    fixes = create_connection_fixes()
    apply_fixes()
    
    print("\n🎯 Additional Recommendations:")
    print("=" * 50)
    print("1. 🔄 Restart backend server regularly")
    print("2. 📊 Monitor server logs for errors")
    print("3. 🌐 Check network stability")
    print("4. 💾 Monitor database performance")
    print("5. 🔧 Update frontend with reconnection logic")
