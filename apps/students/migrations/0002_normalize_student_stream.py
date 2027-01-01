from django.db import migrations


def normalize_student_stream(apps, schema_editor):
    Student = apps.get_model("students", "Student")
    Student.objects.filter(stream__iexact="Aided").update(stream="AIDED")


def restore_aided_student_stream(apps, schema_editor):
    Student = apps.get_model("students", "Student")
    Student.objects.filter(stream="AIDED").update(stream="Aided")


class Migration(migrations.Migration):

    dependencies = [
        ("departments", "0006_normalize_academic_department_stream"),
        ("students", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            normalize_student_stream,
            reverse_code=restore_aided_student_stream,
        ),
    ]
