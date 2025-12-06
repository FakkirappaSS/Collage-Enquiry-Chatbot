# KLEIT ChatBot – Major Project Documentation

A modern single-page web app that provides instant answers via chat, curated FAQs, student self‑service tools, and admin content management for KLE Institute of Technology. Built with HTML/CSS/JavaScript and designed for easy backend integration.

## 1) Problem Statement
Students and staff rely on scattered sources (notices, sites, emails). The goal is to centralize answers and workflows with a responsive, accessible interface and real‑time updates.

## 2) Objectives
- Instant assistance through chat and searchable FAQs
- Student dashboards for courses, registrations, grades, attendance, documents, events
- Admin tools for notifications and academic data management
- Robust dark/light theming, responsive design, and clean UX

## 3) System Overview
- Frontend SPA (no framework required)
- Networking via Fetch API; optional Socket.IO client for real‑time events
- Theming with CSS variables (`:root` and `[data-theme="dark"]`)
- Notification dropdown rendered via a portal (appended to `document.body`) to avoid clipping/overflow issues

## 4) Features
- Chat assistant: user/bot bubbles, typing indicator, link parsing, animations
- FAQs: search + category filters, admin add/edit
- Student dashboard: cards for courses, grades, attendance, documents, events
- Admin dashboard: send notifications, manage courses/grades/attendance/documents/events, analytics
- Profile modal, login/register, role‑based UI (student/admin)

## 5) Architecture Overview
- UI (index.html, style.css, app.js)
- Optional Backend (REST + Socket.IO)
- Database (e.g., MySQL/PostgreSQL)

Data Flow: UI → Fetch/Socket → API → DB → Socket broadcast → UI updates

## 6) Tech Stack
- HTML5, CSS3, JavaScript (ES6)
- Font Awesome (icons)
- Socket.IO client (CDN, optional)

## 7) Project Structure
```
frontend/
  index.html
  style.css
  app.js
backend/ (optional)
  app.py (example)
  requirements.txt
```

## 8) Setup & Run (Frontend)
- Open `frontend/index.html` in Chrome, or serve via: `cd frontend && python -m http.server 8080`
- Toggle theme, login/register, explore Chat/FAQs/Student/Admin

## 9) Backend Integration (Illustrative)
- Replace API endpoints in `app.js` with your base URL
- Example resources: Auth, FAQs, Courses, Registrations, Grades, Attendance, Documents, Events, Notifications

## 10) Key UX Decisions
- Notification dropdown mounted to `document.body` to fix z‑index/overflow
- Borderless dark mode; depth through blur/shadows; high contrast for readability
- Focus rings via box‑shadow; consistent spacing and motion

## 11) Security Recommendations
- HTTPS; JWT/HTTP‑only cookies; RBAC (student/admin)
- Server‑side validation/sanitization; rate limiting for chat writes
- Signed URLs for file uploads

## 12) Testing
- Unit: DOM utils and small pure functions
- Integration: mock Fetch and Socket.IO events
- Visual: dark/light, responsiveness, keyboard navigation

## 13) Deployment
- Static hosting (Vercel/Netlify/S3+CloudFront)
- Configure API/Socket URLs via environment or constants

## 14) Demo Script (5–7 min)
1. Theme toggle → Login
2. Chat a query (fees/library) → typing indicator + answer links
3. FAQs: search/filter; add FAQ as admin
4. Student dashboard: browse cards and empty states
5. Admin dashboard: send notification; add a course; show analytics
6. Profile modal; responsive preview

## 15) Future Work
- LLM‑backed QA and FAQ retrieval ranking
- Push notifications and email digests
- Faculty/HOD roles; timetable and fees integration
- i18n and campus‑specific branding

---
This README complements the root README and the printable project brief in `docs/KLEIT_ChatBot_Project.html` (export as PDF).
