from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("services", "0004_servicefeecomponent"),
    ]

    operations = [
        migrations.RenameField(
            model_name="service",
            old_name="status",
            new_name="is_active",
        ),
    ]
