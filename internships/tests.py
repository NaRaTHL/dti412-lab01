from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import InternshipRequest
from .serializers import legacy_profile


class AuthenticationFlowTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='intern',
            password='Safe-local-test-password-482!',
        )

    def test_login_and_dashboard_require_authentication(self):
        response = self.client.get(reverse('internships:dashboard'))
        self.assertRedirects(
            response,
            f"{reverse('internships:login')}?next={reverse('internships:dashboard')}",
        )

        response = self.client.post(reverse('internships:login'), {
            'username': 'intern',
            'password': 'Safe-local-test-password-482!',
        })
        self.assertRedirects(response, reverse('internships:dashboard'))

        response = self.client.get(reverse('internships:dashboard'))
        self.assertContains(response, 'Welcome, intern!')

    def test_logout_requires_post_and_ends_session(self):
        self.client.force_login(self.user)
        self.assertRedirects(
            self.client.get(reverse('internships:logout')),
            reverse('internships:dashboard'),
        )
        self.assertRedirects(
            self.client.post(reverse('internships:logout')),
            reverse('internships:login'),
        )
        self.assertNotIn('_auth_user_id', self.client.session)


class RoleSetupTests(TestCase):
    def test_setup_roles_command_is_repeatable(self):
        call_command('setup_roles', verbosity=0)
        call_command('setup_roles', verbosity=0)
        self.assertEqual(
            set(Group.objects.values_list('name', flat=True)),
            {'Admin', 'Lecturer', 'Student'},
        )


class InternshipAPITests(APITestCase):
    def setUp(self):
        self.student = get_user_model().objects.create_user(username='student', email='student@example.com')
        self.other = get_user_model().objects.create_user(username='other')
        self.client.force_authenticate(self.student)
        self.url = reverse('internships:internship-list-create')
        self.payload = {
            'company_name': 'Example Company', 'position': 'Backend Intern',
            'start_date': '2027-01-10', 'end_date': '2027-04-10',
        }

    def test_crud(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])
        response = self.client.post(self.url, self.payload, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['student']['username'], 'student')
        detail = reverse('internships:internship-detail', args=[response.data['id']])
        self.assertEqual(self.client.get(detail).status_code, 200)
        self.assertEqual(self.client.put(detail, {**self.payload, 'position': 'Developer'}, format='json').status_code, 200)
        self.assertEqual(self.client.patch(detail, {'position': 'Engineer'}, format='json').status_code, 200)
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(detail).status_code, 404)

    def test_validation_and_access(self):
        response = self.client.post(self.url, {**self.payload, 'end_date': '2027-01-10'}, format='json')
        self.assertEqual(response.status_code, 400)
        other_request = InternshipRequest.objects.create(student=legacy_profile(self.other), **self.payload)
        self.assertEqual(self.client.get(self.url).data, [])
        detail = reverse('internships:internship-detail', args=[other_request.pk])
        self.assertEqual(self.client.delete(detail).status_code, 404)
        self.client.force_authenticate(user=None)
        self.assertIn(self.client.get(self.url).status_code, (401, 403))

    def test_status_filter(self):
        InternshipRequest.objects.create(student=legacy_profile(self.student), **self.payload)
        self.assertEqual(len(self.client.get(self.url, {'status': 'PENDING'}).data), 1)
        self.assertEqual(self.client.get(self.url, {'status': 'APPROVED'}).data, [])
