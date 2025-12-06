# KLEIT College Chatbot

A comprehensive college chatbot system with user authentication, FAQ management, real-time chat, and admin dashboard.

## Features

### Current Features
- **User Authentication**: Login/Register system with role-based access
- **Real-time Chat**: Socket.IO powered chat with the college bot
- **FAQ Management**: Browse and manage frequently asked questions
- **Admin Dashboard**: Analytics and enquiry management
- **Responsive Design**: Modern UI that works on all devices
- **Database Integration**: MySQL database with proper schema

### User Roles
- **Students**: Can chat with bot and browse FAQs
- **Faculty**: Same as students plus additional features
- **Admin**: Full access to all features including analytics and FAQ management

## Prerequisites

- Python 3.7+
- MySQL Server
- pip (Python package manager)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd college-chatbot
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r backend/requirements.txt
   ```

3. **Setup MySQL Database**
   - Make sure MySQL is running
   - Create a database (optional, the setup script will do this)
   - Update database credentials in `backend/app.py` if needed

4. **Run the setup script**
   ```bash
   python setup.py
   ```

## Running the Application

### Option 1: Using the setup script
```bash
python setup.py
```

### Option 2: Manual setup

1. **Start the backend server**
   ```bash
   cd backend
   python app.py
   ```
   The backend will run on `http://localhost:5000`

2. **Start the frontend server**
   ```bash
   cd frontend
   python -m http.server 8080
   ```
   The frontend will run on `http://localhost:8080`

3. **Open your browser**
   Navigate to `http://localhost:8080`

## Default Admin Account

The system comes with a default admin account:
- **Username**: admin
- **Password**: admin123
- **Email**: admin@kleit.ac.in

## API Endpoints

### Authentication
- `POST /api/login` - User login
- `POST /api/register` - User registration
- `GET /api/logout` - User logout

### FAQs
- `GET /api/faqs` - Get all FAQs
- `GET /api/faqs?category=<category>` - Get FAQs by category
- `POST /api/faqs` - Add new FAQ (admin only)

### Analytics (Admin Only)
- `GET /api/analytics` - Get system analytics
- `GET /api/enquiries` - Get all enquiries
- `PUT /api/enquiries/<id>` - Update enquiry status

### WebSocket Events
- `user_message` - Send message to bot
- `bot_reply` - Receive bot response
- `session_created` - Chat session created

## Database Schema

The application uses the following main tables:
- `users` - User accounts and authentication
- `faqs` - Frequently asked questions
- `enquiries` - Chat enquiries and responses
- `chat_sessions` - Chat session tracking
- `chat_messages` - Individual chat messages
- `documents` - File uploads (future feature)
- `notifications` - User notifications (future feature)

## Configuration

### Backend Configuration
Update the following in `backend/app.py`:
- Database connection details
- Email settings for notifications
- Secret key for sessions

### Frontend Configuration
Update the API base URL in `frontend/app.js` if needed:
```javascript
const API_BASE = 'http://localhost:5000/api';
```

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Make sure MySQL is running
   - Check database credentials in `backend/app.py`
   - Run the setup script to initialize the database

2. **CORS Errors**
   - The backend includes CORS support
   - Make sure you're accessing the frontend from the correct port

3. **Socket.IO Connection Issues**
   - Check that the backend is running on port 5000
   - Ensure no firewall is blocking the connection

4. **Import Errors**
   - Make sure all dependencies are installed: `pip install -r backend/requirements.txt`

### Logs
- Backend logs are displayed in the console
- Check the browser console for frontend errors

## Development

### Project Structure
```
college-chatbot/
├── backend/
│   ├── app.py              # Main Flask application
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── index.html          # Main HTML file
│   ├── app.js              # JavaScript application
│   └── style.css           # CSS styles
├── database/
│   └── schema.sql          # Database schema
├── setup.py                # Setup script
└── README.md               # This file
```

### Adding New Features
1. Backend: Add new routes in `backend/app.py`
2. Frontend: Update `frontend/app.js` and `frontend/index.html`
3. Database: Update `database/schema.sql` if needed
4. Styling: Update `frontend/style.css`

## License

This project is for educational purposes.

## Support

For issues and questions, please check the troubleshooting section above or create an issue in the repository. 