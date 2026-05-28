import csv
import io
from decimal import Decimal
from .models import EmissionRecord, AuditLog, DataSource, Tenant


def normalize_unit(unit):
    """Normalize unit to standard format"""
    unit_lower = unit.lower().strip()

    # Fuel units - normalize to liters
    fuel_units = ["liters", "liter", "l", "gallons", "gallon", "gal"]
    if unit_lower in fuel_units:
        return "liters"

    # Electricity units - normalize to kWh
    electricity_units = ["kwh", "kw-h", "kilowatt-hour", "kilowatts"]
    if unit_lower in electricity_units:
        return "kWh"

    # Travel units - normalize to km
    travel_units = ["km", "kilometer", "kilometers", "miles", "mi"]
    if unit_lower in travel_units:
        return "km"

    # Return as is if no match
    return unit


def convert_value(value, from_unit, to_unit):
    """Convert value from one unit to another"""
    from_unit = from_unit.lower().strip()
    to_unit = to_unit.lower().strip()

    # Gallons to liters conversion (1 gallon = 3.785 liters)
    if from_unit == "gallons" and to_unit == "liters":
        return Decimal(str(float(value) * 3.785))

    # Miles to km conversion (1 mile = 1.609 km)
    if from_unit == "miles" and to_unit == "km":
        return Decimal(str(float(value) * 1.609))

    # Return value as is if same unit or no conversion needed
    return Decimal(str(value))


def check_suspicious(category, value, unit):
    """Check if a record is suspicious based on thresholds"""
    category_lower = category.lower()
    unit_lower = unit.lower().strip()

    # Fuel consumption suspicious if > 10000 liters
    if "fuel" in category_lower and unit_lower in ["liters", "l"]:
        if float(value) > 10000:
            return True

    # Electricity consumption suspicious if > 50000 kWh
    if "electricity" in category_lower or "power" in category_lower:
        if unit_lower in ["kwh", "kw-h"]:
            if float(value) > 50000:
                return True

    # Travel distance suspicious if > 10000 km
    if "travel" in category_lower or "distance" in category_lower:
        if unit_lower in ["km", "kilometers"]:
            if float(value) > 10000:
                return True

    return False


def parse_csv_upload(file, tenant, source_type):
    """Parse CSV file and create emission records"""
    records_created = []
    errors = []

    try:
        # Decode the file
        file_content = file.read().decode("utf-8")
        csv_reader = csv.DictReader(io.StringIO(file_content))

        # Create data source
        data_source = DataSource.objects.create(
            tenant=tenant, source_type=source_type, file_name=file.name
        )

        for row_num, row in enumerate(csv_reader, 1):
            try:
                # Parse required fields
                category = row.get("category", "").strip()
                raw_unit = row.get("unit", "").strip()
                value = row.get("value", "").strip()
                scope = row.get("scope", "scope2").strip().lower()

                if not category or not value:
                    errors.append(f"Row {row_num}: Missing category or value")
                    continue

                # Normalize value
                try:
                    value = Decimal(value)
                except:
                    errors.append(f"Row {row_num}: Invalid value format")
                    continue

                # Normalize unit
                normalized_unit = normalize_unit(raw_unit)

                # Convert value if needed
                converted_value = convert_value(value, raw_unit, normalized_unit)

                # Check if suspicious
                is_suspicious = check_suspicious(category, converted_value, normalized_unit)

                # Create emission record
                record = EmissionRecord.objects.create(
                    tenant=tenant,
                    source=data_source,
                    scope=scope if scope in ["scope1", "scope2", "scope3"] else "scope2",
                    category=category,
                    raw_unit=raw_unit,
                    normalized_unit=normalized_unit,
                    value=converted_value,
                    is_suspicious=is_suspicious,
                    status="pending",
                )

                # Create audit log for creation
                AuditLog.objects.create(
                    record=record,
                    action="created",
                    details={
                        "source": source_type,
                        "file_name": file.name,
                        "original_value": str(value),
                        "original_unit": raw_unit,
                    },
                )

                records_created.append(record)

            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")

        return {"success": True, "records_created": len(records_created), "errors": errors}

    except Exception as e:
        return {
            "success": False,
            "records_created": 0,
            "errors": [f"File processing error: {str(e)}"],
        }


def approve_record(record, user_email=None):
    """Approve an emission record"""
    record.approved = True
    record.status = "approved"
    record.save()

    # Create audit log
    AuditLog.objects.create(
        record=record,
        action="approved",
        details={"approved_by": user_email or "system"},
    )

    return record
