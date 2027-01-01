from django.db import migrations, models


def normalize_academic_department_stream(apps, schema_editor):
    AcademicDepartment = apps.get_model("departments", "AcademicDepartment")

    for department in AcademicDepartment.objects.filter(stream__iexact="Aided").iterator():
        canonical = AcademicDepartment.objects.filter(
            code__iexact=department.code,
            stream="AIDED",
        ).exclude(pk=department.pk).first()

        if canonical:
            try:
                Student = apps.get_model("students", "Student")
                Student.objects.filter(
                    academic_department_id=department
                ).update(academic_department_id=canonical)
            except LookupError:
                pass
            department.delete()
        else:
            department.stream = "AIDED"
            department.save(update_fields=["stream"])


def restore_aided_academic_department_stream(apps, schema_editor):
    AcademicDepartment = apps.get_model("departments", "AcademicDepartment")
    AcademicDepartment.objects.filter(stream="AIDED").update(stream="Aided")


class Migration(migrations.Migration):

    dependencies = [
        ("departments", "0005_rename_academic_department_status_to_is_active"),
    ]

    operations = [
        migrations.RunPython(
            normalize_academic_department_stream,
            restore_aided_academic_department_stream,
        ),
        migrations.AlterField(
            model_name="academicdepartment",
            name="stream",
            field=models.CharField(
                choices=[("SFM", "SFM"), ("SFW", "SFW"), ("AIDED", "Aided")],
                default="SFM",
                max_length=10,
            ),
        ),
    ]
