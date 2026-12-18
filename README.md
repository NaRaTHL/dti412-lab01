# DTI412 coursework

This repository contains Django coursework projects and supporting lab files.

## Lab 05: Django authentication, access control, and security

The `internships` app adds the Smart Internship System login flow shown in the
Lab 05 submission: account login, an authenticated welcome page, logout, Django
admin access, and the default `Admin`, `Lecturer`, and `Student` role groups.
Authentication uses Django's built-in session system and CSRF-protected forms.

### Run locally

1. Create and activate a Python virtual environment, then install Django 5.2.
2. Apply migrations and create an administrator account:

   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   ```

3. Create the starter role groups and start the development server:

   ```powershell
   python manage.py setup_roles
   python manage.py runserver
   ```

4. Visit `http://127.0.0.1:8000/` to log in, or
   `http://127.0.0.1:8000/admin/` for Django administration.

The PDF demonstrates a superuser and a successful login from the submitted
local environment. Create credentials locally; no passwords or database files
are included in this repository.

## Lab 06: REST API with Django REST Framework

The internship API supports listing, creating, reading, updating, and deleting
requests. The generic views serve the API. The explicit implementation for
comparison is in `internships/views_apiview.py`.

### Setup

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py setup_roles
python manage.py runserver
```

Use the browsable API at `http://127.0.0.1:8000/api/v1/internships/` and sign in
through `/api-auth/login/`. For local Postman requests, use Basic Auth with a
locally created account. Students can access their own requests. Staff can
access all requests. Status can be changed in Django admin.

### API requests

| Method | URL | Expected response |
| --- | --- | --- |
| GET | `/api/v1/internships/` | 200 and a JSON array |
| POST | `/api/v1/internships/` | 201 and the created request |
| GET | `/api/v1/internships/<id>/` | 200 and the request |
| PUT or PATCH | `/api/v1/internships/<id>/` | 200 and the updated request |
| DELETE | `/api/v1/internships/<id>/` | 204 with no content |

Example POST body

```json
{
  "company_name": "Example Company",
  "position": "Backend Intern",
  "start_date": "2027-01-10",
  "end_date": "2027-04-10"
}
```

Invalid data returns 400 and missing or inaccessible records return 404. The
serializer requires the start date to precede the end date. The response includes
the student's username, email and role. Filter the list with `?status=APPROVED`.

Import `postman/Lab06.postman_collection.json` into Postman. Set the collection
variables `username` and `password` to a local account and run the requests in
order. The create request saves its ID for the remaining requests. Keep credentials
local when exporting the collection. Capture the browsable API and the GET,
POST and DELETE responses for the classroom submission.

Run the automated checks with `python manage.py test internships`.
