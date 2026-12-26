# DTI412 Lab 07 | CRUD API and screenshot guide

## 1. Run the project

Open PowerShell in the folder containing manage.py. On this computer the folder is D:\DTI412.
The virtual environment, dependencies, and migrations are already set up here. On a fresh checkout, create a virtual environment with `python -m venv venv`, then run `.\venv\Scripts\python.exe -m pip install -r requirements.txt` and `.\venv\Scripts\python.exe manage.py migrate`.

```powershell
.\venv\Scripts\python.exe manage.py lab07_demo
.\venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Run the first command only once per demo account. Save the generated username, password and numeric profile ID privately. The account belongs to the Student group and has staff access for the decision endpoints. Keep the terminal running. For subsequent sessions only start the server.

## 2. Review Parts 1–4

1. In internships/models.py, StudentProfile links to one user. Each profile can have many InternshipRequest rows. The older Lab 06 route still uses the user account through the profile. Legacy profiles use placeholder GPA 0 and major Unspecified until populated.
2. In internships/serializers.py, send the numeric profile key as student. Read the expanded student_detail in responses. GPA must be at least 2.00 and end_date must come after start_date. A PATCH with one date uses the stored value of the other date.
3. In internships/views.py, the two ModelViewSets supply CRUD. select_related loads the profile and user with each request. Staff POST to approve or reject. Direct writes to status are ignored.
4. In internships/urls.py, DefaultRouter registers students and requests. training_system/urls.py already includes internships.urls.

## 3. Capture the API root

Open http://127.0.0.1:8000/api/v1/ in a browser. Use Windows + Shift + S and save the capture as 01-root.png.

**Screenshot 1** must show the address bar, API Root, HTTP 200 OK, students and requests. Capture the root before clicking a link.

## 4. Set up Postman Desktop

1. Import postman/Lab07.postman_collection.json and open the DTI412 Lab 07 collection.
2. Click the collection name, open Authorization, choose Basic Auth and enter the demo username and password. Save. Use a private workspace and keep credentials out of screenshots and Git.
3. In collection Variables, set studentId to the numeric profile ID printed in step 1. Leave requestId blank. Save. Each request inherits collection auth.
4. Open 01 and click Send. Check for 200 OK and the demo profile. Match its id, not its student_id string. If Postman returns a CSRF error, clear localhost cookies in Postman and use Basic Auth.
5. For every capture below, show the method, URL, response status and JSON together. Use Body instead of Authorization. Drag the divider up or zoom out if needed.

## 5. Send one request at a time

| Request | Expected result | Capture before moving on |
| --- | --- | --- |
| 02 Create | 201 Created | **Screenshot 2** as 02-created.png. Include the returned id, student_detail and PENDING. |
| 03 Invalid dates | 400 Bad Request | **Screenshot 3** as 03-dates.png. Show equal dates and the end_date error. This is intentional. |
| 04 Approve | 200 OK | **Screenshot 4** as 04-approved.png. Show /approve/, the success message and APPROVED in data.status. |

02 automatically stores the top-level response id in requestId. If 04 returns 404, check that variable against the id from 02. To display a numeric URL for 04, replace {{requestId}} in its address with that number. The approval body is empty.

**Check all four images before continuing.** The remaining requests change and delete the demo record. Run them on the newly created request only.

| Request | Expected result |
| --- | --- |
| 05 List and 06 Retrieve | 200 OK for both |
| 07 Filter and search | 200 OK with approved TechCorp requests |
| 08 PUT and 09 PATCH | 200 OK with changed positions |
| 10 Nested update | 200 OK with Software Engineering in student_detail.major |
| 11 Reject | 200 OK with REJECTED |
| 12 Delete | 204 No Content and an empty body |
| 13 Confirm deletion | 404 Not Found |

## 6. Take-home challenges

- A. For nested creation use a Student group account without a profile. Duplicate 02 and replace the student property with `"profile": {"student_id": "DTI-NEW", "gpa": "3.50", "major": "IT"}` using a unique student ID. Keep the company, position and dates. Request 10 demonstrates nested editing.
- B. Request 07 combines ?status=APPROVED&search=TechCorp.
- C. internships/permissions.py allows authenticated reads and limits writes to students on their own records. Staff handle approval and rejection. Run `.\venv\Scripts\python.exe manage.py test internships` to check permissions and CRUD.

## 7. Submit

Check the four images for readable text and hidden credentials. Review git status. The commands below target the Lab 07 files on the current main branch. Check the staged list before committing, especially if you have other work.

```powershell
git add internships/models.py internships/admin.py internships/migrations/0002_student_profiles.py internships/serializers.py internships/views.py internships/views_apiview.py internships/urls.py internships/permissions.py internships/management/commands/lab07_demo.py internships/tests.py internships/test_lab07.py training_system/settings.py requirements.txt
git diff --cached --stat
git commit -m "Implement Lab 07 student profiles, validation, viewsets and router"
git add postman/Lab07.postman_collection.json Lab07.md
git commit -m "Add Lab 07 Postman checks and screenshot guide"
git push origin main
```

Verify the files appear on GitHub, then submit the repository URL and four screenshots to the course LMS. Page 1 lists Parts 1–5 as due before midnight on the lab day and the advanced challenges as due January 9, 2027. Check the LMS for the exact lab-day date.
