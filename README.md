# Barangay AID System

A modern, responsive, and beautiful web-based Barangay ID Request and Resident Management System. Built with **Django** and a custom **glassmorphism** design system using Vanilla CSS.

---

## 🚀 Features

### 1. Resident Management
* **Register Residents**: Easily register residents with core personal details (First Name, Middle Name, Last Name, Suffix, Birthdate, and Address).
* **Searchable Dashboard**: Look up residents instantly using names or address fragments.
* **Detailed Profiles**: View comprehensive resident details, historical requests, and status changes.
* **Edit/Delete Actions**: Keep database records accurate and clean.

### 2. ID Request Workflow
* **Code Generator**: Automatic collision-resistant request codes (e.g., `BAR-<resident_pk>-<random_hex>`).
* **Request Stages**: Track the full lifecycle of an ID request:
  - `Submitted` ➡️ `In Review` ➡️ `Approved` / `Rejected` ➡️ `Issued`
* **Official Actions**: Review notes can be appended by staff during the approval or rejection process.
* **Cancel/Delete Requests**: Residents can cancel/delete requests if they are still in `Submitted` or `In Review`.

### 3. Role-Based Access Control (RBAC)
* **Resident/Standard User**: Register residents and request IDs.
* **Staff/Barangay Official**: Review, approve, reject, and issue IDs, adding official review notes.

### 4. Modern Glassmorphic UI
* Sleek dark mode design.
* Dynamic gradients, hover highlights, and fade-in animations.
* Responsive layouts optimized for both desktop and mobile screens.

---

## 🛠️ Tech Stack
* **Backend**: Django 6.0 (Python)
* **Frontend**: HTML5, Vanilla CSS3 (custom CSS variables & flex/grid layout)
* **Database**: SQLite3

---

## 📦 Directory Structure

```
BarangayAIdSystem/
│
├── barangayaidsystem/         # Django Project configuration
│   ├── barangayaidsystem/
│   │   ├── settings.py        # Django settings file
│   │   └── urls.py            # Main URL routing definitions
│   └── manage.py              # Command-line utility
│
├── core/                      # Application app folder
│   ├── models.py              # DB models (Resident, IDRequest)
│   ├── views.py               # View logic & workflow transitions
│   ├── forms.py               # Form classes (SignUp, Resident, IDRequest)
│   ├── urls.py                # App routing
│   ├── templates/             # HTML templates (dashboard, forms, registration)
│   └── static/core/css/       # Custom Glassmorphic stylesheet (style.css)
│
├── .gitignore                 # Files excluded from git
└── README.md                  # System documentation
```

---

## ⚙️ Quick Start & Setup

### Prerequisites
Make sure you have **Python 3.10+** installed on your machine.

### Installation

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/NiceGuy33/Barangay_aid_system.git
   cd Barangay_aid_system
   ```

2. **Set up Virtual Environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate the Virtual Environment**:
   * **Windows (PowerShell)**:
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   * **macOS/Linux**:
     ```bash
     source .venv/bin/activate
     ```

4. **Install Dependencies**:
   Ensure Django and other dependencies are installed:
   ```bash
   pip install -r requirements.txt
   ```
   *(If `requirements.txt` is not available, run `pip install django`)*

5. **Run Database Migrations**:
   ```bash
   python barangayaidsystem/manage.py migrate
   ```

6. **Create an Admin/Staff Account**:
   To access the official review, approve, and issue workflows, create a superuser:
   ```bash
   python barangayaidsystem/manage.py createsuperuser
   ```

7. **Run the Development Server**:
   ```bash
   python barangayaidsystem/manage.py runserver
   ```
   Open **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)** in your web browser.

---

## 🧪 Running Tests
Verify system status and component logic:
```bash
python barangayaidsystem/manage.py test core
```
