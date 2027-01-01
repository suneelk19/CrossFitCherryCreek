# CrossFit Cherry Creek – Fitness and Gym Management System

## Project Description

CrossFit Cherry Creek is a web-based fitness and gym management application developed using Python Django. Members can explore fitness programs, reserve classes, view workout details, and monitor their fitness progress. Trainers can manage training schedules, workout plans, and member performance. Administrators can manage members, trainers, fitness programs, and gym activities. The application provides a centralized platform for fitness management and improves interaction between members and trainers.

## Technologies Used

- Python
- Django
- SQLite
- HTML
- CSS
- Bootstrap
- JavaScript

## Project Structure

The project contains the following Django applications:

- core
- accounts
- members
- trainers
- programs
- schedules
- reservations
- attendance
- progress

The project also contains templates, static files and media folders.

## Week 1 – Project Initialization and Django Setup

- Created Django project CrossFitCherryCreek.
- Created the required Django applications.
- Configured Django settings, SQLite database and URL routing.
- Configured templates, static files and media folders.
- Created a reusable base template.
- Tested project setup and fixed errors.

## Week 2 – Public Website and Fitness Program Information

- Developed responsive header, navigation and footer.
- Created Home and About pages.
- Created Fitness Programs page.
- Created Class Schedules page.
- Created Trainer Introduction page.
- Created Contact page.
- Added gym information, opening hours and images.
- Added navigation links for membership and class reservations.
- Used Django template inheritance for reusable layouts.

## Installation and Setup

### 1. Clone Repository

```bash
git clone https://github.com/suneelk19/CrossFitCherryCreek.git
cd CrossFitCherryCreek
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Apply Migrations

```bash
python manage.py migrate
```

### 6. Start Development Server

```bash
python manage.py runserver
```

Open the website:

http://127.0.0.1:8000/
## Final Project Verification
Verified on: January 1, 2027
- Django system check passed.
- All 26 tests passed.
- GitHub repository synchronized.
