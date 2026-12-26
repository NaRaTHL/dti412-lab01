from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = 'internships'

router = DefaultRouter()
router.register('students', views.StudentProfileViewSet, basename='student')
router.register('requests', views.InternshipRequestViewSet, basename='internship-request')

urlpatterns = [
    path('api/v1/', include(router.urls)),
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path('api/v1/internships/', views.InternshipRequestListCreateView.as_view(), name='internship-list-create'),
    path('api/v1/internships/<int:pk>/', views.InternshipRequestDetailView.as_view(), name='internship-detail'),
]
