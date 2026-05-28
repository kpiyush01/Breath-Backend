from django.db import migrations

def seed_tenant(apps, schema_editor):
    Tenant = apps.get_model('api', 'Tenant')
    Tenant.objects.get_or_create(id=1, defaults={'company_name': 'GreenCorp Industries'})

def remove_tenant(apps, schema_editor):
    Tenant = apps.get_model('api', 'Tenant')
    Tenant.objects.filter(id=1).delete()

class Migration(migrations.Migration):
    dependencies = [
        ('api', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_tenant, remove_tenant),
    ]
