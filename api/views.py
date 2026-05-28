from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.db.models import Count, Q, Sum
from .models import Tenant, EmissionRecord, AuditLog, DataSource
from .serializers import (
    TenantSerializer,
    EmissionRecordSerializer,
    EmissionRecordListSerializer,
    AuditLogSerializer,
    DataSourceSerializer,
)
from .utils import parse_csv_upload, approve_record


class TenantViewSet(viewsets.ModelViewSet):
    queryset = Tenant.objects.all()
    serializer_class = TenantSerializer


class DataSourceViewSet(viewsets.ModelViewSet):
    queryset = DataSource.objects.all()
    serializer_class = DataSourceSerializer
    parser_classes = (MultiPartParser, FormParser)

    @action(detail=False, methods=["post"])
    def upload_sap(self, request):
        """Upload SAP CSV file"""
        return self._handle_upload(request, "sap")

    @action(detail=False, methods=["post"])
    def upload_utility(self, request):
        """Upload Utility CSV file"""
        return self._handle_upload(request, "utility")

    @action(detail=False, methods=["post"])
    def upload_travel(self, request):
        """Upload Travel CSV file"""
        return self._handle_upload(request, "travel")

    def _handle_upload(self, request, source_type):
        """Handle CSV upload for different source types"""
        if "file" not in request.FILES:
            return Response({"error": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)

        file = request.FILES["file"]
        tenant_id = request.data.get("tenant_id")

        if not tenant_id:
            return Response({"error": "tenant_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            tenant = Tenant.objects.get(id=tenant_id)
        except Tenant.DoesNotExist:
            return Response({"error": "Tenant not found"}, status=status.HTTP_404_NOT_FOUND)

        result = parse_csv_upload(file, tenant, source_type)

        if result["success"]:
            return Response(
                {
                    "message": f"Successfully uploaded {result['records_created']} records",
                    "records_created": result["records_created"],
                    "errors": result["errors"],
                },
                status=status.HTTP_201_CREATED,
            )
        else:
            return Response(
                {"error": "Failed to process file", "errors": result["errors"]},
                status=status.HTTP_400_BAD_REQUEST,
            )


class EmissionRecordViewSet(viewsets.ModelViewSet):
    queryset = EmissionRecord.objects.all()
    serializer_class = EmissionRecordSerializer

    def get_serializer_class(self):
        if self.action == "list":
            return EmissionRecordListSerializer
        return EmissionRecordSerializer

    def get_queryset(self):
        queryset = self.queryset
        tenant_id = self.request.query_params.get("tenant_id")
        status_filter = self.request.query_params.get("status")
        is_suspicious = self.request.query_params.get("is_suspicious")

        if tenant_id:
            queryset = queryset.filter(tenant_id=tenant_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if is_suspicious:
            is_suspicious_bool = is_suspicious.lower() == "true"
            queryset = queryset.filter(is_suspicious=is_suspicious_bool)
        return queryset

    @action(detail=False, methods=["get"])
    def records(self, request):
        """Get all emission records with filters"""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["put"])
    def approve(self, request, pk=None):
        """Approve an emission record"""
        try:
            record = EmissionRecord.objects.get(id=pk)
            approve_record(record, request.data.get("email"))
            serializer = self.get_serializer(record)
            return Response(
                {"message": "Record approved successfully", "record": serializer.data},
                status=status.HTTP_200_OK,
            )
        except EmissionRecord.DoesNotExist:
            return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        """Get dashboard summary data"""
        tenant_id = request.query_params.get("tenant_id")

        queryset = self.queryset

        if tenant_id:
            queryset = queryset.filter(tenant_id=tenant_id)

        total_records = queryset.count()
        approved_count = queryset.filter(approved=True).count()
        pending_count = queryset.filter(status="pending").count()
        suspicious_count = queryset.filter(is_suspicious=True).count()

        # Get records by category
        records_by_category = (
            queryset.values("category").annotate(count=Count("id")).order_by("-count")[:5]
        )

        # Get records by status
        records_by_status = (
            queryset.values("status").annotate(count=Count("id")).order_by("status")
        )

        # Get records by scope
        records_by_scope = (
            queryset.values("scope").annotate(count=Count("id")).order_by("scope")
        )

        # Get total emissions by category
        total_emissions_by_category = (
            queryset.values("category").annotate(total=Sum("value")).order_by("-total")[:5]
        )

        return Response(
            {
                "total_records": total_records,
                "approved": approved_count,
                "pending": pending_count,
                "suspicious": suspicious_count,
                "records_by_category": list(records_by_category),
                "records_by_status": list(records_by_status),
                "records_by_scope": list(records_by_scope),
                "total_emissions_by_category": list(total_emissions_by_category),
            },
            status=status.HTTP_200_OK,
        )


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer

    def get_queryset(self):
        queryset = self.queryset
        record_id = self.request.query_params.get("record_id")
        tenant_id = self.request.query_params.get("tenant_id")

        if record_id:
            queryset = queryset.filter(record_id=record_id)
        if tenant_id:
            queryset = queryset.filter(record__tenant_id=tenant_id)
        return queryset

    @action(detail=False, methods=["get"])
    def audit_logs(self, request):
        """Get audit logs with filters"""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
