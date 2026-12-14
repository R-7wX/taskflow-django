# TaskFlow

A full-stack task management web application built with **Django**, **HTML/CSS**, and **SQLite**, featuring user authentication, sidebar task views, inline task creation, and due-date tracking.

## Features

- **User Authentication**: Registration, login, and logout powered by Django's authentication system.
- **Workspace Views**: Filter tasks by *All Tasks*, *Today & Overdue*, *Open*, *High Priority*, and *Completed*.
- **Task Management**: Inline quick-add bar, full edit form, one-click completion toggle, priority levels (`Low`, `Medium`, `High`), due dates, and clear-completed action.
- **Search & Filtering**: Search tasks by title or description and filter by priority.
- **Private Workspaces**: Task queries and mutations are scoped to the authenticated user.
- **Admin Interface**: Manage users and tasks via `/admin/`.

## Project Structure

```text
django-app/
├── config/             # Django project settings, WSGI/ASGI, and root URLs
├── core/               # Application models, forms, views, URLs, admin, and tests
├── static/
│   ├── css/style.css   # Application stylesheet
│   └── img/logo.svg    # Vector logo and favicon
├── templates/          # Base layout, landing page, workspace, and auth templates
├── manage.py
├── requirements.txt
└── README.md
```

## Local Setup (Windows PowerShell)

1. **Create and activate a virtual environment**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```
3. **Apply database migrations**:
   ```powershell
   python manage.py migrate
   ```
4. **Run the development server**:
   ```powershell
   python manage.py runserver
   ```
   Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

## Running Tests

```powershell
python manage.py test
```
