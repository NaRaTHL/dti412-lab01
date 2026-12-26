import base64
import json
from io import StringIO
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.test import override_settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APITestCase

from .models import StudentProfile


class Lab07Tests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='demo', is_staff=True)
        self.user.groups.add(Group.objects.create(name='Student'))
        self.client.force_authenticate(self.user)
        self.url = '/api/v1/requests/'
        self.body = dict(company_name='TechCorp', position='Intern',
                         start_date='2027-01-10', end_date='2027-04-10')
        self.profile = dict(student_id='DTI07', gpa='3.50', major='IT')

    @override_settings(DEBUG=True)
    def test_screenshot_sequence_and_crud(self):
        self.client.force_authenticate(None)
        root = self.client.get('/api/v1/', HTTP_ACCEPT='text/html')
        for link in ('students', 'requests'):
            self.assertContains(root, f'/api/v1/{link}/')
        output = StringIO()
        call_command('lab07_demo', stdout=output)
        username, password, pk = [line.split(' = ')[1] for line in output.getvalue().splitlines()]
        token = base64.b64encode(f'{username}:{password}'.encode()).decode()
        self.client.credentials(HTTP_AUTHORIZATION=f'Basic {token}')
        student = StudentProfile.objects.get(pk=pk)
        collection = Path(settings.BASE_DIR) / 'postman/Lab07.postman_collection.json'
        request_id = ''
        for item in json.loads(collection.read_text())['item']:
            req = item['request']
            path = req['url'].split(':8000')[1].replace('{{requestId}}', request_id)
            body = req.get('body', {}).get('raw', '').replace('{{studentId}}', str(student.pk))
            response = self.client.generic(req['method'], path, body, content_type='application/json')
            test = item['event'][0]['script']['exec'][0]
            self.assertIn(f'HTTP {response.status_code}', test, (item['name'], response.data))
            if response.status_code == 201:
                request_id = str(response.data['id'])
                self.assertEqual(response.data['student_detail']['student_id'], student.student_id)
            if response.status_code == 400:
                self.assertIn('end_date', response.data)
            if path.endswith('approve/'):
                self.assertEqual(response.data['data']['status'], 'APPROVED')
            if '?status=' in path:
                self.assertEqual(len(response.data), 1)
                self.assertEqual(self.client.get(self.url + '?search=absent').data, [])
                self.assertEqual(self.client.get(self.url + '?status=PENDING').data, [])
        student.refresh_from_db()
        self.assertEqual(student.major, 'Software Engineering')

    def test_nested_create_permissions_and_validation(self):
        self.user.is_staff = False
        payload = dict(self.body, profile=self.profile)
        bad = dict(payload, profile=dict(self.profile, gpa='1.99'))
        self.assertEqual(self.client.post(self.url, bad, format='json').status_code, 400)
        created = self.client.post(self.url, payload, format='json')
        self.assertEqual(created.status_code, 201, created.data)
        url = self.url + str(created.data['id']) + '/'
        self.assertEqual(self.client.post(url + 'approve/').status_code, 403)
        self.assertEqual(self.client.patch(url, {'end_date': '2026-12-31'}).status_code, 400)
        other = get_user_model().objects.create_user(username='other')
        self.client.force_authenticate(other)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.post(self.url, payload, format='json').status_code, 403)
        other.groups.add(Group.objects.get(name='Student'))
        self.assertEqual(self.client.delete(url).status_code, 403)
        forged = dict(self.body, student=created.data['student'])
        self.assertEqual(self.client.post(self.url, forged, format='json').status_code, 403)
