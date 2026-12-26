"""Prepare a local, disposable lab account with both student and reviewer roles."""
import secrets

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from internships.models import StudentProfile


class Command(BaseCommand):
    help = 'Create a new local Lab 07 demo account for Postman.'

    @transaction.atomic
    def handle(self, **options):
        if not settings.DEBUG:
            raise CommandError('For local development only.')
        password = secrets.token_urlsafe(18)
        suffix = secrets.token_hex(4)
        user = get_user_model().objects.create_user(
            username=f'lab07_{suffix}', password=password, is_staff=True,
            first_name='Demo', last_name='Student', email='demo@example.com'
        )
        user.groups.add(Group.objects.get_or_create(name='Student')[0])
        profile = StudentProfile.objects.create(
            user=user, student_id=f'DTI-{suffix}', gpa='3.50', major='IT'
        )
        self.stdout.write(f'Username = {user.username}\nPassword = {password}\nStudent profile ID = {profile.pk}')
