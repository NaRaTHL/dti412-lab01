from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, IsAuthenticated

from .models import InternshipRequest, StudentProfile
from .permissions import IsStudentOrReadOnly
from .serializers import (InternshipRequestSerializer, LegacyRequestSerializer,
                          StudentProfileSerializer, legacy_profile)


class InternshipLoginView(LoginView):
    template_name = 'internships/login.html'
    redirect_authenticated_user = True


def login_view(request):
    return InternshipLoginView.as_view()(request)


@login_required
def dashboard_view(request):
    return render(request, 'internships/dashboard.html')


@login_required
def logout_view(request):
    if request.method != 'POST':
        return redirect('internships:dashboard')
    logout(request)
    return redirect('internships:login')


class InternshipAccessMixin:
    serializer_class = LegacyRequestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = InternshipRequest.objects.select_related('student__user').prefetch_related('student__user__groups')
        if not self.request.user.is_staff:
            queryset = queryset.filter(student__user=self.request.user)
        return queryset


class InternshipRequestListCreateView(InternshipAccessMixin, generics.ListCreateAPIView):
    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.query_params.get('status')
        return queryset.filter(status=status) if status else queryset

    def perform_create(self, serializer):
        serializer.save(student=legacy_profile(self.request.user))


class InternshipRequestDetailView(InternshipAccessMixin, generics.RetrieveUpdateDestroyAPIView):
    pass


class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.select_related('user')
    serializer_class = StudentProfileSerializer
    permission_classes = [IsStudentOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class InternshipRequestViewSet(viewsets.ModelViewSet):
    queryset = InternshipRequest.objects.select_related('student__user')
    serializer_class = InternshipRequestSerializer
    permission_classes = [IsStudentOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status']
    search_fields = ['company_name']

    def decide(self, decision):
        item = self.get_object()
        item.status = decision
        item.save(update_fields=['status'])
        return Response({
            'message': f'Internship request successfully {decision.lower()}.',
            'data': self.get_serializer(item).data,
        })

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def approve(self, request, pk=None):
        return self.decide('APPROVED')

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def reject(self, request, pk=None):
        return self.decide('REJECTED')
