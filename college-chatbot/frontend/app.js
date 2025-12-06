// Global variables
let currentUser = null;
let socket = null;
let reconnectAttempts = 0;
const maxReconnectAttempts = 5;
const API_BASE = 'http://localhost:5000/api';
let allFAQs = []; // Store all FAQs for search functionality

// Streaming response variables
let currentStreamingMessage = null;
let streamingContent = '';
let streamingTimeout = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Initialize Socket.IO with enhanced configuration
    connectSocket();
    
    // Set up event listeners
    setupEventListeners();
    // Enhance chat UX (prompts, scroll button, copy, timestamps)
    initChatUXEnhancements();
    // Add export chat button in header if present
    initChatHeaderActions();
    
    // Check if user is already logged in
    checkAuthStatus();
    
    // Load initial data
    loadFAQs();

    // Restore chat draft
    try { const d = localStorage.getItem('chat_draft'); if (d) { const el = document.getElementById('userInput'); if (el) el.value = d; } } catch(_) {}

    // Register service worker for PWA
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('service-worker.js').catch(()=>{});
    }
}

function initChatHeaderActions(){
    try {
        const statusBar = document.querySelector('.chat-header');
        if (!statusBar) return;
        // Actions container (right side)
        let actions = document.getElementById('chatHeaderActions');
        if (!actions) {
            actions = document.createElement('div');
            actions.id = 'chatHeaderActions';
            actions.style.marginLeft = 'auto';
            actions.style.display = 'flex';
            actions.style.gap = '8px';
            statusBar.appendChild(actions);
        }
        // Chat search
        if (!document.getElementById('chatSearchWrap')) {
            const wrap = document.createElement('div');
            wrap.id = 'chatSearchWrap';
            wrap.style.display = 'flex';
            wrap.style.alignItems = 'center';
            wrap.style.gap = '6px';
            const input = document.createElement('input');
            input.type = 'text';
            input.id = 'chatSearch';
            input.placeholder = 'Search chat...';
            input.style.padding = '6px 8px';
            input.style.border = '1px solid #ddd';
            input.style.borderRadius = '8px';
            input.oninput = debounce(() => highlightChat(input.value.trim()), 150);
            const clearBtn = document.createElement('button');
            clearBtn.className = 'outline-btn';
            clearBtn.innerHTML = '<i class="fas fa-times"></i>';
            clearBtn.onclick = () => { input.value=''; highlightChat(''); };
            wrap.appendChild(input);
            wrap.appendChild(clearBtn);
            actions.appendChild(wrap);
        }
        // Saved button
        if (!document.getElementById('savedMessagesBtn')) {
            const savedBtn = document.createElement('button');
            savedBtn.id = 'savedMessagesBtn';
            savedBtn.className = 'outline-btn';
            savedBtn.innerHTML = '<i class="fas fa-bookmark"></i> Saved';
            savedBtn.onclick = toggleSavedPanel;
            actions.appendChild(savedBtn);
        }
        // Clear chat (UI-only)
        if (!document.getElementById('clearChatBtn')) {
            const clearBtn = document.createElement('button');
            clearBtn.id = 'clearChatBtn';
            clearBtn.className = 'outline-btn';
            clearBtn.innerHTML = '<i class="fas fa-trash"></i> Clear';
            clearBtn.onclick = clearChatUIOnly;
            actions.appendChild(clearBtn);
        }
        // More menu (contains export options)
        if (!document.getElementById('chatMoreBtn')) {
            const moreBtn = document.createElement('button');
            moreBtn.id = 'chatMoreBtn';
            moreBtn.className = 'outline-btn';
            moreBtn.innerHTML = '<i class="fas fa-ellipsis-h"></i> More';
            moreBtn.onclick = (e) => toggleChatMoreMenu(e.currentTarget);
            actions.appendChild(moreBtn);
        }
    } catch(_) {}
}

function toggleChatMoreMenu(anchor){
    let menu = document.getElementById('chatMoreMenu');
    if (!menu) {
        menu = document.createElement('div');
        menu.id = 'chatMoreMenu';
        menu.style.position = 'fixed';
        menu.style.zIndex = '2147483647';
        menu.style.background = '#fff';
        menu.style.border = '1px solid #e5e7eb';
        menu.style.borderRadius = '8px';
        menu.style.boxShadow = '0 10px 24px rgba(0,0,0,0.12)';
        menu.style.padding = '8px';
        menu.style.minWidth = '180px';
        menu.innerHTML = `
            <button class="outline-btn" style="width:100%; margin:4px 0; text-align:left;" onclick="(function(){ exportChatAsTxt(); hideChatMoreMenu(); })()"><i class='fas fa-file-alt'></i> Export Chat (TXT)</button>
            <button class="outline-btn" style="width:100%; margin:4px 0; text-align:left;" onclick="(function(){ exportChatAsPdf(); hideChatMoreMenu(); })()"><i class='fas fa-file-pdf'></i> Export as PDF</button>
        `;
        document.body.appendChild(menu);
    }
    if (menu.style.display === 'block') { hideChatMoreMenu(); return; }
    const rect = anchor.getBoundingClientRect();
    menu.style.top = `${rect.bottom + 8}px`;
    menu.style.left = `${Math.max(10, rect.right - 200)}px`;
    menu.style.display = 'block';
}

function hideChatMoreMenu(){
    const menu = document.getElementById('chatMoreMenu');
    if (menu) menu.style.display = 'none';
}

document.addEventListener('click', function(e){
    const menu = document.getElementById('chatMoreMenu');
    const btn = document.getElementById('chatMoreBtn');
    if (!menu || !btn) return;
    if (menu.style.display === 'block' && !menu.contains(e.target) && e.target !== btn) {
        hideChatMoreMenu();
    }
});

// College info modal actions
function openCollegeWebsite(){
    window.open('https://kleit.ac.in', '_blank');
}
function openGoogleMaps(){
    // KLEIT location
    const url = 'https://www.google.com/maps/search/?api=1&query=KLE+Institute+of+Technology+Hubballi';
    window.open(url, '_blank');
}
function copyContactInfo(){
    const text = `KLE Institute of Technology\nGokul Road, Hubballi, Karnataka 580030\nPhone: +91-836-2378222\nEmail: info@kleit.ac.in`;
    navigator.clipboard.writeText(text).then(()=>{
        showNotification('Contact info copied', 'success');
    }).catch(()=>{
        showNotification('Failed to copy contact info', 'error');
    });
}
function openAdmissions(){
    // Direct to official site admissions section (update if exact URL differs)
    window.open('https://kleit.ac.in', '_blank');
}
function callCollege(){
    window.location.href = 'tel:+918362378222';
}
function emailAdmissions(){
    window.location.href = 'mailto:admission@kleit.ac.in?subject=Admission%20Enquiry&body=Hello%2C%20I%20would%20like%20to%20enquire%20about%20admissions.';
}

function connectSocket() {
    socket = io('http://localhost:5000', {
        transports: ['websocket', 'polling'],
        timeout: 20000,
        forceNew: true
    });
    
    // Connection event handlers
    socket.on('connect', () => {
        console.log('✅ Connected to server');
        reconnectAttempts = 0;
        hideConnectionError();
    });
    
    socket.on('disconnect', (reason) => {
        console.log('❌ Disconnected:', reason);
        showConnectionError();
        
        if (reconnectAttempts < maxReconnectAttempts) {
            reconnectAttempts++;
            console.log(`🔄 Attempting to reconnect (${reconnectAttempts}/${maxReconnectAttempts})...`);
            
            setTimeout(() => {
                connectSocket();
            }, 2000 * reconnectAttempts); // Exponential backoff
        } else {
            console.log('❌ Max reconnection attempts reached');
            showMaxReconnectError();
        }
    });
    
    socket.on('connect_error', (error) => {
        console.log('❌ Connection error:', error);
    });
    
    // Heartbeat mechanism
    socket.on('pong', () => {
        console.log('💓 Connection alive');
    });
    
    // Set up chat event listeners
    setupChatEventListeners();
    
    // Start heartbeat mechanism
    startHeartbeat();
}

function setupChatEventListeners() {
    // Chat events
    socket.on('bot_reply', function(data) {
        appendMessage('bot', data.reply);
    });
    
    // Streaming response events for ChatGPT-like experience
    socket.on('bot_streaming', function(data) {
        handleStreamingResponse(data.chunk);
    });
    
    socket.on('bot_streaming_complete', function(data) {
        completeStreamingResponse();
    });
    
    socket.on('session_created', function(data) {
        console.log('Session created:', data.session_id);
        // Load recent history once per session
        if (!window.__chatHistoryLoaded) {
            loadChatHistory();
            window.__chatHistoryLoaded = true;
        }
    });
    
    socket.on('identify', function(data) {
        console.log('User identified:', data);
    });
}

// Streaming response functions for ChatGPT-like experience
function handleStreamingResponse(chunk) {
    if (!currentStreamingMessage) {
        // Create new streaming message
        currentStreamingMessage = createStreamingMessage();
        streamingContent = '';
    }
    
    streamingContent += chunk;
    
    // Update the message content with typing effect
    updateStreamingMessage(currentStreamingMessage, streamingContent);
    
    // Clear any existing timeout
    if (streamingTimeout) {
        clearTimeout(streamingTimeout);
    }
    
    // Set timeout to show typing indicator if no more chunks arrive
    streamingTimeout = setTimeout(() => {
        showTypingIndicator();
    }, 100);
}

function createStreamingMessage() {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return null;
    
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot-message streaming-message';
    messageDiv.innerHTML = `
        <div class="message-content">
            <div class="message-text">
                <span class="streaming-content"></span>
                <span class="typing-cursor">|</span>
            </div>
            <div class="message-time">${new Date().toLocaleTimeString()}</div>
        </div>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageDiv;
}

function updateStreamingMessage(messageElement, content) {
    if (!messageElement) return;
    
    const contentSpan = messageElement.querySelector('.streaming-content');
    if (contentSpan) {
        contentSpan.textContent = content;
    }
    
    // Auto-scroll to bottom
    const chatMessages = document.getElementById('chatMessages');
    if (chatMessages) {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
}

function completeStreamingResponse() {
    if (currentStreamingMessage) {
        // Remove typing cursor
        const cursor = currentStreamingMessage.querySelector('.typing-cursor');
        if (cursor) {
            cursor.style.display = 'none';
        }
        
        // Remove streaming class
        currentStreamingMessage.classList.remove('streaming-message');
        
        // Clear streaming variables
        currentStreamingMessage = null;
        streamingContent = '';
        
        if (streamingTimeout) {
            clearTimeout(streamingTimeout);
            streamingTimeout = null;
        }
    }
    
    hideTypingIndicator();
}

function showTypingIndicator() {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    // Remove existing typing indicator
    hideTypingIndicator();
    
    const typingDiv = document.createElement('div');
    typingDiv.id = 'typing-indicator';
    typingDiv.className = 'message bot-message typing-message';
    typingDiv.innerHTML = `
        <div class="message-content">
            <div class="message-text">
                <span class="typing-dots">
                    <span>.</span><span>.</span><span>.</span>
                </span>
            </div>
        </div>
    `;
    
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

// Connection error handling functions
function showConnectionError() {
    hideConnectionError(); // Remove existing error if any
    
    const errorDiv = document.createElement('div');
    errorDiv.id = 'connection-error';
    errorDiv.className = 'connection-error';
    errorDiv.innerHTML = `
        <div style="background: #ff6b6b; color: white; padding: 10px; text-align: center; position: fixed; top: 0; left: 0; right: 0; z-index: 9999;">
            🔌 Connection lost. Attempting to reconnect...
            <button onclick="location.reload()" style="margin-left: 10px; padding: 5px 10px; background: white; color: #ff6b6b; border: none; border-radius: 3px; cursor: pointer;">Refresh Now</button>
        </div>
    `;
    document.body.insertBefore(errorDiv, document.body.firstChild);
}

function showMaxReconnectError() {
    hideConnectionError();
    
    const errorDiv = document.createElement('div');
    errorDiv.id = 'connection-error';
    errorDiv.className = 'connection-error';
    errorDiv.innerHTML = `
        <div style="background: #e74c3c; color: white; padding: 15px; text-align: center; position: fixed; top: 0; left: 0; right: 0; z-index: 9999;">
            ❌ Connection failed after multiple attempts. Please refresh the page.
            <button onclick="location.reload()" style="margin-left: 10px; padding: 8px 15px; background: white; color: #e74c3c; border: none; border-radius: 3px; cursor: pointer; font-weight: bold;">Refresh Page</button>
        </div>
    `;
    document.body.insertBefore(errorDiv, document.body.firstChild);
}

function hideConnectionError() {
    const existingError = document.getElementById('connection-error');
    if (existingError) {
        existingError.remove();
    }
}

// Heartbeat mechanism
function startHeartbeat() {
    setInterval(() => {
        if (socket && socket.connected) {
            socket.emit('ping');
        }
    }, 30000); // Send ping every 30 seconds
}

function setupEventListeners() {
    // Modal events
    const modal = document.getElementById('authModal');
    const closeBtn = document.querySelector('.close');
    
    closeBtn.onclick = function() {
        modal.style.display = "none";
    }
    
    // Modal close handler moved to consolidated handler
    
    // Form submissions
    document.getElementById('loginFormElement').addEventListener('submit', handleLogin);
    document.getElementById('registerFormElement').addEventListener('submit', handleRegister);
    document.getElementById('newFaqForm').addEventListener('submit', handleAddFAQ);
    
    // Chat input
    document.getElementById('userInput').addEventListener('keydown', function(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            sendMessage();
        }
        // Persist draft
        try { localStorage.setItem('chat_draft', document.getElementById('userInput').value); } catch(_) {}
    });

    
    // Socket events (duplicate removed - handled in connectSocket function)
}

// --- Keyboard shortcuts ---
document.addEventListener('keydown', function(e){
    const inInput = document.activeElement && (document.activeElement.tagName === 'INPUT' || document.activeElement.tagName === 'TEXTAREA');
    // Ctrl/Cmd+F -> focus chat search
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'f') {
        const el = document.getElementById('chatSearch'); if (el){ e.preventDefault(); el.focus(); el.select(); }
    }
    // Ctrl/Cmd+Enter -> send message
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        const input = document.getElementById('userInput'); if (input && (inInput || document.activeElement === input)) { e.preventDefault(); sendMessage(); }
    }
    // (Export shortcuts removed)
    // Esc -> hide selection widget and saved panel
    if (e.key === 'Escape') { hideSelectionWidget(); const sp = document.getElementById('savedPanel'); if (sp) sp.style.display = 'none'; }
});

// Authentication functions
function showAuthModal() {
    document.getElementById('authModal').style.display = "block";
    showLogin();
}

function showLogin() {
    document.getElementById('loginForm').style.display = "block";
    document.getElementById('registerForm').style.display = "none";
}

function showRegister() {
    document.getElementById('loginForm').style.display = "none";
    document.getElementById('registerForm').style.display = "block";
}

async function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const response = await fetch(`${API_BASE}/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, password }),
            credentials: 'include'
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Fetch current user info to ensure role is correct
            const me = await fetch(`${API_BASE}/me`, { credentials: 'include' }).then(r => r.json());
            currentUser = me;
            if (socket && currentUser?.id) socket.emit('identify', { user_id: currentUser.id });
            updateUIAfterLogin();
            document.getElementById('authModal').style.display = "none";
            showNotification('Login successful!', 'success');
        } else {
            showNotification(data.message || 'Login failed. Please try again.', 'error');
        }
    } catch (error) {
        console.error('Login error:', error);
        showNotification('Login failed. Please try again.', 'error');
    }
}

async function handleRegister(e) {
    e.preventDefault();
    
    const username = document.getElementById('regUsername').value;
    const email = document.getElementById('regEmail').value;
    const password = document.getElementById('regPassword').value;
    const role = 'student';
    
    try {
        const response = await fetch(`${API_BASE}/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, email, password, role }),
            credentials: 'include'
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('Registration successful! Please login.', 'success');
            showLogin();
        } else {
            showNotification(data.message || 'Registration failed', 'error');
        }
    } catch (error) {
        console.error('Registration error:', error);
        showNotification('Registration failed. Please try again.', 'error');
    }
}

async function logout() {
    try {
        await fetch(`${API_BASE}/logout`, {
            method: 'GET',
            credentials: 'include'
        });
        
        currentUser = null;
        updateUIAfterLogout();
        showNotification('Logged out successfully', 'success');
    } catch (error) {
        console.error('Logout error:', error);
    }
}

async function checkAuthStatus() {
    try {
        const res = await fetch(`${API_BASE}/me`, { credentials: 'include' });
        if (res.ok) {
            const me = await res.json();
            currentUser = me;
            if (socket && currentUser?.id) socket.emit('identify', { user_id: currentUser.id });
            updateUIAfterLogin();
            loadNotificationCount(); // Load notification count after login
        }
    } catch (error) {
        console.log('User not authenticated');
    }
}

function updateUIAfterLogin() {
    document.getElementById('loginBtn').style.display = 'none';
    document.getElementById('userInfo').style.display = 'flex';
    document.getElementById('navTabs').style.display = 'flex';
    
    if (currentUser) {
        document.getElementById('username').textContent = currentUser.username || 'User';
        // Show admin features if user is admin
        if (currentUser.role === 'admin') {
            document.querySelectorAll('.admin-only').forEach(el => {
                el.style.display = 'block';
            });
            // Hide Student tab for admin
            document.querySelectorAll('.tab-btn').forEach(btn => {
                if (btn.textContent.includes('Student')) btn.style.display = 'none';
            });
            // Show Admin tab and dashboard
            showTab('admin');
            loadAdminCourses();
            loadAdminGrades();
            loadAdminAttendance();
            loadAdminDocuments();
            loadAdminEvents();
            loadAnalytics();
            loadEnquiries();
            loadEvents();
        } else {
            // Show Student tab for non-admins
            document.querySelectorAll('.tab-btn').forEach(btn => {
                if (btn.textContent.includes('Student')) btn.style.display = 'block';
            });
            showTab('student');
            loadStudentDashboard();
            loadEvents();
        }
        // Also ensure chat history is loaded after login restore
        if (!window.__chatHistoryLoaded) {
            loadChatHistory();
            window.__chatHistoryLoaded = true;
        }
    }
}

function updateUIAfterLogout() {
    document.getElementById('loginBtn').style.display = 'block';
    document.getElementById('userInfo').style.display = 'none';
    document.getElementById('navTabs').style.display = 'none';
    
    // Hide all tab contents
    document.querySelectorAll('.tab-content').forEach(el => {
        el.classList.remove('active');
    });
    
    // Hide admin features
    document.querySelectorAll('.admin-only').forEach(el => {
        el.style.display = 'none';
    });
}

// Tab navigation
function showTab(tabName) {
    // Hide all tab contents
    document.querySelectorAll('.tab-content').forEach(el => {
        el.classList.remove('active');
    });
    
    // Remove active class from all tab buttons
    document.querySelectorAll('.tab-btn').forEach(el => {
        el.classList.remove('active');
    });
    
    // Show selected tab content
    const tab = document.getElementById(tabName + 'Tab');
    if (tab) tab.classList.add('active');
    // Add active class to clicked tab button
    if (event && event.target) event.target.classList.add('active');
    // Load specific data for tabs
    if (tabName === 'faqs') {
        loadFAQs();
    } else if (tabName === 'admin' && currentUser && currentUser.role === 'admin') {
        loadAdminCourses();
        loadAdminGrades();
        loadAdminAttendance();
        loadAdminDocuments();
        loadAdminEvents();
        loadAnalytics();
        loadEnquiries();
        loadEvents();
    } else if (tabName === 'student') {
        loadStudentDashboard();
        loadEvents();
    }
}

// Strengthen loaders with credentials and console errors
async function loadFAQs() {
    const category = document.getElementById('faqCategory')?.value || 'all';
    const url = category === 'all' ? `${API_BASE}/faqs` : `${API_BASE}/faqs?category=${category}`;
    try {
        const response = await fetch(url, { credentials: 'include' });
        if (!response.ok) throw new Error('FAQ load failed');
        const faqs = await response.json();
        
        // Store all FAQs for search functionality
        if (category === 'all') {
            allFAQs = faqs;
            // Cache offline copy
            try { localStorage.setItem('faqs_cache_all', JSON.stringify({ ts: Date.now(), data: faqs })); } catch(_) {}
        }
        
        displayFAQs(faqs);
    } catch (error) {
        console.error('Error loading FAQs:', error);
        // Try offline cache
        try {
            const cached = JSON.parse(localStorage.getItem('faqs_cache_all') || 'null');
            if (cached && cached.data) {
                allFAQs = cached.data;
                displayFAQs(allFAQs);
                showNotification('Loaded FAQs from offline cache', 'warning');
                return;
            }
        } catch(_) {}
        const faqList = document.getElementById('faqList'); if (faqList) faqList.innerHTML = '<p class="empty-message">Failed to load FAQs</p>';
    }
}

async function loadAnalytics() {
    try {
        const response = await fetch(`${API_BASE}/analytics`, { credentials: 'include' });
        if (response.ok) { const data = await response.json(); displayAnalytics(data); }
        else { console.warn('Analytics not authorized'); }
    } catch (error) { console.error('Error loading analytics:', error); }
    // Load advanced analytics
    try {
        const qa = await fetch(`${API_BASE}/analytics/qa-insights`, { credentials:'include' });
        if (qa.ok) {
            const data = await qa.json();
            const list = document.getElementById('qaInsights');
            if (list) {
                list.innerHTML = (data.top_unanswered || []).map(it => `<li>${it.question} <small>(${it.count})</small></li>`).join('') || '<li>No pending topics</li>';
            }
        }
    } catch(_) {}
    try {
        const tr = await fetch(`${API_BASE}/analytics/traffic24h`, { credentials:'include' });
        if (tr.ok) {
            const points = await tr.json();
            renderTrafficChart(points);
        }
    } catch(_) {}
}

async function loadEnquiries() {
    try {
        const response = await fetch(`${API_BASE}/enquiries`, { credentials: 'include' });
        if (response.ok) { const enquiries = await response.json(); displayEnquiries(enquiries); }
        else { console.warn('Enquiries not authorized'); }
    } catch (error) { console.error('Error loading enquiries:', error); }
}

async function loadEvents() {
    try {
        const res = await fetch(`${API_BASE}/events`, { credentials: 'include' });
        if (!res.ok) throw new Error('Events load failed');
        const events = await res.json();
        const list = document.getElementById('eventsList');
        if (list) list.innerHTML = events.length ? events.map(e => {
            const start = e.start_time;
            const end = e.end_time;
            const title = encodeURIComponent(e.title);
            const details = encodeURIComponent(e.description || '');
            const location = encodeURIComponent(e.location || 'KLE Institute of Technology, Hubballi');
            const dates = `${start.replace(/[-:]/g,'').replace(' ','T')}/${(end||start).replace(/[-:]/g,'').replace(' ','T')}`;
            const gcal = `https://www.google.com/calendar/render?action=TEMPLATE&text=${title}&dates=${dates}&location=${location}&details=${details}`;
            const icsHref = createICSDataUrl(e);
            return `<div class="event-item"><b>${e.title}</b><br>${e.description || ''}<br><small>${start}${end ? ' - ' + end : ''}${e.location ? ' @ ' + e.location : ''}</small><br><a href="${gcal}" target="_blank" class="chat-link">Add to Google Calendar</a> | <a href="${icsHref}" download="${(e.title || 'event').replace(/[^a-z0-9\-_]+/gi,'_')}.ics" class="chat-link">Download .ics</a></div>`;
        }).join('') : '<p class="empty-message">No events</p>';
        const adminTable = document.getElementById('eventsAdminTable');
        if (adminTable) {
            const table = document.createElement('table');
            table.className = 'admin-table';
            table.innerHTML = `
                <thead><tr><th>Title</th><th>Start</th><th>End</th><th>Location</th></tr></thead>
                <tbody>
                    ${events.map(e => `<tr><td>${e.title}</td><td>${e.start_time}</td><td>${e.end_time || ''}</td><td>${e.location || ''}</td></tr>`).join('')}
                </tbody>
            `;
            adminTable.innerHTML = '';
            adminTable.appendChild(table);
        }
    } catch (e) { console.error('Error loading events:', e); }
}

// Generate a simple ICS file as a data URI for an event
function createICSDataUrl(event) {
    try {
        const dtStart = (event.start_time || '').replace(/[-:]/g, '').replace(' ', 'T');
        const dtEnd = (event.end_time || event.start_time || '').replace(/[-:]/g, '').replace(' ', 'T');
        const uid = `${Date.now()}-${Math.random().toString(36).slice(2)}@kleit-chatbot`;
        const summary = (event.title || 'Event').replace(/[\n\r]/g, ' ');
        const description = (event.description || '').replace(/[\n\r]/g, ' ');
        const location = (event.location || 'KLE Institute of Technology, Hubballi').replace(/[\n\r]/g, ' ');
        const ics = [
            'BEGIN:VCALENDAR',
            'VERSION:2.0',
            'PRODID:-//KLEIT Chatbot//EN',
            'CALSCALE:GREGORIAN',
            'METHOD:PUBLISH',
            'BEGIN:VEVENT',
            `UID:${uid}`,
            `DTSTAMP:${new Date().toISOString().replace(/[-:]/g,'').replace(/\..+/, '').replace('T','T')}Z`,
            dtStart ? `DTSTART:${dtStart}` : '',
            dtEnd ? `DTEND:${dtEnd}` : '',
            `SUMMARY:${escapeICSText(summary)}`,
            `DESCRIPTION:${escapeICSText(description)}`,
            `LOCATION:${escapeICSText(location)}`,
            'END:VEVENT',
            'END:VCALENDAR'
        ].filter(Boolean).join('\r\n');
        return 'data:text/calendar;charset=utf-8,' + encodeURIComponent(ics);
    } catch (_) {
        return '#';
    }
}

function escapeICSText(text) {
    return String(text)
        .replace(/\\/g, '\\\\')
        .replace(/\n/g, '\\n')
        .replace(/[,;]/g, m => `\\${m}`);
}

// (AI Counselor Booking removed)
/* async function loadCounselorSlots(){
    const type = document.getElementById('counselorType')?.value || 'academic';
    const el = document.getElementById('counselorSlots');
    if (!el) return;
    el.innerHTML = '<div class="loading-spinner"></div>';
    try {
        const now = new Date();
        const slots = [];
        for (let d=0; d<5; d++) {
            const day = new Date(now.getFullYear(), now.getMonth(), now.getDate()+d, 10, 0, 0);
            for (let i=0; i<4; i++) {
                const start = new Date(day.getTime() + i*60*60*1000);
                const end = new Date(start.getTime() + 45*60*1000);
                slots.push({ id: `${type}-${d}-${i}`, type, start: start.toISOString().slice(0,16).replace('T',' '), end: end.toISOString().slice(0,16).replace('T',' '), counselor: type.toUpperCase()+'-BOT' });
            }
        }
        renderCounselorSlots(slots);
    } catch(_) {
        el.innerHTML = '<p class="empty-message">Failed to load slots</p>';
    }
}

function renderCounselorSlots(slots){
    const el = document.getElementById('counselorSlots');
    if (!el) return;
    if (!slots.length) { el.innerHTML = '<p class="empty-message">No slots</p>'; return; }
    el.innerHTML = slots.map(s => {
        const start = s.start; const end = s.end;
        const icsHref = createICSDataUrl({ title: `${s.type} counseling`, description: `Counselor: ${s.counselor}`, start_time: start, end_time: end, location: 'Online' });
        const gcal = (function(){
            const title = encodeURIComponent(`${s.type} counseling`);
            const details = encodeURIComponent(`Counselor: ${s.counselor}`);
            const dates = `${start.replace(/[-:]/g,'').replace(' ','T')}/${end.replace(/[-:]/g,'').replace(' ','T')}`;
            const location = encodeURIComponent('Online');
            return `https://www.google.com/calendar/render?action=TEMPLATE&text=${title}&dates=${dates}&location=${location}&details=${details}`;
        })();
        return `<div class="event-item"><b>${s.counselor}</b> • ${s.type}<br><small>${start} - ${end}</small><br>
            <button class=\"admin-btn\" onclick=\"bookSlot('${s.id}')\">Book</button>
            <a class=\"chat-link\" href=\"${gcal}\" target=\"_blank\">Google</a> | <a class=\"chat-link\" href=\"${icsHref}\" download=\"counselor_${s.id}.ics\">.ics</a>
        </div>`;
    }).join('');
}

function loadMyBookings(){
    const el = document.getElementById('myBookings'); if (!el) return;
    try {
        const list = JSON.parse(localStorage.getItem('my_bookings') || '[]');
        if (!list.length) { el.innerHTML = '<p class="empty-message">No bookings</p>'; return; }
        el.innerHTML = list.map(b => {
            const icsHref = createICSDataUrl({ title: `${b.type} counseling`, description: `Counselor: ${b.counselor}`, start_time: b.start, end_time: b.end, location: 'Online' });
            const title = encodeURIComponent(`${b.type} counseling`);
            const details = encodeURIComponent(`Counselor: ${b.counselor}`);
            const dates = `${b.start.replace(/[-:]/g,'').replace(' ','T')}/${b.end.replace(/[-:]/g,'').replace(' ','T')}`;
            const location = encodeURIComponent('Online');
            const gcal = `https://www.google.com/calendar/render?action=TEMPLATE&text=${title}&dates=${dates}&location=${location}&details=${details}`;
            return `<div class=\"event-item\"><b>${b.counselor}</b> • ${b.type}<br><small>${b.start} - ${b.end}</small><br>
                <button class=\"admin-btn admin-btn-danger\" onclick=\"cancelBooking('${b.id}')\">Cancel</button>
                <a class=\"chat-link\" href=\"${gcal}\" target=\"_blank\">Google</a> | <a class=\"chat-link\" href=\"${icsHref}\" download=\"booking_${b.id}.ics\">.ics</a>
            </div>`;
        }).join('');
    } catch(_) { el.innerHTML = '<p class="empty-message">Failed to load bookings</p>'; }
}

function bookSlot(slotId){
    try {
        const type = document.getElementById('counselorType')?.value || 'academic';
        const now = new Date();
        const parts = slotId.split('-');
        const d = parseInt(parts[1],10); const i = parseInt(parts[2],10);
        const day = new Date(now.getFullYear(), now.getMonth(), now.getDate()+d, 10, 0, 0);
        const start = new Date(day.getTime() + i*60*60*1000);
        const end = new Date(start.getTime() + 45*60*1000);
        const booking = { id: `b-${slotId}-${Date.now()}`, type, start: start.toISOString().slice(0,16).replace('T',' '), end: end.toISOString().slice(0,16).replace('T',' '), counselor: `${type.toUpperCase()}-BOT` };
        const list = JSON.parse(localStorage.getItem('my_bookings') || '[]');
        list.unshift(booking);
        localStorage.setItem('my_bookings', JSON.stringify(list.slice(0,50)));
        showNotification('Slot booked', 'success');
        loadMyBookings();
    } catch(_) { showNotification('Booking failed', 'error'); }
}

function cancelBooking(id){
    try {
        const next = (JSON.parse(localStorage.getItem('my_bookings') || '[]') || []).filter(b => b.id !== id);
        localStorage.setItem('my_bookings', JSON.stringify(next));
        showNotification('Booking cancelled', 'success');
        loadMyBookings();
    } catch(_) { showNotification('Cancel failed', 'error'); }
} */

// Chat functions
function sendMessage() {
    const input = document.getElementById('userInput');
    const msg = input.value.trim();
    
    if (!msg) return;
    
    appendMessage('You', msg);
    const lang = localStorage.getItem('voiceLang') || (document.body.getAttribute('data-theme') && 'en-IN') || 'en-IN';
    
    // Determine user type based on current tab
    let userType = 'student'; // default
    const activeTab = document.querySelector('.tab-btn.active');
    if (activeTab) {
        const tabText = activeTab.textContent.toLowerCase();
        if (tabText.includes('admin')) {
            userType = 'admin';
        } else if (tabText.includes('faculty')) {
            userType = 'faculty';
        }
    }
    
    socket.emit('user_message', { message: msg, lang, user_type: userType });
    input.value = '';
}

// Load recent chat history
async function loadChatHistory() {
    try {
        const res = await fetch(`${API_BASE}/chat/history?limit=30`, { credentials: 'include' });
        if (!res.ok) return;
        const rows = await res.json();
        const messages = document.getElementById('messages');
        if (!messages) return;
        messages.innerHTML = '';
        rows.forEach(row => {
            const isBot = !!row.is_bot;
            appendMessage(isBot ? 'bot' : 'You', row.message);
        });
    } catch (e) {
        console.warn('Failed to load chat history');
    }
}

function appendMessage(sender, text) {
    const messages = document.getElementById('messages');
    const msgDiv = document.createElement('div');
    msgDiv.className = sender === 'You' ? 'user-msg' : 'bot-msg';
    
    if (sender === 'You') {
        // User message - display immediately
        msgDiv.innerHTML = text;
    messages.appendChild(msgDiv);
        addChatToolbar(msgDiv);
    messages.scrollTop = messages.scrollHeight;
    } else {
        // Bot message - show typing animation (reduced delay)
        msgDiv.innerHTML = '<div class="typing-indicator"><span></span><span></span><span></span></div>';
        messages.appendChild(msgDiv);
        messages.scrollTop = messages.scrollHeight;
        
        // Convert URLs to clickable links (exclude trailing parentheses)
        const textWithLinks = text.replace(
            /(https?:\/\/[^\s)]+)/g,
            '<a href="$1" target="_blank" class="chat-link">$1</a>'
        );
        // Render minimal Markdown (bold, italic, inline code, lists)
        const markdownHtml = renderMarkdown(textWithLinks);
        
        // Simulate typing effect with minimal delay
        setTimeout(() => {
            typeMessage(msgDiv, markdownHtml, () => {
                addChatToolbar(msgDiv);
                addSuggestionChips(msgDiv, suggestFollowUps(text));
            });
        }, 100); // Further reduced to 100ms for faster response
    }
}

function typeMessage(element, text, onDone) {
    const words = text.split(' ');
    let currentText = '';
    let wordIndex = 0;
    
    const typeInterval = setInterval(() => {
        if (wordIndex < words.length) {
            currentText += words[wordIndex] + ' ';
            element.innerHTML = currentText;
            element.scrollIntoView({ behavior: 'smooth' });
            wordIndex++;
        } else {
            clearInterval(typeInterval);
            if (typeof onDone === 'function') onDone();
        }
    }, 20); // Ultra-fast typing speed (reduced from 30ms to 20ms)
}

// Adds timestamp and copy button under a message bubble
function addChatToolbar(messageEl) {
    try {
        const toolbar = document.createElement('div');
        toolbar.className = 'chat-toolbar';
        // Ensure left-aligned time and right-aligned actions
        try { toolbar.style.display = 'flex'; toolbar.style.justifyContent = 'space-between'; toolbar.style.alignItems = 'center'; } catch(_) {}
        const ts = new Date();
        const timeText = ts.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        const left = document.createElement('span');
        left.className = 'chat-time';
        left.textContent = timeText;
        const copyBtn = document.createElement('button');
        copyBtn.className = 'copy-btn';
        copyBtn.type = 'button';
        copyBtn.innerHTML = '<i class="fas fa-copy"></i> Copy';
        copyBtn.onclick = async () => {
            const txt = messageEl.innerText || '';
            try { await navigator.clipboard.writeText(txt.trim()); showNotification('Copied to clipboard', 'success'); } catch (_) { showNotification('Copy failed', 'error'); }
        };
        // Optional share for bot messages
        let shareBtn = null;
        let imageBtn = null;
        let saveBtn = null;
        if (messageEl && messageEl.classList.contains('bot-msg')) {
            shareBtn = document.createElement('button');
            shareBtn.className = 'copy-btn';
            shareBtn.type = 'button';
            shareBtn.style.marginLeft = '6px';
            shareBtn.innerHTML = 'Share';
            shareBtn.onclick = () => {
                try {
                    const clone = messageEl.cloneNode(true);
                    clone.querySelectorAll('.chat-toolbar, .suggestion-chips').forEach(el => el.remove());
                    const text = (clone.textContent || '').trim();
                    shareText(text);
                } catch(_) { /* no-op */ }
            };
            // Add Task from bot message (date auto-detect)
            const taskBtn = document.createElement('button');
            taskBtn.className = 'copy-btn';
            taskBtn.type = 'button';
            taskBtn.style.marginLeft = '6px';
            taskBtn.innerHTML = '<i class="fas fa-clipboard-check"></i> Task';
            taskBtn.onclick = () => {
                try {
                    const clone = messageEl.cloneNode(true);
                    clone.querySelectorAll('.chat-toolbar, .suggestion-chips').forEach(el => el.remove());
                    const text = (clone.textContent || '').trim();
                    const due = (text.match(/\b(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2})\b/)||[])[1] || '';
                    addTask(text.slice(0, 80) + (text.length>80?'...':''), due.replace(' ', 'T'));
                } catch(_) {}
            };
            imageBtn = document.createElement('button');
            imageBtn.className = 'copy-btn';
            imageBtn.type = 'button';
            imageBtn.style.marginLeft = '6px';
            imageBtn.innerHTML = '<i class="fas fa-image"></i> Image';
            imageBtn.onclick = () => {
                try {
                    const clone = messageEl.cloneNode(true);
                    clone.querySelectorAll('.chat-toolbar, .suggestion-chips').forEach(el => el.remove());
                    const text = (clone.textContent || '').trim();
                    exportMessageAsImage(text);
                } catch(_) { /* no-op */ }
            };
        }
        // Save button for both user and bot
        saveBtn = document.createElement('button');
        saveBtn.className = 'copy-btn';
        saveBtn.type = 'button';
        saveBtn.style.marginLeft = '6px';
        saveBtn.innerHTML = '<i class="fas fa-bookmark"></i> Save';
        saveBtn.onclick = () => {
            try {
                const role = messageEl.classList.contains('user-msg') ? 'You' : 'Bot';
                const clone = messageEl.cloneNode(true);
                clone.querySelectorAll('.chat-toolbar, .suggestion-chips').forEach(el => el.remove());
                const text = (clone.textContent || '').trim();
                saveMessageBookmark({ role, text });
                showNotification('Saved to bookmarks', 'success');
            } catch(_) { showNotification('Save failed', 'error'); }
        };
        const actions = document.createElement('div');
        actions.className = 'chat-toolbar-actions';
        actions.appendChild(copyBtn);
        if (shareBtn) actions.appendChild(shareBtn);
        if (taskBtn) actions.appendChild(taskBtn);
        if (imageBtn) actions.appendChild(imageBtn);
        if (saveBtn) actions.appendChild(saveBtn);
        toolbar.appendChild(left);
        toolbar.appendChild(actions);
        messageEl.appendChild(toolbar);
    } catch (_) { /* no-op */ }
}

// Enhance chat UI: quick prompts and scroll-to-bottom button
function initChatUXEnhancements() {
    // Quick prompts
    const input = document.getElementById('userInput');
    if (input && !document.getElementById('quickPrompts')) {
        const promptsWrap = document.createElement('div');
        promptsWrap.id = 'quickPrompts';
        promptsWrap.className = 'quick-prompts';
        const prompts = [
            'Admissions process',
            'Fees and scholarships',
            'Placements statistics',
            'Courses offered',
            'College location',
        ];
        prompts.forEach(label => {
            const chip = document.createElement('button');
            chip.type = 'button';
            chip.className = 'prompt-chip';
            chip.textContent = label;
            chip.onclick = () => { input.value = label; sendMessage(); };
            promptsWrap.appendChild(chip);
        });
        // Insert before input field's container if present
        const inputArea = input.parentElement || document.querySelector('.input-area') || document.body;
        inputArea.parentNode.insertBefore(promptsWrap, inputArea);
    }

    // Scroll-to-bottom button
    const messages = document.getElementById('messages');
    if (messages && !document.getElementById('scrollBottomBtn')) {
        const btn = document.createElement('button');
        btn.id = 'scrollBottomBtn';
        btn.className = 'scroll-bottom-btn hidden';
        btn.type = 'button';
        btn.innerHTML = '<i class="fas fa-arrow-down"></i>';
        btn.onclick = () => { messages.scrollTo({ top: messages.scrollHeight, behavior: 'smooth' }); };
        messages.parentNode.appendChild(btn);
        messages.addEventListener('scroll', () => {
            const nearBottom = messages.scrollHeight - messages.scrollTop - messages.clientHeight < 120;
            if (nearBottom) btn.classList.add('hidden'); else btn.classList.remove('hidden');
        });
    }

    // Voice controls (STT/TTS)
    const chatInput = document.getElementById('userInput');
    if (chatInput && !document.getElementById('voiceControls')) {
        const controls = document.createElement('div');
        controls.id = 'voiceControls';
        controls.style.display = 'flex';
        controls.style.gap = '8px';
        controls.style.margin = '6px 0';
        const recStartBtn = document.createElement('button');
        recStartBtn.type = 'button';
        recStartBtn.className = 'prompt-chip';
        recStartBtn.textContent = '🎙️ Start';
        const recStopBtn = document.createElement('button');
        recStopBtn.type = 'button';
        recStopBtn.className = 'prompt-chip';
        recStopBtn.textContent = '⏹️ Stop';
        const langSel = document.createElement('select');
        langSel.className = 'prompt-chip';
        langSel.style.padding = '6px 10px';
        langSel.title = 'Language';
        langSel.innerHTML = `
            <option value="en-IN">English</option>
            <option value="hi-IN">Hindi</option>
            <option value="kn-IN">Kannada</option>
        `;
        const playBtn = document.createElement('button');
        playBtn.type = 'button';
        playBtn.className = 'prompt-chip';
        playBtn.textContent = '🔊 Read last';
        controls.appendChild(langSel);
        controls.appendChild(recStartBtn);
        controls.appendChild(recStopBtn);
        controls.appendChild(playBtn);
        chatInput.parentElement.parentNode.insertBefore(controls, chatInput.parentElement.nextSibling);

        // STT
        let recognition;
        if (window.SpeechRecognition || window.webkitSpeechRecognition) {
            const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition = new SR();
            recognition.lang = localStorage.getItem('voiceLang') || 'en-IN';
            recognition.interimResults = true; // show partials
            recognition.continuous = false; // single utterance
            recognition.maxAlternatives = 1;
            const setRecordingState = (isRecording) => {
                if (isRecording) {
                    recStartBtn.disabled = true;
                    recStopBtn.disabled = false;
                } else {
                    recStartBtn.disabled = false;
                    recStopBtn.disabled = true;
                }
            };
            setRecordingState(false);
            recStartBtn.onclick = () => {
                try {
                    recognition.start();
                    setRecordingState(true);
                    showNotification('Listening... speak now', 'info');
                } catch (e) { showNotification('Microphone start failed', 'error'); }
            };
            recStopBtn.onclick = () => { try { recognition.stop(); setRecordingState(false); } catch (_) {} };
            recognition.onresult = (e) => {
                let finalText = '';
                for (let i = e.resultIndex; i < e.results.length; i++) {
                    const res = e.results[i];
                    if (res.isFinal) finalText += res[0].transcript;
                }
                if (finalText.trim().length > 0) {
                    chatInput.value = finalText.trim();
                    chatInput.focus();
                    sendMessage();
                }
            };
            recognition.onstart = () => { setRecordingState(true); };
            recognition.onaudioend = () => { /* audio captured */ }; 
            recognition.onend = () => { setRecordingState(false); };
            recognition.onnomatch = () => { showNotification('Didn\'t catch that. Try again.', 'error'); };
            recognition.onerror = (evt) => {
                setRecordingState(false);
                const err = evt && evt.error ? evt.error : 'unknown';
                if (err === 'not-allowed' || err === 'denied') {
                    showNotification('Microphone permission denied', 'error');
                } else if (err === 'no-speech') {
                    showNotification('No speech detected', 'error');
                } else {
                    showNotification('Speech recognition error', 'error');
                }
            };
        } else {
            recStartBtn.disabled = true;
            recStopBtn.disabled = true;
            recStartBtn.title = 'Speech recognition not supported';
            recStopBtn.title = 'Speech recognition not supported';
            langSel.onchange = () => {
                const v = langSel.value;
                localStorage.setItem('voiceLang', v);
                if (recognition) recognition.lang = v;
            };
            const saved = localStorage.getItem('voiceLang');
            if (saved) { langSel.value = saved; }
        }

        // TTS: read only the latest bot reply content (exclude toolbars/chips)
        playBtn.onclick = () => {
            try {
                const bots = document.querySelectorAll('.bot-msg');
                const lastBot = bots && bots.length ? bots[bots.length - 1] : null;
                if (!lastBot) { showNotification('No bot reply to read', 'error'); return; }
                const clone = lastBot.cloneNode(true);
                clone.querySelectorAll('.chat-toolbar, .suggestion-chips').forEach(el => el.remove());
                const text = (clone.textContent || '').trim();
                if (!text) { showNotification('No bot reply to read', 'error'); return; }
                const voiceLang = localStorage.getItem('voiceLang') || 'en-IN';
                speakText(text, { lang: voiceLang });
            } catch(_) { /* no-op */ }
        };
    }
}

// Share helper: prefers Web Share API, falls back to WhatsApp web
function shareText(text){
    const trimmed = (text || '').trim();
    if (!trimmed) { showNotification('Nothing to share', 'error'); return; }
    if (navigator.share) {
        navigator.share({ text: trimmed }).catch(()=>{
            const wa = `https://wa.me/?text=${encodeURIComponent(trimmed)}`;
            window.open(wa, '_blank');
        });
    } else {
        const wa = `https://wa.me/?text=${encodeURIComponent(trimmed)}`;
        window.open(wa, '_blank');
    }
}

function exportChatAsTxt(){
    try {
        const container = document.getElementById('messages');
        if (!container) return;
        const parts = [];
        container.querySelectorAll('.user-msg, .bot-msg').forEach(el => {
            const role = el.classList.contains('user-msg') ? 'You' : 'Bot';
            const clone = el.cloneNode(true);
            clone.querySelectorAll('.chat-toolbar, .suggestion-chips').forEach(n => n.remove());
            parts.push(`[${role}] ${ (clone.textContent || '').trim() }`);
        });
        const blob = new Blob([parts.join('\n\n')], { type: 'text/plain;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'chat_history.txt';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    } catch(_) { showNotification('Export failed', 'error'); }
}

// --- Notes Summarizer (client-side extractive) ---
function summarizeNotes(){
    const input = document.getElementById('notesInput');
    const out = document.getElementById('summaryOutput');
    const mode = document.getElementById('summaryLength')?.value || 'medium';
    if (!input || !out) return;
    const text = (input.value || '').replace(/\s+/g,' ').trim();
    if (!text) { showNotification('Paste some notes first', 'error'); return; }
    const sentences = text.split(/(?<=[.!?])\s+/).filter(s => s.trim().length > 0);
    if (!sentences.length) { out.innerHTML = '<p class="empty-message">No content detected.</p>'; return; }
    // Simple scoring: word frequency (stopword filtered)
    const stop = new Set(('i,me,my,myself,we,our,ours,ourselves,you,your,yours,yourself,yourselves,'+
        'he,him,his,himself,she,her,hers,herself,it,its,itself,they,them,their,theirs,themselves,'+
        'what,which,who,whom,this,that,these,those,am,is,are,was,were,be,been,being,have,has,had,'+
        'do,does,did,a,an,the,and,but,if,or,because,as,until,while,of,at,by,for,with,about,against,'+
        'between,into,through,during,before,after,above,below,to,from,up,down,in,out,on,off,over,under,'+
        'again,further,then,once,here,there,when,where,why,how,all,any,both,each,few,more,most,other,'+
        'some,such,no,nor,not,only,own,same,so,than,too,very,can,will,just,don,should,now').split(','));
    const freq = Object.create(null);
    const words = text.toLowerCase().match(/[a-zA-Z@#]+/g) || [];
    words.forEach(w => { if (!stop.has(w) && w.length > 2) freq[w] = (freq[w]||0)+1; });
    const scoreSentence = (s) => {
        const tokens = (s.toLowerCase().match(/[a-zA-Z@#]+/g) || []).filter(w => !stop.has(w));
        const sum = tokens.reduce((acc,w)=> acc + (freq[w]||0), 0);
        return sum / Math.max(1, tokens.length);
    };
    const scored = sentences.map((s,i)=> ({ i, s, sc: scoreSentence(s) }));
    const k = mode === 'short' ? Math.max(1, Math.round(sentences.length*0.15)) : mode === 'long' ? Math.max(1, Math.round(sentences.length*0.4)) : Math.max(1, Math.round(sentences.length*0.25));
    const top = scored.sort((a,b)=> b.sc - a.sc).slice(0, k).sort((a,b)=> a.i - b.i).map(x=> x.s.trim());
    out.innerHTML = '<div class="bot-msg">' + top.join(' ') + '</div>';
}

function notesPdfSelected(){
    const f = document.getElementById('notesPdf')?.files?.[0];
    if (!f) return;
    showNotification('PDF summarization will be enabled soon', 'info');
}

function exportChatAsPdf(){
    try {
        const container = document.getElementById('messages');
        if (!container) return;
        // Clone chat and strip toolbars/chips
        const clone = container.cloneNode(true);
        clone.querySelectorAll('.chat-toolbar, .suggestion-chips').forEach(el => el.remove());
        // Create printable wrapper
        const html = `<!doctype html><html><head><meta charset="utf-8"><title>Chat PDF</title>
            <style>
                body{ font-family: Arial, sans-serif; }
                .user-msg{ background:#e8f0fe; padding:8px 12px; border-radius:10px; margin:6px 0; }
                .bot-msg{ background:#f5f5f5; padding:8px 12px; border-radius:10px; margin:6px 0; }
            </style>
            </head><body>${clone.outerHTML}</body></html>`;
        const blob = new Blob([html], { type:'text/html' });
        const url = URL.createObjectURL(blob);
        const win = window.open(url);
        const tryPrint = () => { try { win.focus(); win.print(); } catch(_){ setTimeout(tryPrint, 300); } };
        setTimeout(tryPrint, 400);
    } catch(_) { showNotification('PDF export failed', 'error'); }
}

function clearChatUIOnly(){
    try {
        const el = document.getElementById('messages');
        if (el) el.innerHTML = '';
        showNotification('Chat cleared (local view)', 'success');
    } catch(_){}
}

// Render a simple image poster for a message (client-side canvas)
function exportMessageAsImage(text){
    const padding = 24;
    const maxWidth = 720;
    const lineHeight = 28;
    const title = 'KLEIT Chatbot';
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    ctx.font = 'bold 20px Arial';
    const titleWidth = ctx.measureText(title).width;
    ctx.font = '16px Arial';
    const words = String(text || '').split(/\s+/);
    const lines = [];
    let line = '';
    words.forEach(w => {
        const test = line ? line + ' ' + w : w;
        if (ctx.measureText(test).width > (maxWidth - padding*2)) { lines.push(line); line = w; } else { line = test; }
    });
    if (line) lines.push(line);
    const height = padding*2 + 40 + lines.length * lineHeight + 24;
    canvas.width = maxWidth;
    canvas.height = height;
    // Background
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0,0,canvas.width, canvas.height);
    // Header bar
    ctx.fillStyle = '#4facfe';
    ctx.fillRect(0,0,canvas.width, 48);
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 20px Arial';
    ctx.fillText(title, padding, 30);
    // Text
    ctx.fillStyle = '#222222';
    ctx.font = '16px Arial';
    lines.forEach((ln, i) => {
        ctx.fillText(ln, padding, 48 + padding + i * lineHeight);
    });
    // Footer
    ctx.fillStyle = '#666666';
    ctx.font = '12px Arial';
    const footer = new Date().toLocaleString();
    ctx.fillText(footer, padding, canvas.height - 12);
    // Download
    const url = canvas.toDataURL('image/png');
    const a = document.createElement('a');
    a.href = url;
    a.download = 'chat_message.png';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
}

// --- Saved messages panel ---
function saveMessageBookmark(item){
    try {
        const list = JSON.parse(localStorage.getItem('saved_messages') || '[]');
        const withId = { id: `${Date.now()}-${Math.random().toString(36).slice(2)}`, ts: Date.now(), ...item };
        list.unshift(withId);
        localStorage.setItem('saved_messages', JSON.stringify(list.slice(0,200)));
        renderSavedPanel();
    } catch(_) {}
}

function toggleSavedPanel(){
    let panel = document.getElementById('savedPanel');
    if (!panel) {
        panel = document.createElement('div');
        panel.id = 'savedPanel';
        panel.className = 'notification-dropdown';
        panel.style.position = 'fixed';
        panel.style.top = '120px';
        panel.style.right = '20px';
        panel.style.zIndex = '2147483647';
        panel.style.width = '400px';
        panel.style.maxHeight = '420px';
        panel.style.overflowY = 'auto';
        document.body.appendChild(panel);
    }
    if (panel.style.display === 'block') { panel.style.display = 'none'; return; }
    renderSavedPanel();
    panel.style.display = 'block';
}

function renderSavedPanel(){
    const panel = document.getElementById('savedPanel');
    if (!panel) return;
    const list = JSON.parse(localStorage.getItem('saved_messages') || '[]');
    if (!list.length) { panel.innerHTML = '<div style="padding:12px;">No saved messages</div>'; return; }
    panel.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; padding:8px 12px; border-bottom:1px solid #eee;">
            <b>Saved</b>
            <button class="copy-btn" onclick="document.getElementById('savedPanel').style.display='none'">Close</button>
        </div>
        <div>
            ${list.map(it => `
                <div class="notif-item" style="padding:10px 12px; border-bottom:1px solid #f0f0f0;">
                    <div><small>${new Date(it.ts).toLocaleString()} • ${it.role}</small></div>
                    <div style="white-space:pre-wrap; margin-top:4px;">${escapeHtml(it.text)}</div>
                    <div style="margin-top:6px; display:flex; gap:6px;">
                        <button class="copy-btn" onclick="(async()=>{ try{ await navigator.clipboard.writeText('${escapeJsStringForAttr(it.text)}'); showNotification('Copied','success'); }catch(_){ showNotification('Copy failed','error'); } })()">Copy</button>
                        <button class="copy-btn" onclick="(function(t){ shareText(t) })('${escapeJsStringForAttr(it.text)}')">Share</button>
                        <button class="copy-btn" onclick="(function(t){ exportMessageAsImage(t) })('${escapeJsStringForAttr(it.text)}')">Image</button>
                        <button class="copy-btn" onclick="deleteSaved('${it.id}')">Delete</button>
                    </div>
                </div>
            `).join('')}
        </div>
    `;
}

function deleteSaved(id){
    try {
        const list = JSON.parse(localStorage.getItem('saved_messages') || '[]');
        const next = list.filter(it => it.id !== id);
        localStorage.setItem('saved_messages', JSON.stringify(next));
        renderSavedPanel();
    } catch(_) {}
}

// --- Chat search highlight ---
function highlightChat(query){
    const messages = document.getElementById('messages');
    if (!messages) return;
    // Remove old highlights
    messages.querySelectorAll('mark.chat-hit').forEach(m => {
        const parent = m.parentNode; if (!parent) return;
        parent.replaceChild(document.createTextNode(m.textContent || ''), m);
        parent.normalize();
    });
    if (!query) return;
    const walker = document.createTreeWalker(messages, NodeFilter.SHOW_TEXT, null);
    const re = new RegExp(query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
    const toWrap = [];
    while (walker.nextNode()) {
        const node = walker.currentNode;
        if (!node.nodeValue || !node.nodeValue.trim()) continue;
        if (!node.parentElement || node.parentElement.closest('.chat-toolbar') || node.parentElement.closest('.suggestion-chips')) continue;
        if (re.test(node.nodeValue)) toWrap.push(node);
    }
    toWrap.forEach(node => {
        const frag = document.createDocumentFragment();
        const parts = (node.nodeValue || '').split(re);
        let match;
        let lastIndex = 0;
        node.nodeValue.replace(re, (m, offset) => {
            frag.appendChild(document.createTextNode(node.nodeValue.slice(lastIndex, offset)));
            const mark = document.createElement('mark');
            mark.className = 'chat-hit';
            mark.style.background = '#fff176';
            mark.style.padding = '0 2px';
            mark.textContent = m;
            frag.appendChild(mark);
            lastIndex = offset + m.length;
            return m;
        });
        frag.appendChild(document.createTextNode(node.nodeValue.slice(lastIndex)));
        node.parentNode.replaceChild(frag, node);
    });
}

function debounce(fn, wait){
    let t; return (...args) => { clearTimeout(t); t = setTimeout(() => fn.apply(null, args), wait); };
}

// --- Tasks & Deadlines ---
function readTasks(){
    try { return JSON.parse(localStorage.getItem('tasks') || '[]'); } catch(_) { return []; }
}
function writeTasks(tasks){
    try { localStorage.setItem('tasks', JSON.stringify(tasks)); } catch(_) {}
}
function renderTasks(){
    const el = document.getElementById('tasksList'); if (!el) return;
    const tasks = readTasks();
    if (!tasks.length){ el.innerHTML = '<p class="empty-message">No tasks yet</p>'; return; }
    el.innerHTML = tasks.map(t => {
        const due = t.due ? new Date(t.due).toLocaleString() : 'No due date';
        const ics = createICSDataUrl({ title: t.title, description: 'Task from KLEIT Chatbot', start_time: (t.due || '').replace('T',' '), end_time: (t.due || '').replace('T',' ') });
        return `<div class=\"event-item\">
            <input type=\"checkbox\" ${t.done ? 'checked' : ''} onclick=\"toggleTaskDone('${t.id}')\"> 
            <b ${t.done ? 'style="text-decoration: line-through; opacity:0.7;"' : ''}>${escapeHtml(t.title)}</b>
            <br><small>Due: ${due}</small>
            <br>
            <a class=\"chat-link\" href=\"${ics}\" download=\"task_${t.id}.ics\">.ics</a>
            <button class=\"admin-btn admin-btn-danger\" style=\"margin-left:6px;\" onclick=\"deleteTask('${t.id}')\">Delete</button>
        </div>`;
    }).join('');
}
function addTask(title, due){
    const tasks = readTasks();
    tasks.unshift({ id: `${Date.now()}-${Math.random().toString(36).slice(2)}`, title: title.trim(), due: due || '', done: false });
    writeTasks(tasks); renderTasks(); showNotification('Task added', 'success');
}
function addTaskFromUI(){
    const t = document.getElementById('taskTitle'); const d = document.getElementById('taskDue');
    if (!t || !t.value.trim()) { showNotification('Enter task title', 'error'); return; }
    addTask(t.value, d && d.value ? d.value : '');
    t.value=''; if (d) d.value='';
}
function toggleTaskDone(id){
    const tasks = readTasks().map(x => x.id === id ? { ...x, done: !x.done } : x);
    writeTasks(tasks); renderTasks();
}
function deleteTask(id){
    const tasks = readTasks().filter(x => x.id !== id);
    writeTasks(tasks); renderTasks(); showNotification('Task deleted', 'success');
}


// --- Selection TTS widget ---
document.addEventListener('mouseup', () => {
    try {
        const sel = window.getSelection();
        const text = sel ? (sel.toString() || '').trim() : '';
        if (!text) { hideSelectionWidget(); return; }
        const rect = sel.getRangeAt(0).getBoundingClientRect();
        showSelectionWidget(rect, text);
    } catch(_) { hideSelectionWidget(); }
});

function showSelectionWidget(rect, text){
    let w = document.getElementById('selectionWidget');
    if (!w) {
        w = document.createElement('div');
        w.id = 'selectionWidget';
        w.style.position = 'fixed';
        w.style.zIndex = '2147483647';
        w.style.background = '#fff';
        w.style.border = '1px solid #ddd';
        w.style.borderRadius = '8px';
        w.style.boxShadow = '0 6px 20px rgba(0,0,0,0.12)';
        w.style.padding = '6px';
        w.style.display = 'flex';
        w.style.gap = '6px';
        const readBtn = document.createElement('button');
        readBtn.className = 'copy-btn';
        readBtn.textContent = 'Read';
        readBtn.onclick = () => { 
            try { 
                speakText(text, { lang: localStorage.getItem('voiceLang') || 'en-IN' }); 
            } catch(_){} 
        };
        const copyBtn = document.createElement('button');
        copyBtn.className = 'copy-btn';
        copyBtn.textContent = 'Copy';
        copyBtn.onclick = async () => { try { await navigator.clipboard.writeText(text); showNotification('Copied','success'); } catch(_) { showNotification('Copy failed','error'); } };
        const shareBtn = document.createElement('button');
        shareBtn.className = 'copy-btn';
        shareBtn.textContent = 'Share';
        shareBtn.onclick = () => shareText(text);
        w.appendChild(readBtn);
        w.appendChild(copyBtn);
        w.appendChild(shareBtn);
        document.body.appendChild(w);
    }
    w.style.top = `${Math.max(10, rect.top - 40)}px`;
    w.style.left = `${Math.min(window.innerWidth - 220, Math.max(10, rect.left))}px`;
    w.style.display = 'flex';
}

function hideSelectionWidget(){
    const w = document.getElementById('selectionWidget');
    if (w) w.style.display = 'none';
}

function escapeHtml(s){
    return String(s).replace(/[&<>"]+/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}
function escapeJsStringForAttr(s){
    return String(s).replace(/[\\'\n\r]+/g, m => {
        if (m === "\\") return "\\\\";
        if (m === "'") return "\\'";
        return ' ';
    });
}

// TTS Pronunciation Fix Function
function fixTTSPronunciation(text) {
    if (!text) return text;
    
    // Create a map of common mispronunciations and their fixes
    const pronunciationMap = {
        // KLEIT - spell out the acronym
        'KLEIT': 'K L E I T',
        'kleit': 'K L E I T',
        'KLE IT': 'K L E I T',
        'KLE Institute': 'K L E Institute',
        
        // Technical terms and acronyms
        'CSE': 'C S E',
        'ECE': 'E C E', 
        'EEE': 'E E E',
        'MCA': 'M C A',
        'VTU': 'V T U',
        'NBA': 'N B A',
        'NAAC': 'N A A C',
        'COMEDK': 'COMEDK',
        'KCET': 'K C E T',
        
        // Common mispronunciations
        'Hubballi': 'Hubballi',
        'Hubli': 'Hubli',
        'Dr.': 'Doctor',
        'Prof.': 'Professor',
        'Mrs.': 'Missus',
        'Mr.': 'Mister',
        
        // URLs and technical terms
        'https://': 'https colon slash slash',
        'www.': 'www dot',
        '.ac.in': 'dot ac dot in',
        '.com': 'dot com',
        '.org': 'dot org'
    };
    
    let fixedText = text;
    
    // Apply pronunciation fixes
    Object.keys(pronunciationMap).forEach(key => {
        const regex = new RegExp(`\\b${key.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`, 'gi');
        fixedText = fixedText.replace(regex, pronunciationMap[key]);
    });
    
    return fixedText;
}

// Enhanced TTS function with pronunciation fixes
function speakText(text, options = {}) {
    try {
        const fixedText = fixTTSPronunciation(text);
        const utter = new SpeechSynthesisUtterance(fixedText);
        const voiceLang = options.lang || localStorage.getItem('voiceLang') || 'en-IN';
        utter.lang = voiceLang;
        
        // Set additional TTS options
        utter.rate = options.rate || 0.9;  // Slightly slower for better clarity
        utter.pitch = options.pitch || 1.0;
        utter.volume = options.volume || 1.0;
        
        speechSynthesis.speak(utter);
        return true;
    } catch (error) {
        console.error('TTS Error:', error);
        return false;
    }
}

// Minimal Markdown renderer for chat
function renderMarkdown(inputHtml) {
    let html = inputHtml;
    // Inline code `code`
    html = html.replace(/`([^`]+)`/g, '<code class="inline-code">$1</code>');
    // Bold **text**
    html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    // Italic *text*
    html = html.replace(/(?:^|\s)\*([^*]+)\*/g, m => m.replace('*', '<em>').replace(/\*$/, '</em>'));
    // Simple lists: lines starting with - or *
    if (/^(\s*[-*]\s+.+)/m.test(html)) {
        const lines = html.split(/\n/);
        let out = [];
        let inList = false;
        lines.forEach(line => {
            if (/^\s*[-*]\s+/.test(line)) {
                if (!inList) { out.push('<ul class="chat-list">'); inList = true; }
                out.push('<li>' + line.replace(/^\s*[-*]\s+/, '') + '</li>');
            } else {
                if (inList) { out.push('</ul>'); inList = false; }
                out.push(line);
            }
        });
        if (inList) out.push('</ul>');
        html = out.join('\n');
    }
    return html;
}

// Suggest follow-up prompts based on the last bot text
function suggestFollowUps(botText) {
    const defaults = ['Admissions requirements', 'Fee structure', 'Placements stats'];
    const t = botText.toLowerCase();
    if (t.includes('admission')) return ['Eligibility', 'Application deadlines', 'Documents needed'];
    if (t.includes('fee') || t.includes('scholar')) return ['Tuition breakdown', 'Payment modes', 'Scholarship criteria'];
    if (t.includes('placement') || t.includes('company')) return ['Top recruiters', 'Average package', 'Training support'];
    if (t.includes('course')) return ['Course list', 'Syllabus details', 'Credits required'];
    return defaults;
}

function addSuggestionChips(messageEl, suggestions) {
    try {
        if (!suggestions || !suggestions.length) return;
        const wrap = document.createElement('div');
        wrap.className = 'suggestion-chips';
        suggestions.slice(0, 4).forEach(s => {
            const chip = document.createElement('button');
            chip.type = 'button';
            chip.className = 'prompt-chip';
            chip.textContent = s;
            chip.onclick = () => { const input = document.getElementById('userInput'); if (input){ input.value = s; sendMessage(); } };
            wrap.appendChild(chip);
        });
        messageEl.appendChild(wrap);
    } catch (_) { /* no-op */ }
}

function updateChatStatus(status, type) {
    const statusEl = document.getElementById('chatStatus');
    statusEl.textContent = status;
    statusEl.className = 'chat-status';
    
    if (type === 'error') {
        statusEl.style.background = '#ff4757';
    } else if (type === 'success') {
        statusEl.style.background = '#4CAF50';
    }
}

// FAQ functions
function displayFAQs(faqs) {
    const faqList = document.getElementById('faqList');
    faqList.innerHTML = '';
    
    if (faqs.length === 0) {
        faqList.innerHTML = '<p class="text-center">No FAQs found for this category.</p>';
        return;
    }
    
    faqs.forEach(faq => {
        const faqItem = document.createElement('div');
        faqItem.className = 'faq-item';
        
        // Convert URLs to clickable links in FAQ answers
        const answerWithLinks = faq.answer.replace(
            /(https?:\/\/[^\s]+)/g, 
            '<a href="$1" target="_blank" class="chat-link">$1</a>'
        );
        
        faqItem.innerHTML = `
            <div class="faq-question">${faq.question}</div>
            <div class="faq-answer">${answerWithLinks}</div>
            <span class="faq-category">${faq.category}</span>
        `;
        faqList.appendChild(faqItem);
    });
}

// FAQ Search Functionality
function searchFAQs() {
    const searchTerm = document.getElementById('faqSearch').value.toLowerCase().trim();
    const category = document.getElementById('faqCategory').value;
    
    if (!searchTerm) {
        // If no search term, show all FAQs for current category
        loadFAQs();
        return;
    }
    
    // Filter FAQs based on search term
    let filteredFAQs = allFAQs.filter(faq => {
        const matchesSearch = faq.question.toLowerCase().includes(searchTerm) || 
                             faq.answer.toLowerCase().includes(searchTerm);
        const matchesCategory = category === 'all' || faq.category === category;
        return matchesSearch && matchesCategory;
    });
    
    // Display filtered results
    displayFAQs(filteredFAQs);
    
    // Show search results count
    const faqList = document.getElementById('faqList');
    if (filteredFAQs.length === 0) {
        faqList.innerHTML = `<p class="text-center">No FAQs found matching "${searchTerm}"</p>`;
    }
}

async function handleAddFAQ(e) {
    e.preventDefault();
    
    const question = document.getElementById('newFaqQuestion').value;
    const answer = document.getElementById('newFaqAnswer').value;
    const category = document.getElementById('newFaqCategory').value;
    
    try {
        const response = await fetch(`${API_BASE}/faqs`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ question, answer, category }),
            credentials: 'include'
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('FAQ added successfully!', 'success');
            document.getElementById('newFaqForm').reset();
            loadFAQs();
        } else {
            showNotification(data.message || 'Failed to add FAQ', 'error');
        }
    } catch (error) {
        console.error('Error adding FAQ:', error);
        showNotification('Failed to add FAQ', 'error');
    }
}

// Admin functions
function displayAnalytics(data) {
    document.getElementById('totalUsers').textContent = data.total_users || 0;
    document.getElementById('totalEnquiries').textContent = data.total_enquiries || 0;
    document.getElementById('pendingEnquiries').textContent = 
        data.enquiries_by_status?.find(s => s.status === 'pending')?.count || 0;
    document.getElementById('totalFAQs').textContent = 
        data.faq_categories?.reduce((sum, cat) => sum + cat.count, 0) || 0;
}

// Simple traffic chart without external libs
function renderTrafficChart(points){
    const el = document.getElementById('trafficChart');
    if (!el) return;
    const ctx = el.getContext('2d');
    const w = el.width, h = el.height;
    ctx.clearRect(0,0,w,h);
    const labels = points.map(p => p.hour.split(' ')[1].slice(0,5));
    const values = points.map(p => p.count);
    const max = Math.max(1, ...values);
    const pad = 24;
    const stepX = (w - pad*2) / Math.max(1, values.length - 1);
    // Axes
    ctx.strokeStyle = '#ccc';
    ctx.beginPath();
    ctx.moveTo(pad, h - pad);
    ctx.lineTo(w - pad, h - pad);
    ctx.moveTo(pad, h - pad);
    ctx.lineTo(pad, pad);
    ctx.stroke();
    // Line
    ctx.strokeStyle = '#4facfe';
    ctx.fillStyle = '#4facfe';
    ctx.beginPath();
    values.forEach((v, i) => {
        const x = pad + i * stepX;
        const y = h - pad - (v / max) * (h - pad*2);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        ctx.beginPath(); ctx.arc(x, y, 2.5, 0, Math.PI*2); ctx.fill();
        ctx.beginPath();
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
}

function displayEnquiries(enquiries) {
    const enquiriesList = document.getElementById('enquiriesList');
    enquiriesList.innerHTML = '';
    
    if (enquiries.length === 0) {
        enquiriesList.innerHTML = '<p class="text-center">No enquiries found.</p>';
        return;
    }
    
    enquiries.slice(0, 10).forEach(enquiry => { // Show only recent 10
        const enquiryItem = document.createElement('div');
        enquiryItem.className = 'enquiry-item';
        enquiryItem.innerHTML = `
            <div class="enquiry-header">
                <span class="enquiry-user">${enquiry.user_name || 'Guest'}</span>
                <span class="enquiry-status ${enquiry.status}">${enquiry.status}</span>
            </div>
            <div class="enquiry-question">${enquiry.question}</div>
            ${enquiry.answer ? `<div class="enquiry-answer">${enquiry.answer}</div>` : ''}
        `;
        enquiriesList.appendChild(enquiryItem);
    });
}

// --- Student Features ---

function loadStudentDashboard() {
    showLoading('coursesList');
    showLoading('registeredCoursesList');
    showLoading('gradesList');
    showLoading('attendanceList');
    showLoading('documentsList');
    const so = document.getElementById('summaryOutput'); if (so) so.innerHTML = '';
    loadCourses();
    loadRegisteredCourses();
    loadGrades();
    loadAttendance();
    loadDocuments();
    // Counselor initial load
    try { loadCounselorSlots(); loadMyBookings(); } catch(_) {}
    try { renderTasks(); } catch(_) {}
}

function showLoading(elementId) {
    document.getElementById(elementId).innerHTML = '<div class="loading-spinner"></div>';
}

// Courses
let registeredCourseIds = [];
async function loadCourses() {
    try {
        const res = await fetch(`${API_BASE}/courses`, { credentials: 'include' });
        const courses = await res.json();
        // Wait for registered courses to be loaded
        if (registeredCourseIds.length === 0) await loadRegisteredCourses(true);
        displayCourses(courses);
    } catch (e) {
        document.getElementById('coursesList').innerHTML = '<p class="text-center">Failed to load courses.</p>';
    }
}

function displayCourses(courses) {
    const list = document.getElementById('coursesList');
    list.innerHTML = '';
    if (!courses.length) {
        list.innerHTML = '<p class="empty-message">No courses available.</p>';
        return;
    }
    courses.forEach(course => {
        const div = document.createElement('div');
        div.className = 'course-item';
        const isRegistered = registeredCourseIds.includes(course.id);
        div.innerHTML = `
            <b>${course.code}</b>: ${course.name} (${course.credits} credits)
            <br><small>${course.description || ''}</small>
            <br><button onclick="registerCourse(${course.id})" ${isRegistered ? 'disabled' : ''}>${isRegistered ? 'Registered' : 'Register'}</button>
        `;
        list.appendChild(div);
    });
}

async function registerCourse(courseId) {
    try {
        showLoading('coursesList');
        const res = await fetch(`${API_BASE}/courses/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify({ course_id: courseId })
        });
        const data = await res.json();
        if (data.success) {
            showNotification('Registered successfully!', 'success');
            await loadRegisteredCourses();
            await loadCourses();
        } else {
            showNotification(data.message || 'Registration failed', 'error');
            await loadCourses();
        }
    } catch (e) {
        showNotification('Registration failed', 'error');
        await loadCourses();
    }
}

// Registered Courses
async function loadRegisteredCourses(silent) {
    try {
        const res = await fetch(`${API_BASE}/courses/registered`, { credentials: 'include' });
        const courses = await res.json();
        registeredCourseIds = courses.map(c => c.id);
        if (!silent) displayRegisteredCourses(courses);
    } catch (e) {
        if (!silent) document.getElementById('registeredCoursesList').innerHTML = '<p class="text-center">Failed to load registered courses.</p>';
    }
}

function displayRegisteredCourses(courses) {
    const list = document.getElementById('registeredCoursesList');
    list.innerHTML = '';
    if (!courses.length) {
        list.innerHTML = '<p class="empty-message">No registered courses.</p>';
        return;
    }
    courses.forEach(course => {
        const div = document.createElement('div');
        div.className = 'course-item';
        div.innerHTML = `<b>${course.code}</b>: ${course.name} (${course.credits} credits)`;
        list.appendChild(div);
    });
}

// Grades
async function loadGrades() {
    try {
        const res = await fetch(`${API_BASE}/grades`, { credentials: 'include' });
        const grades = await res.json();
        displayGrades(grades);
    } catch (e) {
        document.getElementById('gradesList').innerHTML = '<p class="text-center">Failed to load grades.</p>';
    }
}

function displayGrades(grades) {
    const list = document.getElementById('gradesList');
    list.innerHTML = '';
    if (!grades.length) {
        list.innerHTML = '<p class="empty-message">No grades available.</p>';
        return;
    }
    grades.forEach(g => {
        const div = document.createElement('div');
        div.className = 'grade-item';
        div.innerHTML = `<b>${g.course_code}</b> (${g.course_name}): <span class="grade">${g.grade || 'N/A'}</span>`;
        list.appendChild(div);
    });
}

// Attendance
async function loadAttendance() {
    try {
        const res = await fetch(`${API_BASE}/attendance`, { credentials: 'include' });
        const attendance = await res.json();
        displayAttendance(attendance);
    } catch (e) {
        document.getElementById('attendanceList').innerHTML = '<p class="text-center">Failed to load attendance.</p>';
    }
}

function displayAttendance(records) {
    const list = document.getElementById('attendanceList');
    list.innerHTML = '';
    if (!records.length) {
        list.innerHTML = '<p class="empty-message">No attendance records.</p>';
        return;
    }
    records.forEach(r => {
        const div = document.createElement('div');
        div.className = 'attendance-item';
        div.innerHTML = `<b>${r.course_code}</b> (${r.course_name}) - ${r.date}: <span class="${r.status}">${r.status}</span>`;
        list.appendChild(div);
    });
}

// Documents
async function loadDocuments() {
    try {
        const res = await fetch(`${API_BASE}/documents`, { credentials: 'include' });
        const docs = await res.json();
        displayDocuments(docs);
    } catch (e) {
        document.getElementById('documentsList').innerHTML = '<p class="text-center">Failed to load documents.</p>';
    }
}

function displayDocuments(docs) {
    const list = document.getElementById('documentsList');
    list.innerHTML = '';
    if (!docs.length) {
        list.innerHTML = '<p class="empty-message">No documents available.</p>';
        return;
    }
    docs.forEach(doc => {
        const div = document.createElement('div');
        div.className = 'document-item';

        const title = (doc.title || 'Document');
        const typeLower = (doc.file_type || '').toLowerCase();
        const isPdf = typeLower.includes('pdf') || title.toLowerCase().endsWith('.pdf');
        const baseHref = `${API_BASE}/documents/${doc.id}/download`;
        const href = isPdf ? `${baseHref}?as=pdf` : baseHref;
        const safeName = title.replace(/[\r\n\x00-\x1F"<>:|?*\\/]+/g, ' ').trim() || 'Document';
        const downloadName = isPdf ? (safeName.toLowerCase().endsWith('.pdf') ? safeName : `${safeName}.pdf`) : safeName;

        div.innerHTML = `
            <b>${title}</b> (${doc.file_type || 'file'})
            <br><small>${doc.description || ''}</small>
            <br><a href="${href}" target="_blank" ${isPdf ? `download="${downloadName}"` : ''}>Download</a>
        `;
        list.appendChild(div);
    });
}

// --- Admin Course Management ---

function loadAdminCourses() {
    fetch(`${API_BASE}/courses`, { credentials: 'include' })
        .then(res => res.json())
        .then(courses => renderCoursesAdminTable(courses));
}

function renderCoursesAdminTable(courses) {
    const table = document.createElement('table');
    table.className = 'admin-table';
    table.innerHTML = `
        <thead>
            <tr>
                <th>Code</th>
                <th>Name</th>
                <th>Credits</th>
                <th>Description</th>
                <th>Actions</th>
            </tr>
        </thead>
        <tbody>
            ${courses.map(course => `
                <tr>
                    <td>${course.code}</td>
                    <td>${course.name}</td>
                    <td>${course.credits}</td>
                    <td>${course.description || ''}</td>
                    <td>
                        <button class="admin-btn" onclick="openEditCourseModal(${course.id}, '${course.code}', '${course.name}', '${(course.description || '').replace(/'/g, "&#39;")}', ${course.credits})"><i class='fas fa-edit'></i></button>
                        <button class="admin-btn admin-btn-danger" onclick="deleteCourse(${course.id})"><i class='fas fa-trash'></i></button>
                    </td>
                </tr>
            `).join('')}
        </tbody>
    `;
    const container = document.getElementById('coursesAdminTable');
    container.innerHTML = '';
    // Add simple filter + export row
    const controls = document.createElement('div');
    controls.style.display = 'flex';
    controls.style.justifyContent = 'space-between';
    controls.style.margin = '8px 0';
    controls.innerHTML = `
        <input id="courseFilter" placeholder="Filter by code/name" style="max-width: 240px; padding: 6px 8px; border-radius: 8px; border: 1px solid #ddd;" />
        <div>
            <a href="${API_BASE}/export/courses.csv" class="admin-btn" style="margin-right:8px">Export Courses CSV</a>
            <a href="${API_BASE}/export/grades.csv" class="admin-btn">Export Grades CSV</a>
        </div>
    `;
    container.appendChild(controls);
    container.appendChild(table);
    const filter = controls.querySelector('#courseFilter');
    filter.addEventListener('input', () => {
        const q = filter.value.toLowerCase();
        const rows = table.querySelectorAll('tbody tr');
        rows.forEach(tr => {
            const txt = tr.innerText.toLowerCase();
            tr.style.display = txt.includes(q) ? '' : 'none';
        });
    });
}

// Modal logic
const courseModal = document.getElementById('courseModal');
const closeCourseModalBtn = document.getElementById('closeCourseModal');
const addCourseBtn = document.getElementById('addCourseBtn');
const courseForm = document.getElementById('courseForm');

addCourseBtn.onclick = function() {
    openAddCourseModal();
};
closeCourseModalBtn.onclick = function() {
    courseModal.style.display = 'none';
};
// Modal close handler moved to consolidated handler

function openAddCourseModal() {
    document.getElementById('courseModalTitle').textContent = 'Add Course';
    courseForm.reset();
    document.getElementById('courseId').value = '';
    courseModal.style.display = 'block';
}

function openEditCourseModal(id, code, name, description, credits) {
    document.getElementById('courseModalTitle').textContent = 'Edit Course';
    document.getElementById('courseId').value = id;
    document.getElementById('courseCode').value = code;
    document.getElementById('courseName').value = name;
    document.getElementById('courseDescription').value = description;
    document.getElementById('courseCredits').value = credits;
    courseModal.style.display = 'block';
}

courseForm.onsubmit = async function(e) {
    e.preventDefault();
    const id = document.getElementById('courseId').value;
    const code = document.getElementById('courseCode').value;
    const name = document.getElementById('courseName').value;
    const description = document.getElementById('courseDescription').value;
    const credits = document.getElementById('courseCredits').value;
    const payload = { code, name, description, credits };
    let url = `${API_BASE}/courses`;
    let method = 'POST';
    if (id) {
        url = `${API_BASE}/courses/${id}`;
        method = 'PUT';
    }
    try {
        const res = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (data.success) {
            showNotification(data.message, 'success');
            courseModal.style.display = 'none';
            loadAdminCourses();
        } else {
            showNotification(data.message || 'Operation failed', 'error');
        }
    } catch (e) {
        showNotification('Operation failed', 'error');
    }
};

async function deleteCourse(id) {
    if (!confirm('Are you sure you want to delete this course?')) return;
    try {
        const res = await fetch(`${API_BASE}/courses/${id}`, {
            method: 'DELETE',
            credentials: 'include'
        });
        const data = await res.json();
        if (data.success) {
            showNotification('Course deleted', 'success');
            loadAdminCourses();
        } else {
            showNotification(data.message || 'Delete failed', 'error');
        }
    } catch (e) {
        showNotification('Delete failed', 'error');
    }
}

// --- Admin Grade Management ---
function loadAdminGrades() {
    fetch(`${API_BASE}/admin/grades`, { credentials: 'include' })
        .then(res => res.json())
        .then(grades => renderGradesAdminTable(grades));
}
function renderGradesAdminTable(grades) {
    const table = document.createElement('table');
    table.className = 'admin-table';
    table.innerHTML = `
        <thead><tr><th>Student</th><th>Course</th><th>Grade</th></tr></thead>
        <tbody>
            ${grades.map(g => `<tr><td>${g.student}</td><td>${g.course}</td><td>${g.grade}</td></tr>`).join('')}
        </tbody>
    `;
    document.getElementById('gradesAdminTable').innerHTML = '';
    document.getElementById('gradesAdminTable').appendChild(table);
}
document.getElementById('addGradeBtn').onclick = function() {
    openAddGradeModal();
};
document.getElementById('closeGradeModal').onclick = function() {
    document.getElementById('gradeModal').style.display = 'none';
};
function openAddGradeModal() {
    document.getElementById('gradeModalTitle').textContent = 'Add Grade';
    document.getElementById('gradeForm').reset();
    document.getElementById('gradeId').value = '';
    document.getElementById('gradeModal').style.display = 'block';
}
document.getElementById('gradeForm').onsubmit = async function(e) {
    e.preventDefault();
    const student_username = document.getElementById('gradeStudent').value;
    const course_code = document.getElementById('gradeCourse').value;
    const grade = document.getElementById('gradeValue').value;
    const payload = { student_username, course_code, grade };
    try {
        const res = await fetch(`${API_BASE}/admin/grades`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (data.success) {
            showNotification('Grade added', 'success');
            document.getElementById('gradeModal').style.display = 'none';
            loadAdminGrades();
        } else {
            showNotification(data.message || 'Failed to add grade', 'error');
        }
    } catch (e) {
        showNotification('Failed to add grade', 'error');
    }
};
// --- Admin Attendance Management ---
function loadAdminAttendance() {
    fetch(`${API_BASE}/admin/attendance`, { credentials: 'include' })
        .then(res => res.json())
        .then(records => renderAttendanceAdminTable(records));
}
function renderAttendanceAdminTable(records) {
    const table = document.createElement('table');
    table.className = 'admin-table';
    table.innerHTML = `
        <thead><tr><th>Student</th><th>Course</th><th>Date</th><th>Status</th></tr></thead>
        <tbody>
            ${records.map(r => `<tr><td>${r.student}</td><td>${r.course}</td><td>${r.date}</td><td>${r.status}</td></tr>`).join('')}
        </tbody>
    `;
    document.getElementById('attendanceAdminTable').innerHTML = '';
    document.getElementById('attendanceAdminTable').appendChild(table);
}
document.getElementById('addAttendanceBtn').onclick = function() {
    openAddAttendanceModal();
};
document.getElementById('closeAttendanceModal').onclick = function() {
    document.getElementById('attendanceModal').style.display = 'none';
};
function openAddAttendanceModal() {
    document.getElementById('attendanceModalTitle').textContent = 'Add Attendance';
    document.getElementById('attendanceForm').reset();
    document.getElementById('attendanceId').value = '';
    document.getElementById('attendanceModal').style.display = 'block';
}
document.getElementById('attendanceForm').onsubmit = async function(e) {
    e.preventDefault();
    const student_username = document.getElementById('attendanceStudent').value;
    const course_code = document.getElementById('attendanceCourse').value;
    const date = document.getElementById('attendanceDate').value;
    const status = document.getElementById('attendanceStatus').value;
    const payload = { student_username, course_code, date, status };
    try {
        const res = await fetch(`${API_BASE}/admin/attendance`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (data.success) {
            showNotification('Attendance added', 'success');
            document.getElementById('attendanceModal').style.display = 'none';
            loadAdminAttendance();
        } else {
            showNotification(data.message || 'Failed to add attendance', 'error');
        }
    } catch (e) {
        showNotification('Failed to add attendance', 'error');
    }
};
// --- Admin Document Management ---
function loadAdminDocuments(){
    fetch(`${API_BASE}/admin/documents`, { credentials:'include' })
        .then(r=> r.json()).then(renderDocumentsAdminTable)
        .catch(()=>{});
}

function loadAdminEvents(){
    fetch(`${API_BASE}/admin/events`, { credentials:'include' })
        .then(r=> r.json()).then(renderEventsAdminTable)
        .catch(()=>{});
}

function renderEventsAdminTable(events) {
    const table = document.createElement('table');
    table.className = 'admin-table';
    table.innerHTML = `
        <thead><tr><th>Title</th><th>Description</th><th>Start Time</th><th>End Time</th><th>Location</th><th>Actions</th></tr></thead>
        <tbody>
            ${events.map(event => `
                <tr>
                    <td>${event.title}</td>
                    <td>${event.description || 'N/A'}</td>
                    <td>${new Date(event.start_time).toLocaleString()}</td>
                    <td>${event.end_time ? new Date(event.end_time).toLocaleString() : 'N/A'}</td>
                    <td>${event.location || 'N/A'}</td>
                    <td>
                        <button class="admin-btn admin-btn-danger" onclick="deleteEvent(${event.id})">
                            <i class="fas fa-trash"></i> Delete
                        </button>
                    </td>
                </tr>
            `).join('')}
        </tbody>
    `;
    document.getElementById('eventsAdminTable').innerHTML = '';
    document.getElementById('eventsAdminTable').appendChild(table);
}

async function deleteEvent(eventId) {
    if (!confirm('Are you sure you want to delete this event?')) return;
    
    try {
        const res = await fetch(`${API_BASE}/admin/events/${eventId}`, {
            method: 'DELETE',
            credentials: 'include'
        });
        const data = await res.json();
        if (data.success) {
            showNotification('Event deleted', 'success');
            loadAdminEvents();
        } else {
            showNotification(data.message || 'Failed to delete event', 'error');
        }
    } catch (e) {
        showNotification('Failed to delete event', 'error');
    }
}
function renderDocumentsAdminTable(docs) {
    const table = document.createElement('table');
    table.className = 'admin-table';
    table.innerHTML = `
        <thead><tr><th>Title</th><th>Description</th><th>Type</th><th>Size</th><th>Public</th></tr></thead>
        <tbody>
            ${docs.map(doc => `<tr><td>${doc.title}</td><td>${doc.description || ''}</td><td>${doc.file_type || ''}</td><td>${doc.file_size || ''}</td><td>${doc.is_public ? 'Yes' : 'No'}</td></tr>`).join('')}
        </tbody>
    `;
    document.getElementById('documentsAdminTable').innerHTML = '';
    document.getElementById('documentsAdminTable').appendChild(table);
}
// Document Modal Event Handlers
document.getElementById('addDocumentBtn').onclick = function() {
    openAddDocumentModal();
};
document.getElementById('closeDocumentModal').onclick = function() {
    document.getElementById('documentModal').style.display = 'none';
};

// Event Modal Event Handlers
document.getElementById('addEventBtn').onclick = function() {
    openAddEventModal();
};
document.getElementById('closeEventModal').onclick = function() {
    document.getElementById('eventModal').style.display = 'none';
};
function openAddDocumentModal() {
    document.getElementById('documentModalTitle').textContent = 'Add Document';
    document.getElementById('documentForm').reset();
    document.getElementById('documentModal').style.display = 'block';
}

function openAddEventModal() {
    document.getElementById('eventModalTitle').textContent = 'Add Event';
    document.getElementById('eventForm').reset();
    document.getElementById('eventModal').style.display = 'block';
}
document.getElementById('documentForm').onsubmit = async function(e) {
    e.preventDefault();
    const formData = new FormData();
    formData.append('title', document.getElementById('documentTitle').value);
    formData.append('description', document.getElementById('documentDescription').value);
    formData.append('file', document.getElementById('documentFile').files[0]);
    formData.append('is_public', document.getElementById('documentPublic').value);
    try {
        const res = await fetch(`${API_BASE}/admin/documents`, {
            method: 'POST',
            credentials: 'include',
            body: formData
        });
        const data = await res.json();
        if (data.success) {
            showNotification('Document uploaded', 'success');
            document.getElementById('documentModal').style.display = 'none';
            loadAdminDocuments();
        } else {
            showNotification(data.message || 'Failed to upload document', 'error');
        }
    } catch (e) {
        showNotification('Failed to upload document', 'error');
    }
};

document.getElementById('eventForm').onsubmit = async function(e) {
    e.preventDefault();
    const eventData = {
        title: document.getElementById('eventTitle').value,
        description: document.getElementById('eventDescription').value,
        start_time: document.getElementById('eventStart').value,
        end_time: document.getElementById('eventEnd').value,
        location: document.getElementById('eventLocation').value
    };
    
    console.log('Sending event data:', eventData); // Debug log
    
    try {
        const res = await fetch(`${API_BASE}/admin/events`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'include',
            body: JSON.stringify(eventData)
        });
        
        console.log('Response status:', res.status); // Debug log
        const data = await res.json();
        console.log('Response data:', data); // Debug log
        
        if (data.success) {
            showNotification('Event created successfully', 'success');
            document.getElementById('eventModal').style.display = 'none';
            loadAdminEvents();
        } else {
            showNotification(data.message || 'Failed to create event', 'error');
        }
    } catch (e) {
        console.error('Event creation error:', e); // Debug log
        showNotification('Failed to create event: ' + e.message, 'error');
    }
};

// --- Plagiarism Checker (Admin) ---
async function runPlagiarismCheck(){
    const resultsEl = document.getElementById('plagResults');
    const fileEl = document.getElementById('plagFile');
    const textEl = document.getElementById('plagText');
    const file = (fileEl && fileEl.files && fileEl.files[0]) ? fileEl.files[0] : null;
    const text = (textEl && textEl.value ? textEl.value : '').trim();
    if (!file && !text) { showNotification('Select a .txt/.pdf or paste text to check', 'error'); return; }
    if (resultsEl) resultsEl.innerHTML = '<div class="loading-spinner"></div>';
    const form = new FormData();
    if (file) form.append('file', file);
    if (!file && text) form.append('content', text);
    try {
        const res = await fetch(`${API_BASE}/admin/plagiarism/check`, { method:'POST', credentials:'include', body: form });
        const raw = await res.text();
        let data; try { data = JSON.parse(raw); } catch(_) { data = { success:false, message: raw || 'Server error' }; }
        if (!res.ok || !data.success) throw new Error(data.message || `HTTP ${res.status}`);
        const matches = data.matches || [];
        if (!matches.length) {
            if (resultsEl) resultsEl.innerHTML = '<p class="empty-message">No similar documents found</p>';
            return;
        }
        if (resultsEl) {
            resultsEl.innerHTML = `
                <table class="admin-table">
                    <thead><tr><th>Reference</th><th>Similarity %</th></tr></thead>
                    <tbody>
                        ${matches.map(m => `<tr><td>${m.title}</td><td>${m.similarity}</td></tr>`).join('')}
                    </tbody>
                </table>
            `;
        }
    } catch (e) {
        if (resultsEl) resultsEl.innerHTML = `<p class="empty-message">${(e && e.message) ? e.message : 'Failed to check'}</p>`;
    }
}
// --- Hook into tab navigation ---
const oldShowTabAdmin2 = showTab;
showTab = function(tabName) {
    oldShowTabAdmin2(tabName);
    if (tabName === 'admin') {
        loadAdminCourses();
        loadAdminGrades();
        loadAdminAttendance();
        loadAdminDocuments();
        loadAdminEvents();
    }
    if (tabName === 'student') {
        loadStudentDashboard();
    }
};

// Utility functions
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        border-radius: 8px;
        color: white;
        font-weight: 500;
        z-index: 10000;
        animation: slideIn 0.3s ease-out;
    `;
    
    // Set background color based on type
    if (type === 'success') {
        notification.style.background = '#4CAF50';
    } else if (type === 'error') {
        notification.style.background = '#ff4757';
    } else {
        notification.style.background = '#667eea';
    }
    
    document.body.appendChild(notification);
    
    // Remove notification after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-in';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}

// Add CSS animations for notifications
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

// Notifications
const notifBtn = document.getElementById('notifBtn');
const notifPanel = document.getElementById('notifPanel');
if (notifBtn) {
    notifBtn.onclick = async function() {
        if (notifPanel.classList.contains('hidden')) {
            const notes = await fetch(`${API_BASE}/notifications`, { credentials: 'include' }).then(r => r.json());
            renderNotifications(notes);
            notifPanel.classList.remove('hidden');
        } else {
            notifPanel.classList.add('hidden');
        }
    };
}

function toggleNotifications(){
    let panel = document.getElementById('notifPanel');
    const btn = document.getElementById('notifBtn');
    if (!btn) return;
    
    console.log('Toggle notifications clicked');
    
    if (!panel || panel.classList.contains('hidden')){
        console.log('Showing notifications dropdown');
        
        // Create panel if it doesn't exist
        if (!panel) {
            panel = document.createElement('div');
            panel.id = 'notifPanel';
            panel.className = 'notification-dropdown';
            document.body.appendChild(panel);
        }
        
        // Show the panel
        panel.classList.remove('hidden');
        btn.classList.add('active');
        
        // Force dropdown to be visible with maximum z-index
        panel.style.position = 'fixed';
        panel.style.top = '80px';
        panel.style.right = '20px';
        panel.style.zIndex = '2147483647';
        panel.style.display = 'block';
        panel.style.visibility = 'visible';
        panel.style.opacity = '1';
        panel.style.transform = 'translateY(0)';
        panel.style.background = 'white';
        panel.style.border = '2px solid #4facfe';
        panel.style.borderRadius = '12px';
        panel.style.boxShadow = '0 10px 30px rgba(0, 0, 0, 0.3)';
        panel.style.padding = '16px';
        panel.style.width = '350px';
        panel.style.maxWidth = '90vw';
        panel.style.maxHeight = '400px';
        panel.style.overflowY = 'auto';
        panel.style.color = '#333';
        panel.style.fontSize = '14px';
        panel.style.lineHeight = '1.4';
        
        console.log('Panel styles applied:', panel.style.cssText);
        
        // Load notifications
        fetch(`${API_BASE}/notifications`, { credentials:'include' })
            .then(r=> r.json())
            .then(notes => { 
                console.log('Notifications loaded:', notes);
                renderNotifications(notes); 
                updateNotificationBadge(notes);
                // Mark all as read after rendering
                fetch(`${API_BASE}/notifications/read`, { method:'POST', headers:{'Content-Type':'application/json'}, credentials:'include', body: JSON.stringify({}) }).catch(()=>{});
            })
            .catch(()=> { 
                console.log('Failed to load notifications, showing test content');
                renderNotifications([]); 
            });
    } else {
        console.log('Hiding notifications dropdown');
        // Hide the panel
        panel.classList.add('hidden');
        btn.classList.remove('active');
        panel.style.display = 'none';
        panel.style.visibility = 'hidden';
        panel.style.opacity = '0';
    }
}

// Close notification panel when clicking outside
document.addEventListener('click', function(event) {
    const panel = document.getElementById('notifPanel');
    const btn = document.getElementById('notifBtn');
    
    if (panel && btn && !panel.classList.contains('hidden')) {
        // Close if clicking outside the panel and button
        if (!panel.contains(event.target) && !btn.contains(event.target)) {
            panel.classList.add('hidden');
            btn.classList.remove('active');
            panel.style.display = 'none';
            panel.style.visibility = 'hidden';
            panel.style.opacity = '0';
        }
    }
});

function renderNotifications(notes) {
    const panel = document.getElementById('notifPanel');
    if (!panel) return;
    
    console.log('Rendering notifications in panel');
    
    // Add close button and test content if no notifications
    if (!notes || notes.length === 0) {
        panel.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; border-bottom: 1px solid #eee; padding-bottom: 10px;">
                <h3 style="margin: 0; color: #4facfe; font-size: 18px;">🔔 Notifications</h3>
                <button onclick="toggleNotifications()" style="background: none; border: none; font-size: 20px; cursor: pointer; color: #666; padding: 5px;">&times;</button>
            </div>
            <div class="notif-item" style="background: #f8f9fa !important; color: #333 !important; padding: 12px 16px !important; margin-bottom: 8px !important; border-radius: 8px !important; border: 1px solid #eee !important;">
                <b style="color: #4facfe !important;">Welcome to KLEIT!</b><br>
                This is a test notification to verify the dropdown is working properly.
            </div>
            <div class="notif-item" style="background: #f8f9fa !important; color: #333 !important; padding: 12px 16px !important; margin-bottom: 8px !important; border-radius: 8px !important; border: 1px solid #eee !important;">
                <b style="color: #4facfe !important;">System Update</b><br>
                The chatbot system has been updated with new features.
            </div>
            <div class="notif-item" style="background: #f8f9fa !important; color: #333 !important; padding: 12px 16px !important; margin-bottom: 8px !important; border-radius: 8px !important; border: 1px solid #eee !important;">
                <b style="color: #4facfe !important;">Course Registration</b><br>
                New courses are now available for registration.
            </div>
        `;
    } else {
        panel.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; border-bottom: 1px solid #eee; padding-bottom: 10px;">
                <h3 style="margin: 0; color: #4facfe; font-size: 18px;">🔔 Notifications</h3>
                <button onclick="toggleNotifications()" style="background: none; border: none; font-size: 20px; cursor: pointer; color: #666; padding: 5px;">&times;</button>
            </div>
            ${notes.map(n => `
                <div class="notif-item" style="background: #f8f9fa !important; color: #333 !important; padding: 12px 16px !important; margin-bottom: 8px !important; border-radius: 8px !important; border: 1px solid #eee !important;">
                    <b style="color: #4facfe !important;">${n.title}</b><br>${n.message}
                </div>
            `).join('')}
        `;
    }
    
    // Force content visibility
    panel.style.color = '#333';
    panel.style.fontSize = '14px';
    panel.style.lineHeight = '1.4';
    panel.style.zIndex = '2147483647';
    
    // Force all child elements to be visible
    const items = panel.querySelectorAll('.notif-item');
    items.forEach(item => {
        item.style.position = 'relative';
        item.style.zIndex = '2147483647';
        item.style.isolation = 'isolate';
        item.style.color = '#333';
        item.style.background = '#f8f9fa';
        item.style.display = 'block';
        item.style.visibility = 'visible';
        item.style.opacity = '1';
    });
    
    // Force all elements inside panel to have maximum z-index
    const allElements = panel.querySelectorAll('*');
    allElements.forEach(element => {
        element.style.zIndex = '2147483647';
        element.style.isolation = 'isolate';
    });
    
    console.log('Panel content set, classes:', panel.className);
    console.log('Panel innerHTML length:', panel.innerHTML.length);
    console.log('Notification items found:', items.length);
}

function updateNotificationBadge(notes) {
    const badge = document.getElementById('notificationBadge');
    if (!badge) return;
    
    const unreadCount = notes ? notes.filter(n => !n.is_read).length : 0;
    
    if (unreadCount > 0) {
        badge.textContent = unreadCount > 99 ? '99+' : unreadCount;
        badge.classList.remove('hidden');
    } else {
        badge.classList.add('hidden');
    }
}

// Load notification count on page load
function loadNotificationCount() {
    fetch(`${API_BASE}/notifications`, { credentials:'include' })
        .then(r=> r.json())
        .then(notes => updateNotificationBadge(notes))
        .catch(() => {});
}

if (socket) {
    socket.on('notification', data => {
        showNotification(`${data.title}: ${data.message}`, data.type || 'info');
        // Refresh notification count when new notification arrives
        loadNotificationCount();
    });
}

// Profile
function openProfileModal(){ document.getElementById('profileModal').style.display='block'; loadProfile(); }
const closeProfileModal = document.getElementById('closeProfileModal');
if (closeProfileModal) closeProfileModal.onclick = ()=>{ document.getElementById('profileModal').style.display='none'; };
async function loadProfile(){
    const profile = await fetch(`${API_BASE}/profile`, { credentials:'include' }).then(r=> r.json());
    document.getElementById('profileUsername').value = profile.username || '';
    document.getElementById('profileEmail').value = profile.email || '';
}
const profileForm = document.getElementById('profileForm');
if (profileForm) profileForm.onsubmit = async function(e){
    e.preventDefault();
    const payload = { username: document.getElementById('profileUsername').value, email: document.getElementById('profileEmail').value };
    const res = await fetch(`${API_BASE}/profile`, { method:'PUT', headers:{'Content-Type':'application/json'}, credentials:'include', body: JSON.stringify(payload) });
    const data = await res.json();
    if (data.success) { showNotification('Profile updated','success'); checkAuthStatus(); } else { showNotification('Failed to update profile','error'); }
};
const passwordForm = document.getElementById('passwordForm');
if (passwordForm) passwordForm.onsubmit = async function(e){
    e.preventDefault();
    const payload = { password: document.getElementById('profilePassword').value };
    const res = await fetch(`${API_BASE}/profile/password`, { method:'PUT', headers:{'Content-Type':'application/json'}, credentials:'include', body: JSON.stringify(payload) });
    const data = await res.json();
    if (data.success) { showNotification('Password changed','success'); document.getElementById('profilePassword').value=''; } else { showNotification('Failed to change password','error'); }
};

// Notification form handler
document.getElementById('notificationForm').onsubmit = async function(e) {
    e.preventDefault();
    const username = document.getElementById('notificationUsername').value;
    const title = document.getElementById('notificationTitle').value;
    const message = document.getElementById('notificationMessage').value;
    const type = document.getElementById('notificationType').value;
    
    try {
        const response = await fetch(`${API_BASE}/notifications`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify({ username, title, message, type })
        });
        
        const data = await response.json();
        if (data.success) {
            showNotification('Notification sent successfully!', 'success');
            document.getElementById('notificationForm').reset();
        } else {
            showNotification(data.message || 'Failed to send notification', 'error');
        }
    } catch (error) {
        console.error('Error sending notification:', error);
        showNotification('Failed to send notification', 'error');
    }
};

// --- AI Study Planner ---
function generateStudyPlan() {
    const examDateStr = document.getElementById('studyExamDate')?.value;
    const hoursPerDay = parseFloat(document.getElementById('studyHoursPerDay')?.value || '0');
    const subjectsRaw = document.getElementById('studySubjects')?.value || '';
    const out = document.getElementById('studyPlanList');
    const exportBtn = document.getElementById('studyPlanExportBtn');
    if (!examDateStr || !hoursPerDay || !subjectsRaw.trim()) {
        showNotification('Enter exam date, hours/day, and subjects', 'error');
        return;
    }
    const today = new Date();
    today.setHours(0,0,0,0);
    const examDate = new Date(examDateStr);
    examDate.setHours(0,0,0,0);
    const days = Math.max(1, Math.round((examDate - today) / (1000*60*60*24)));
    const subjects = subjectsRaw.split(/\n+/).map(s => s.trim()).filter(Boolean).map(line => {
        const [namePart, weightPart] = line.split(':');
        const name = (namePart || '').trim();
        const weight = Math.max(1, parseFloat((weightPart || '1').trim()) || 1);
        return { name, weight };
    });
    const totalWeight = subjects.reduce((sum, s) => sum + s.weight, 0);
    const allocations = subjects.map(s => ({
        name: s.name,
        weight: s.weight,
        dailyHours: (hoursPerDay * s.weight) / totalWeight
    }));
    // Build schedule per day
    const schedule = [];
    for (let d = 0; d < days; d++) {
        const dayDate = new Date(today.getTime() + d * 86400000);
        const dayLabel = dayDate.toISOString().slice(0,10);
        allocations.forEach(a => {
            schedule.push({ date: dayLabel, subject: a.name, hours: parseFloat(a.dailyHours.toFixed(2)) });
        });
    }
    // Render
    if (out) {
        const grouped = {};
        schedule.forEach(it => { (grouped[it.date] = grouped[it.date] || []).push(it); });
        out.innerHTML = Object.keys(grouped).map(date => {
            const items = grouped[date];
            const total = items.reduce((s,i)=> s + i.hours, 0).toFixed(2);
            return `<div class="study-day"><b>${date}</b> <small>(${total} hrs)</small><ul class="chat-list">${items.map(i => `<li>${i.subject}: <b>${i.hours}</b> hrs</li>`).join('')}</ul></div>`;
        }).join('');
    }
    // Save and enable export
    localStorage.setItem('studyPlan', JSON.stringify({ examDate: examDateStr, hoursPerDay, subjects, schedule }));
    if (exportBtn) exportBtn.disabled = false;
}

function exportStudyPlanCSV() {
    const data = JSON.parse(localStorage.getItem('studyPlan') || 'null');
    if (!data) { showNotification('No plan to export', 'error'); return; }
    const rows = [['Date','Subject','Hours']].concat(data.schedule.map(it => [it.date, it.subject, it.hours]));
    const csv = rows.map(r => r.map(v => '"' + String(v).replace(/"/g,'""') + '"').join(',')).join('\n');
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'study_plan.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// Load events on student/admin tab
const oldShowTabEnh = showTab;
showTab = function(tabName){
    oldShowTabEnh(tabName);
    if (tabName === 'student' || tabName === 'admin') {
        loadEvents();
    }
};

// College Info Modal Functions
function showCollegeInfo() {
    document.getElementById('collegeInfoModal').style.display = 'block';
}

function closeCollegeInfo() {
    document.getElementById('collegeInfoModal').style.display = 'none';
}

// Consolidated modal close handler for all modals
window.onclick = function(event) {
    // Auth modal
    const authModal = document.getElementById('authModal');
    if (event.target === authModal) {
        authModal.style.display = "none";
    }
    
    // Course modal
    const courseModal = document.getElementById('courseModal');
    if (event.target === courseModal) {
        courseModal.style.display = 'none';
    }
    
    // Grade modal
    const gradeModal = document.getElementById('gradeModal');
    if (event.target === gradeModal) {
        gradeModal.style.display = 'none';
    }
    
    // Attendance modal
    const attendanceModal = document.getElementById('attendanceModal');
    if (event.target === attendanceModal) {
        attendanceModal.style.display = 'none';
    }
    
    // Document modal
    const documentModal = document.getElementById('documentModal');
    if (event.target === documentModal) {
        documentModal.style.display = 'none';
    }
    
    // Event modal
    const eventModal = document.getElementById('eventModal');
    if (event.target === eventModal) {
        eventModal.style.display = 'none';
    }
    
    // Profile modal
    const profileModal = document.getElementById('profileModal');
    if (event.target === profileModal) {
        profileModal.style.display = 'none';
    }
    
    // College info modal
    const collegeInfoModal = document.getElementById('collegeInfoModal');
    if (event.target === collegeInfoModal) {
        closeCollegeInfo();
    }
}

// Initialize college logo click event and image loading
document.addEventListener('DOMContentLoaded', function() {
    const collegeLogo = document.getElementById('collegeLogo');
    if (collegeLogo) {
        collegeLogo.addEventListener('click', showCollegeInfo);
        
        // Handle logo image loading
        const logoImg = collegeLogo.querySelector('.college-logo');
        if (logoImg) {
            logoImg.classList.add('loading');
            
            logoImg.onload = function() {
                this.classList.remove('loading');
                this.classList.remove('error');
            };
            
            logoImg.onerror = function() {
                this.classList.remove('loading');
                this.classList.add('error');
                console.warn('Logo image failed to load, using fallback');
            };
        }
    }
    
    // Handle college photos loading in modal
    const collegePhotos = document.querySelectorAll('.college-photo img');
    collegePhotos.forEach(img => {
        img.onload = function() {
            this.style.opacity = '1';
        };
        
        img.onerror = function() {
            this.style.opacity = '0.7';
            console.warn('College photo failed to load:', this.src);
        };
    });
});

// Theme toggle function
function toggleTheme() {
    const body = document.body;
    const themeIcon = document.getElementById('themeIcon');
    const currentTheme = body.getAttribute('data-theme');
    
    if (currentTheme === 'dark') {
        body.removeAttribute('data-theme');
        themeIcon.className = 'fas fa-moon';
        localStorage.setItem('theme', 'light');
        // Persist to backend when logged in
        if (currentUser && currentUser.id) {
            fetch(`${API_BASE}/preferences`, { method:'PUT', headers:{'Content-Type':'application/json'}, credentials:'include', body: JSON.stringify({ theme: 'light' }) }).catch(()=>{});
        }
    } else {
        body.setAttribute('data-theme', 'dark');
        themeIcon.className = 'fas fa-sun';
        localStorage.setItem('theme', 'dark');
        if (currentUser && currentUser.id) {
            fetch(`${API_BASE}/preferences`, { method:'PUT', headers:{'Content-Type':'application/json'}, credentials:'include', body: JSON.stringify({ theme: 'dark' }) }).catch(()=>{});
        }
    }
}

// Initialize theme from localStorage
function initializeTheme() {
    const savedTheme = localStorage.getItem('theme');
    const themeIcon = document.getElementById('themeIcon');
    
    if (savedTheme === 'dark') {
        document.body.setAttribute('data-theme', 'dark');
        if (themeIcon) themeIcon.className = 'fas fa-sun';
    } else {
        document.body.removeAttribute('data-theme');
        if (themeIcon) themeIcon.className = 'fas fa-moon';
    }
    // If logged in, prefer server-stored preference
    if (currentUser && currentUser.id) {
        fetch(`${API_BASE}/preferences`, { credentials:'include' })
            .then(r=> r.ok ? r.json() : null)
            .then(prefs => {
                if (!prefs) return;
                if (prefs.theme === 'dark') {
                    document.body.setAttribute('data-theme', 'dark');
                    if (themeIcon) themeIcon.className = 'fas fa-sun';
                    localStorage.setItem('theme', 'dark');
                }
                if (prefs.theme === 'light') {
                    document.body.removeAttribute('data-theme');
                    if (themeIcon) themeIcon.className = 'fas fa-moon';
                    localStorage.setItem('theme', 'light');
                }
            }).catch(()=>{});
    }
}

// Initialize theme on page load
document.addEventListener('DOMContentLoaded', function() {
    initializeTheme();
});
