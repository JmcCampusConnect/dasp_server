import re

from django.db import migrations

REQUEST_TRACKING_URL_PATTERN = re.compile(r"/requests/my/\d+/?")


def update_email_tracking_urls(apps, schema_editor):
    template_model = apps.get_model("notifications", "NotificationTemplate")
    templates = template_model.objects.using(schema_editor.connection.alias)
    for template in templates.filter(channel="EMAIL").only(
        "pk", "subject", "template_body"
    ).iterator():
        subject = REQUEST_TRACKING_URL_PATTERN.sub(
            "/layout/my-requests",
            template.subject,
        )
        template_body = REQUEST_TRACKING_URL_PATTERN.sub(
            "/layout/my-requests",
            template.template_body,
        )
        if subject != template.subject or template_body != template.template_body:
            templates.filter(pk=template.pk).update(
                subject=subject,
                template_body=template_body,
            )


class Migration(migrations.Migration):
    dependencies = [  # noqa: RUF012
        ("notifications", "0015_remove_remarks_from_email_templates"),
    ]

    operations = [  # noqa: RUF012
        migrations.RunPython(
            update_email_tracking_urls,
            migrations.RunPython.noop,
        ),
    ]
