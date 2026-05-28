from django.contrib import admin
from .models import Tenant, DataSource, EmissionRecord, AuditLog


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ["company_name", "created_at"]
    search_fields = ["company_name"]


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = ["tenant", "source_type", "upload_date"]
    list_filter = ["source_type", "upload_date"]
    search_fields = ["tenant__company_name"]


@admin.register(EmissionRecord)
class EmissionRecordAdmin(admin.ModelAdmin):
    list_display = ["tenant", "category", "scope", "value", "status", "is_suspicious", "approved"]
    list_filter = ["status", "is_suspicious", "approved", "scope", "created_at"]
    search_fields = ["tenant__company_name", "category"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ["record", "action", "timestamp"]
    list_filter = ["action", "timestamp"]
    search_fields = ["record__category", "action"]
    readonly_fields = ["timestamp"]
