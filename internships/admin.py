from django.contrib import admin

from .models import InternshipRequest, StudentProfile

admin.site.register(StudentProfile)


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'position', 'student', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('company_name', 'position', 'student__user__username')
