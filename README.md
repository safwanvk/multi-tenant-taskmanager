# Multi-Tenant SaaS Task Management API

## Table of Contents
1. Project Overview
2. Tech Stack
3. Setup Instructions
4. Database Setup & Migrations
5. Running Multiple Servers
6. Celery Setup (Optional for Async Tasks)
7. API Documentation with Examples
8. Analytics & Reports
9. Testing Tenant Isolation
10. Architecture Diagram
11. Test Credentials

---

## Project Overview
This project is a **multi-tenant task management system** with **database-level isolation**.  
- Each organization has its **own database**.  
- Users access their organization's data through **organization-specific ports**.  
- The main admin can view all organization data but can only create/update in the main database.  
- Features include:  
  - Role-based permissions (`admin` / `member`)  
  - Soft delete for tasks  
  - Automatic audit logging (login/logout, CRUD actions, old/new value tracking, IP, timestamp)  
  - Analytics and CSV exports for tasks and audit logs  
  - Async processing for large exports via Celery  

---

## Tech Stack
- Python 3.11  
- Django 4.x  
- Django REST Framework  
- PostgreSQL  
- Celery + Redis (for async export tasks)  
- JWT Authentication  

---

## Setup Instructions

1. Clone the repository:
```bash
git clone git@github.com:safwanvk/multi-tenant-taskmanager.git
cd multi-tenant-taskmanager
```

2. Create a virtual environment and activate it:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

---

## Database Setup & Migrations

1. Create PostgreSQL databases:
```sql
CREATE DATABASE taskmanager_main;
CREATE DATABASE taskmanager_org_a;
CREATE DATABASE taskmanager_org_b;
```

2. Apply migrations for each database:
```bash
python manage.py migrate --database=default
python manage.py migrate --database=taskmanager_org_a
python manage.py migrate --database=taskmanager_org_b
```

3. Create superusers/admins (example):
```bash
python manage.py createsuperuser --database=default
python manage.py createsuperuser --database=taskmanager_org_a
python manage.py createsuperuser --database=taskmanager_org_b
```

---

## Running Multiple Servers
Run **different ports** for each organization:

```bash
# Terminal 1 - Main Database
python manage.py runserver 9000

# Terminal 2 - Organization A
python manage.py runserver 8000

# Terminal 3 - Organization B
python manage.py runserver 7000
```

---

## Celery Setup (Optional for Async Tasks)
Used for **exporting audit logs or large reports asynchronously**.

1. Start Redis server:
```bash
redis-server
```

2. Start Celery worker:
```bash
celery -A project worker -l info
```

3. Trigger async export via API:
```http
GET /api/export/audit-logs/
```
- Returns **CSV download link** when task completes.

---

### Authentication

**Register**
```bash
curl -X POST http://localhost:{{PORT}}/api/auth/register/ \
-H "Content-Type: application/json" \
-d '{"username":"member1","password":"Test@123","role":"member","organization":"org_a"}'
```

**Login**
```bash
curl -X POST http://localhost:{{PORT}}/api/auth/login/ \
-H "Content-Type: application/json" \
-d '{"username":"member1","password":"Test@123"}'
```
_Response:_
```json
{
  "token": "JWT_TOKEN",
  "user": {"username":"member1","role":"member","organization":"org_a"}
}
```

**Logout**
```bash
curl -X POST http://localhost:{{PORT}}/api/auth/logout/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

---

### Projects

**List Projects**
```bash
curl -X GET http://localhost:{{PORT}}/api/projects/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

**Create Project (Admin Only)**
```bash
curl -X POST http://localhost:{{PORT}}/api/projects/ \
-H "Authorization: Bearer {{JWT_TOKEN}}" \
-H "Content-Type: application/json" \
-d '{"name":"Project X","description":"Test Project","status":"active"}'
```

**Project Detail**
```bash
curl -X GET http://localhost:{{PORT}}/api/projects/1/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

**Update Project (Admin Only)**
```bash
curl -X PUT http://localhost:{{PORT}}/api/projects/1/ \
-H "Authorization: Bearer {{JWT_TOKEN}}" \
-H "Content-Type: application/json" \
-d '{"name":"Project X Updated","status":"archived"}'
```

**Delete Project (Admin Only)**
```bash
curl -X DELETE http://localhost:{{PORT}}/api/projects/1/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

**Project Stats**
```bash
curl -X GET http://localhost:{{PORT}}/api/projects/1/stats/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

---

### Tasks

**List Tasks**
```bash
curl -X GET "http://localhost:{{PORT}}/api/tasks/?status=todo&priority=high" \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

**Create Task**
```bash
curl -X POST http://localhost:{{PORT}}/api/tasks/ \
-H "Authorization: Bearer {{JWT_TOKEN}}" \
-H "Content-Type: application/json" \
-d '{"title":"Task 1","description":"Task desc","project":1,"priority":"high"}'
```

**Task Detail**
```bash
curl -X GET http://localhost:{{PORT}}/api/tasks/1/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

**Update Task**
```bash
curl -X PUT http://localhost:{{PORT}}/api/tasks/1/ \
-H "Authorization: Bearer {{JWT_TOKEN}}" \
-H "Content-Type: application/json" \
-d '{"status":"in_progress"}'
```

**Soft Delete Task**
```bash
curl -X DELETE http://localhost:{{PORT}}/api/tasks/1/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

**Assign Task (Admin Only)**
```bash
curl -X POST http://localhost:{{PORT}}/api/tasks/1/assign/ \
-H "Authorization: Bearer {{JWT_TOKEN}}" \
-H "Content-Type: application/json" \
-d '{"user_id":2}'
```

**Add Comment**
```bash
curl -X POST http://localhost:{{PORT}}/api/tasks/1/comments/ \
-H "Authorization: Bearer {{JWT_TOKEN}}" \
-H "Content-Type: application/json" \
-d '{"comment":"This is a comment"}'
```

**My Tasks**
```bash
curl -X GET http://localhost:{{PORT}}/api/tasks/my-tasks/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

**Export Tasks (Admin Only)**
```bash
curl -X GET http://localhost:{{PORT}}/api/export/tasks/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

---

### Analytics & Reports

**Dashboard**
```bash
curl -X GET http://localhost:{{PORT}}/api/analytics/dashboard/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

**User Productivity**
```bash
curl -X GET http://localhost:{{PORT}}/api/analytics/user-productivity/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

**View Audit Logs (Admin Only)**
```bash
curl -X GET http://localhost:{{PORT}}/api/audit-logs/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

**Export Audit Logs (Admin Only)**
```bash
curl -X GET http://localhost:{{PORT}}/api/export/audit-logs/ \
-H "Authorization: Bearer {{JWT_TOKEN}}"
```

---

## Testing Tenant Isolation
1. Log in as **Org A user** on port 8000 → verify only Org A data.  
2. Log in as **Org B user** on port 7000 → verify only Org B data.  
3. Log in as **Main admin** on port 9000 → can view all data but modifications only affect main DB.  
4. Use API requests or Django admin to confirm:  
   - No cross-organization access  
   - Audit logs track all actions  
   - Soft-deleted tasks not visible in lists  

---

## Architecture Diagram
```
[Client Browser]
       |
       v
 [Django REST API]
       |
  -----------------
  |       |       |
Port8000 Port7000 Port9000
  |       |       |
DB_A     DB_B     DB_Main
```

---
