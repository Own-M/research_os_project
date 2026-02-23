Research OS - VS Code Setup & File Structure

VS Code e project ti open kore ekebare shuru theke setup korar jonn ei guide ti follow korun.

📁 1. Project File Formation (Architecture)

Apnar puro system er file structure hobe thik erokom:

research_os_project/
├── manage.py                  # Django er main command runner
├── .env                       # Environment variables (Database/Secret keys)
├── requirements.txt           # Python packages list
│
├── research_os/               # Main Project Settings Folder
│   ├── settings.py            # Core settings
│   ├── urls.py                # Main URLs routing
│   └── celery.py              # Background task config
│
├── users/                     # App 1: Identity & Auth (RBAC)
│   ├── models.py              # User, AuditLog models
│   └── views.py
│
├── academics/                 # App 2: Cohort & Cluster Engine
│   ├── models.py              # Cohort, Cluster, StudentProfile models
│   └── views.py
│
├── workflow/                  # App 3: Workflow & Milestone Engine
│   ├── models.py              # Stage, Submission, ReviewFeedback models
│   ├── api_workflow.py        # Brain of the OS (Custom logic)
│   └── tasks.py               # Celery background jobs
│
├── core/                      # App 4: Billing & Compliance
│   └── models.py              # Payment, Agreement models
│
└── templates/                 # Frontend UI (HTMX + Tailwind)
    ├── student_dashboard.html
    ├── supervisor_dashboard.html
    └── admin_dashboard.html


⚡ 2. Auto-Generate Commands (Sob file ek sathe toiri korar niyom)

VS Code open korun. Ekta notun folder (jemon: research_os_project) toiri kore VS Code e drag-and-drop korun.
Erpor VS Code er terminal open kore (Shortcut: `Ctrl + ``) nicher command gulo ek ek kore run korun:

Step A: Virtual Environment o Django Install kora

python -m venv venv
venv\Scripts\activate      # Windows er jonno
# source venv/bin/activate # Mac/Linux er jonno

pip install django djangorestframework celery redis psycopg2-binary django-environ


Step B: Main Project & Apps Create korar Magic Commands
Nicher command gulo run korle apnar file formation auto toiri hoye jabe:

# Main project toiri kora
django-admin startproject research_os .

# 4 ti core Apps toiri kora
python manage.py startapp users
python manage.py startapp academics
python manage.py startapp workflow
python manage.py startapp core

# Templates folder o extra custom file gulo toiri kora (Git Bash ba Mac/Linux e)
mkdir templates
touch .env requirements.txt workflow/api_workflow.py workflow/tasks.py research_os/celery.py


(Windows CMD/PowerShell e touch command kaj na korle file gulo VS Code er left sidebar theke manually Right-click > New File diye toiri kore nite paren).

🧩 3. Kon Code Kothay Rakhben? (Code to File Mapping)

Ami upore apnake je code gulo diyechi, segulo nicher file path onujayi paste korben:

1. Database Models (models.py)
Ami ekta boro models.py file diyechilam jeta 4 bhage bhag kora. Apni shei comment gulo dekhe code gulo split kore nicher file gulote rakhben:

# 1. IDENTITY & AUTHENTICATION er ongsho tuku -> users/models.py e rakhben.

# 2. COHORT & CLUSTER ENGINE er ongsho tuku -> academics/models.py e rakhben.

# 3. WORKFLOW & MILESTONE ENGINE er ongsho tuku -> workflow/models.py e rakhben.

# 4. BILLING & COMPLIANCE er ongsho tuku -> core/models.py e rakhben.





2. Frontend UIs (HTML Files)

Student Dashboard UI -> templates/student_dashboard.html file toiri kore shekhane paste korben.

Supervisor Dashboard UI -> templates/supervisor_dashboard.html file e paste korben.

Admin Dashboard UI -> templates/admin_dashboard.html file e paste korben.



3. Backend Logic & APIs

Backend API & State Machine (api_workflow.py) -> workflow/api_workflow.py file e paste korben.

Background Automation Tasks (tasks.py) -> workflow/tasks.py file e paste korben.

4. Project Setup Guide

Research OS README (README.md) -> Project er ekebare root folder e (jekhane manage.py ache) README.md namok file toiri kore paste korben.

🚀 4. VS Code e Kivabe Run Korben?

Code gulo paste korar por, system run korar jonno VS Code e 3 ti terminal panel lagbe (Celery o Django er jonno).

VS Code er terminal panel er top-right corner theke + ba Split Terminal icon e click kore 3 ti panel open korun. Protiti panel e venv active thakte hobe.

Terminal 1 (Django Server run korar jonno):

python manage.py makemigrations
python manage.py migrate
python manage.py runserver


Terminal 2 (Background Tasks / Celery Worker):

celery -A research_os worker -l info


Terminal 3 (Automated Cron Jobs / Celery Beat):

celery -A research_os beat -l info


Ekbar ei command gulo run hoye gele apnar browser e http://127.0.0.1:8000 e gele apnar Research OS live hoye jabe!