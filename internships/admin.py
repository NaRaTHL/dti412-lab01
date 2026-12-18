from django.contrib import admin

from .models import InternshipRequest


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'position', 'student', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('company_name', 'position', 'student__username')
