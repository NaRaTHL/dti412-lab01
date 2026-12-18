from django.urls import path

from . import views

app_name = 'internships'

urlpatterns = [
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path('api/v1/internships/', views.InternshipRequestListCreateView.as_view(), name='internship-list-create'),
    path('api/v1/internships/<int:pk>/', views.InternshipRequestDetailView.as_view(), name='internship-detail'),
]
