# Hospital Management System - Python Flask Frontend

## 1. Requirements
- Python 3.10 or newer
- MySQL Server and MySQL Workbench (or another MySQL client)
- Your `hospital_management_system` database and tables created from your SQL script

## 2. Configure application and database settings
Set these environment variables before running the app:
- `FLASK_SECRET_KEY`: a long, random value used to sign Flask sessions
- `DB_PASSWORD`: your MySQL password
- `DB_HOST` (optional): defaults to `localhost`
- `DB_USER` (optional): defaults to `root`
- `DB_NAME` (optional): defaults to `hospital_management_system`

In PowerShell, set them for the current terminal session:
```powershell
$env:FLASK_SECRET_KEY = "replace-with-a-long-random-value"
$env:DB_PASSWORD = "your-local-mysql-password"
```
Do not commit passwords or secret keys to source control.

## 3. Install packages (VS Code terminal)
Windows:
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
If PowerShell blocks activation, use Command Prompt:
```bat
venv\\Scripts\\activate.bat
```

## 4. Run
```powershell
python app.py
```
Open the local address printed in the terminal, usually http://127.0.0.1:5000

## 5. Notes about your SQL
- This frontend uses the hospital_management_system tables from your script.
- It uses the exact column spellings `chatrge_per_day` and `appointmant_time` because those are how they are named in your CREATE TABLE statements.
- Your `college_management.student4` trigger and `studentLog` table belong to a separate college database, so they are not part of this hospital frontend.
- The sample app displays database records and supports adding records. It does not implement edit/delete, authentication, or role permissions yet.
- Foreign-key fields in add forms accept numeric IDs. Make sure referenced patient, doctor, department, room, bill, or medicine IDs already exist.
