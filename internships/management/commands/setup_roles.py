from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Create the default Smart Internship System role groups.'

    role_names = ('Admin', 'Lecturer', 'Student')

    def handle(self, *args, **options):
        for name in self.role_names:
            group, created = Group.objects.get_or_create(name=name)
            action = 'Created' if created else 'Already exists'
            self.stdout.write(f'{action}: {group.name}')
