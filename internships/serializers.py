from decimal import Decimal

from django.db import transaction
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from .models import InternshipRequest, StudentProfile


def legacy_profile(user):
    return StudentProfile.objects.get_or_create(
        user=user, defaults={'student_id': f'legacy-{user.pk}', 'major': 'Unspecified', 'gpa': 0}
    )[0]


class StudentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = StudentProfile
        fields = ['id', 'student_id', 'full_name', 'email', 'gpa', 'major']

    def validate_gpa(self, value):
        if value < 2:
            raise serializers.ValidationError('GPA must be at least 2.00 to apply for an internship.')
        return value

    def validate(self, attrs):
        if not self.instance and hasattr(self.context['request'].user, 'student_profile'):
            raise serializers.ValidationError('You already have a profile.')
        return attrs


class InternshipRequestSerializer(serializers.ModelSerializer):
    student_detail = StudentProfileSerializer(source='student', read_only=True)
    profile = serializers.DictField(write_only=True, required=False)

    class Meta:
        model = InternshipRequest
        fields = ['id', 'student', 'student_detail', 'profile', 'company_name', 'position',
                  'start_date', 'end_date', 'status', 'created_at']
        read_only_fields = ['status', 'created_at']
        extra_kwargs = {'student': {'required': False}}

    def validate(self, attrs):
        user = self.context['request'].user
        student = attrs.get('student', getattr(self.instance, 'student', None))
        if 'profile' in attrs:
            if 'student' in attrs:
                raise serializers.ValidationError('Send either student or profile.')
            student = getattr(user, 'student_profile', None)
            nested = StudentProfileSerializer(student, data=attrs['profile'],
                                              partial=bool(student), context=self.context)
            if not nested.is_valid():
                raise serializers.ValidationError({'profile': nested.errors})
            if student and Decimal(nested.validated_data.get('gpa', student.gpa)) < 2:
                raise serializers.ValidationError({'profile': 'GPA must be at least 2.00.'})
            attrs['profile'] = nested.validated_data
        elif not student:
            raise serializers.ValidationError({'student': 'Provide a student ID or nested profile.'})
        elif student.user_id != user.pk:
            raise PermissionDenied('Use your own student profile.')
        elif student.gpa < 2:
            raise serializers.ValidationError({'student': 'GPA must be at least 2.00.'})

        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and end <= start:
            raise serializers.ValidationError({'end_date': 'End date must be strictly after the start date.'})
        return attrs

    def save_profile(self, data):
        if 'profile' in data:
            data['student'], _ = StudentProfile.objects.update_or_create(
                user=self.context['request'].user, defaults=data.pop('profile')
            )

    @transaction.atomic
    def create(self, validated_data):
        self.save_profile(validated_data)
        return super().create(validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        self.save_profile(validated_data)
        return super().update(instance, validated_data)


class StudentSerializer(serializers.Serializer):
    username = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    role = serializers.SerializerMethodField()

    def get_role(self, user):
        if user.is_superuser:
            return 'Admin'
        return ', '.join(group.name for group in user.groups.all().order_by('name')) or 'Student'


class LegacyRequestSerializer(serializers.ModelSerializer):
    student = StudentSerializer(source='student.user', read_only=True)

    class Meta:
        model = InternshipRequest
        fields = ['id', 'student', 'company_name', 'position', 'start_date',
                  'end_date', 'status', 'created_at']
        read_only_fields = ['id', 'status', 'created_at']

    def validate(self, attrs):
        instance = self.instance
        start = attrs.get('start_date', getattr(instance, 'start_date', None))
        end = attrs.get('end_date', getattr(instance, 'end_date', None))
        if start and end and start >= end:
            raise serializers.ValidationError({'end_date': 'End date must be after start date.'})
        return attrs
