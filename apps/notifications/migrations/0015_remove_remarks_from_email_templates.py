import re

from django.db import migrations

REMARKS_TOKEN = "{remarks}"
LABEL_AND_TOKEN = re.compile(
    r"(?:remarks|reason)\s*:\s*\{remarks\}",
    flags=re.IGNORECASE,
)
PARAGRAPH_PATTERN = re.compile(r"<p\b[^>]*>.*?</p\s*>", flags=re.IGNORECASE | re.DOTALL)
HTML_TAG_PATTERN = re.compile(r"<[^>]*>")
LABEL_ONLY = re.compile(r"\s*(?:remarks|reason)\s*:?\s*", flags=re.IGNORECASE)


def remove_remarks_placeholders(apps, schema_editor):
    template_model = apps.get_model("notifications", "NotificationTemplate")
    templates = template_model.objects.using(schema_editor.connection.alias)

    for template in templates.filter(channel="EMAIL").only(
        "pk", "subject", "template_body"
    ).iterator():
        subject = LABEL_AND_TOKEN.sub("", template.subject)
        subject = subject.replace(REMARKS_TOKEN, "")
        subject = re.sub(r" {2,}", " ", subject).strip()

        def clean_paragraph(match):
            paragraph = match.group(0)
            if REMARKS_TOKEN not in paragraph:
                return paragraph

            paragraph = LABEL_AND_TOKEN.sub("", paragraph)
            paragraph = paragraph.replace(REMARKS_TOKEN, "")
            paragraph = re.sub(r" {2,}", " ", paragraph)
            paragraph = re.sub(r" +(?=</)", "", paragraph)
            visible_text = HTML_TAG_PATTERN.sub("", paragraph)
            if not visible_text.strip() or LABEL_ONLY.fullmatch(visible_text):
                return ""
            return paragraph

        template_body = PARAGRAPH_PATTERN.sub(clean_paragraph, template.template_body)
        template_body = template_body.replace(REMARKS_TOKEN, "")
        if subject != template.subject or template_body != template.template_body:
            templates.filter(pk=template.pk).update(
                subject=subject,
                template_body=template_body,
            )


class Migration(migrations.Migration):
    dependencies = [  # noqa: RUF012
        ("notifications", "0014_individual_notification_template_bodies"),
    ]

    operations = [  # noqa: RUF012
        migrations.RunPython(
            remove_remarks_placeholders,
            migrations.RunPython.noop,
        ),
    ]
