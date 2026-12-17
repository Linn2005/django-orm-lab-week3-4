# Django ORM Lab - Weeks 3-4

DTI412 Special Topic in Application Development.
Lab Assignment 3-4: Database Design, Django ORM, and Query Optimization.

A small **Training Management System** built with Django 5.x. It shows how
to design relational models, run migrations, configure the Django admin, and
optimize queries with the ORM.

## Data model

| Model | Purpose | Relationships |
|---|---|---|
| `Department` | Company department | 1 department has many employees |
| `Employee` | Staff member | Foreign key to `Department` |
| `Course` | Training course | Many-to-many with `Employee` through `TrainingRecord` |
| `TrainingRecord` | Enrollment (intermediate model) | Foreign keys to `Employee` and `Course`; stores status and score; unique per employee and course |

## Requirements

- Python 3.12 or newer
- Django 5.x (see `requirements.txt`)

## Setup (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python seed_data.py
python manage.py runserver
```

On macOS or Linux, activate the environment with `source venv/bin/activate`
and use `python3` where needed.

Then open <http://127.0.0.1:8000/admin/> and log in with your superuser.

## Project layout

```
.
├── manage.py
├── requirements.txt
├── seed_data.py              # sample departments, employees, courses, records
├── part4_q_objects.py        # Task 4.1  Q objects (AND / OR / NOT)
├── part4_f_expressions.py    # Task 4.2  F expressions (atomic updates)
├── part4_n_plus_1.py         # Task 4.3  select_related / prefetch_related
├── training_system/          # project configuration
└── core/                     # application: models, admin, migrations
```

## Part 4 scripts

Run them after `python seed_data.py`:

```powershell
python part4_q_objects.py
python part4_f_expressions.py     # gives IT staff a 10% raise each run
python part4_n_plus_1.py
```

Expected query counts for Task 4.3: **5** (unoptimized), **1**
(`select_related`), **2** (`prefetch_related`).

## Notes

- `db.sqlite3` and `venv/` are excluded by `.gitignore`.
- Part 6 (bonus challenge exercises): solutions and explanations are in `challenges.md`.
