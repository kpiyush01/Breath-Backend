from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"tenants", views.TenantViewSet)
router.register(r"data-sources", views.DataSourceViewSet, basename="data-source")
router.register(r"records", views.EmissionRecordViewSet, basename="record")
router.register(r"audit-logs", views.AuditLogViewSet, basename="audit-log")

urlpatterns = [
    path("", include(router.urls)),
    # CSV Upload endpoints
    path("upload/sap", views.DataSourceViewSet.as_view({"post": "upload_sap"}), name="upload-sap"),
    path(
        "upload/utility",
        views.DataSourceViewSet.as_view({"post": "upload_utility"}),
        name="upload-utility",
    ),
    path(
        "upload/travel",
        views.DataSourceViewSet.as_view({"post": "upload_travel"}),
        name="upload-travel",
    ),
    # Record approval
    path(
        "records/<int:pk>/approve",
        views.EmissionRecordViewSet.as_view({"put": "approve"}),
        name="approve-record",
    ),
    path(
        "record/<int:pk>/approve",
        views.EmissionRecordViewSet.as_view({"put": "approve"}),
        name="approve-record-singular",
    ),
    # Dashboard
    path(
        "dashboard",
        views.EmissionRecordViewSet.as_view({"get": "dashboard"}),
        name="dashboard",
    ),
    # Get records with filters
    path(
        "records/",
        views.EmissionRecordViewSet.as_view({"get": "records"}),
        name="get-records",
    ),
    path(
        "records",
        views.EmissionRecordViewSet.as_view({"get": "records"}),
        name="get-records-no-slash",
    ),
    # Get audit logs with filters
    path(
        "audit-logs/",
        views.AuditLogViewSet.as_view({"get": "audit_logs"}),
        name="get-audit-logs",
    ),
    path(
        "audit-logs",
        views.AuditLogViewSet.as_view({"get": "audit_logs"}),
        name="get-audit-logs-no-slash",
    ),
]
