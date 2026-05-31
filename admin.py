from django.contrib import admin
from .models import DemoRequest


@admin.register(DemoRequest)
class DemoRequestAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'work_email', 'created_at')
    search_fields = ('company_name', 'work_email')
    list_filter = ('created_at',)
    readonly_fields = ('created_at',)
