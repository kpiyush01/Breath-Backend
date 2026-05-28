from django.db import models
from django.utils import timezone


class Tenant(models.Model):
    company_name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.company_name

    class Meta:
        ordering = ["-created_at"]


class DataSource(models.Model):
    SOURCE_CHOICES = [
        ("sap", "SAP"),
        ("utility", "Utility"),
        ("travel", "Travel"),
    ]

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="data_sources")
    source_type = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    upload_date = models.DateTimeField(auto_now_add=True)
    file_name = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.tenant.company_name} - {self.get_source_type_display()}"

    class Meta:
        ordering = ["-upload_date"]


class EmissionRecord(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    SCOPE_CHOICES = [
        ("scope1", "Scope 1"),
        ("scope2", "Scope 2"),
        ("scope3", "Scope 3"),
    ]

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="emission_records")
    source = models.ForeignKey(DataSource, on_delete=models.CASCADE, related_name="emission_records")
    scope = models.CharField(max_length=20, choices=SCOPE_CHOICES)
    category = models.CharField(max_length=100)
    raw_unit = models.CharField(max_length=50)
    normalized_unit = models.CharField(max_length=50)
    value = models.DecimalField(max_digits=15, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    is_suspicious = models.BooleanField(default=False)
    approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.tenant.company_name} - {self.category}"

    class Meta:
        ordering = ["-created_at"]


class AuditLog(models.Model):
    record = models.ForeignKey(
        EmissionRecord, on_delete=models.CASCADE, related_name="audit_logs"
    )
    action = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.record} - {self.action}"

    class Meta:
        ordering = ["-timestamp"]
