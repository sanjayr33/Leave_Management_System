# 📋 Smart Leave Management System

A web-based leave management system built with **Python, Flask, HTML, CSS, and JavaScript** that enables students to apply for leave and faculty to approve/reject requests.

## ✨ Features

### Student Module
- 📝 Register and login as a student
- 📤 Apply for leave (Medical, Personal, Academic, Emergency)
- 📊 View dashboard with leave statistics
- 📜 Track leave history with status updates

### Faculty Module
- 🔐 Register and login as faculty
- 📋 View all pending leave requests
- ✅ Approve leave with optional remarks
- ❌ Reject leave with mandatory reason
- 🔍 Filter requests by status (Pending/Approved/Rejected/All)

### General
- 🔒 Secure authentication with hashed passwords
- 📱 Responsive design (Bootstrap 5)
- ⚡ Real-time day calculation on leave form
- 🎨 Modern UI with Font Awesome icons

## 🛠️ Tech Stack

| Layer       | Technology              |
|-------------|------------------------|
| Backend     | Python, Flask          |
| Database    | SQLite (SQLAlchemy ORM)|
| Frontend    | HTML5, CSS3, JavaScript|
| UI Framework| Bootstrap 5            |
| Icons       | Font Awesome 6         |
| Auth        | Flask-Login, Werkzeug  |

## 📁 Project Structure

```
Leave Management/
├── app.py                  # Main Flask application
├── config.py               # App configuration
├── models.py               # Database models
├── requirements.txt        # Python dependencies
├── static/
│   ├── css/
│   │   └── style.css       # Custom styles
│   └── js/
│       └── script.js       # Client-side scripts
└── templates/
    ├── base.html           # Base layout template
    ├── login.html          # Login page
    ├── register.html       # Registration page
    ├── student/
    │   ├── dashboard.html  # Student dashboard
    │   ├── apply_leave.html# Leave application form
    │   └── leave_history.html # Leave history
    └── faculty/
        ├── dashboard.html  # Faculty dashboard
        └── pending_requests.html # Manage requests
```

## 🚀 Setup & Installation

1. **Clone/Navigate to the project folder**
   ```bash
   cd "Leave Management"
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate     # Windows
   source venv/bin/activate  # macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open in browser**
   ```
   http://127.0.0.1:5000
   ```

## 📸 Screenshots

| Page | Description |
|------|-------------|
| Login | Role-based login (Student/Faculty) |
| Student Dashboard | Leave statistics & recent requests |
| Apply Leave | Form with auto date validation |
| Faculty Dashboard | Pending count & quick actions |
| Manage Requests | Approve/Reject with modals |

## 👤 Default Workflow

1. **Student registers** → Logs in → Applies for leave
2. **Faculty registers** → Logs in → Views pending requests → Approves/Rejects
3. **Student checks** dashboard/history for status updates

## 📄 License

This project is for educational purposes.

## ☁️ Hosting on GitHub

GitHub should be used as the code repository for this project. It cannot run the Flask backend by itself like a static site, so the usual setup is:

1. Push the project to a GitHub repository.
2. Connect that repository to a Python host such as Render.
3. Use GitHub for version control, collaboration, and deployment triggers.

### Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```

## ☁️ Deploying to Render

1. Create a new Web Service on Render and connect your Git repository.
2. Set the `Build Command` to:

```bash
pip install -r requirements.txt
```

3. Set the `Start Command` (or use a `Procfile`) to:

```bash
gunicorn app:app --log-file -
```

4. Add necessary environment variables in Render: `SECRET_KEY`, `DATABASE_URL` (if using a managed DB), and mail settings (`MAIL_SERVER`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_DEFAULT_SENDER`) as needed.

5. Deploy — Render will install dependencies and start the app using Gunicorn.

Tip: Use Render's managed PostgreSQL or provide a `DATABASE_URL` for production instead of the default SQLite file.
