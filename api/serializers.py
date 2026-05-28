from rest_framework import serializers
from .models import Tenant, DataSource, EmissionRecord, AuditLog


class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = ["id", "company_name", "created_at", "updated_at"]


class DataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = ["id", "tenant", "source_type", "upload_date", "file_name"]


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = ["id", "record", "action", "timestamp", "details"]


class EmissionRecordSerializer(serializers.ModelSerializer):
    audit_logs = AuditLogSerializer(many=True, read_only=True)
    source_type = serializers.CharField(source="source.get_source_type_display", read_only=True)
    tenant_name = serializers.CharField(source="tenant.company_name", read_only=True)

    class Meta:
        model = EmissionRecord
        fields = [
            "id",
            "tenant",
            "tenant_name",
            "source",
            "source_type",
            "scope",
            "category",
            "raw_unit",
            "normalized_unit",
            "value",
            "status",
            "is_suspicious",
            "approved",
            "created_at",
            "updated_at",
            "audit_logs",
        ]
        read_only_fields = ["created_at", "updated_at", "audit_logs"]


class EmissionRecordListSerializer(serializers.ModelSerializer):
    source_type = serializers.CharField(source="source.get_source_type_display", read_only=True)
    tenant_name = serializers.CharField(source="tenant.company_name", read_only=True)

    class Meta:
        model = EmissionRecord
        fields = [
            "id",
            "tenant",
            "tenant_name",
            "source",
            "source_type",
            "scope",
            "category",
            "raw_unit",
            "normalized_unit",
            "value",
            "status",
            "is_suspicious",
            "approved",
            "created_at",
        ]
