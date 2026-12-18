from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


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
    serializer_class = InternshipRequestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = InternshipRequest.objects.select_related('student').prefetch_related('student__groups')
        if not self.request.user.is_staff:
            queryset = queryset.filter(student=self.request.user)
        return queryset


class InternshipRequestListCreateView(InternshipAccessMixin, generics.ListCreateAPIView):
    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.query_params.get('status')
        return queryset.filter(status=status) if status else queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


class InternshipRequestDetailView(InternshipAccessMixin, generics.RetrieveUpdateDestroyAPIView):
    pass
