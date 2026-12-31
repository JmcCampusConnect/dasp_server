import re

from django.db import migrations

TRACKING_URL_PATTERN = re.compile(
    r"(?<![\w.-])(?:\{portal_url\}|https?://[^/\"'\s<>]+)?"
    r"/layout/my-requests/?(?![\w./-])"
)


def update_email_tracking_urls(apps, schema_editor):
    template_model = apps.get_model("notifications", "NotificationTemplate")
    templates = template_model.objects.using(schema_editor.connection.alias)
    for template in (
        templates.filter(channel="EMAIL")
        .only("pk", "subject", "template_body")
        .iterator()
    ):
        subject = TRACKING_URL_PATTERN.sub("{portal_url}", template.subject)
        template_body = TRACKING_URL_PATTERN.sub("{portal_url}", template.template_body)
        if subject != template.subject or template_body != template.template_body:
            templates.filter(pk=template.pk).update(
                subject=subject,
                template_body=template_body,
            )


class Migration(migrations.Migration):
    dependencies = [  # noqa: RUF012
        ("notifications", "0016_common_request_tracking_url"),
    ]

    operations = [  # noqa: RUF012
        migrations.RunPython(
            update_email_tracking_urls,
            migrations.RunPython.noop,
        ),
    ]
