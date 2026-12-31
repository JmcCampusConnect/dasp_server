from django.db import migrations, models


def copy_status_to_is_active(apps, schema_editor):
    AcademicDepartment = apps.get_model("departments", "AcademicDepartment")
    for dept in AcademicDepartment.objects.all():
        raw_status = str(getattr(dept, "status", "") or "").strip().lower()
        dept.is_active = raw_status in ("active", "true", "1")
        dept.save(update_fields=["is_active"])


def copy_is_active_to_status(apps, schema_editor):
    AcademicDepartment = apps.get_model("departments", "AcademicDepartment")
    for dept in AcademicDepartment.objects.all():
        dept.status = "active" if dept.is_active else "inactive"
        dept.save(update_fields=["status"])


class Migration(migrations.Migration):

    dependencies = [
        ("departments", "0004_rename_status_to_is_active"),
    ]

    operations = [
        migrations.AddField(
            model_name="academicdepartment",
            name="is_active",
            field=models.BooleanField(default=True),
        ),
        migrations.RunPython(
            copy_status_to_is_active,
            reverse_code=copy_is_active_to_status,
        ),
        migrations.RemoveField(
            model_name="academicdepartment",
            name="status",
        ),
    ]
