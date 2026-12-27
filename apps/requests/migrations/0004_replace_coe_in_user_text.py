import re

from django.db import migrations

COE_TOKEN = re.compile(r"\bCOE\b", re.IGNORECASE)


def replace_service_text(value, department_name):
    if not value:
        return value
    if not department_name:
        raise ValueError("Cannot replace COE text without a service department name.")
    return COE_TOKEN.sub(lambda _match: f"Service {department_name}", value)


def replace_template_text(value):
    return COE_TOKEN.sub(lambda _match: "Service {dept_name}", value or "")


def update_coe_text(apps, schema_editor):
    database = schema_editor.connection.alias
    service_model = apps.get_model("services", "Service")
    request_field_value_model = apps.get_model("requests", "RequestFieldValue")
    workflow_history_model = apps.get_model("workflow", "WorkflowHistory")
    template_model = apps.get_model("notifications", "NotificationTemplate")

    services = service_model.objects.using(database).select_related(
        "service_department_id"
    ).filter(description__icontains="COE")
    for service in services.iterator():
        description = replace_service_text(
            service.description,
            service.service_department_id.name,
        )
        if description != service.description:
            service_model.objects.using(database).filter(pk=service.pk).update(
                description=description
            )

    field_values = request_field_value_model.objects.using(database).select_related(
        "request_id__service_id__service_department_id"
    ).filter(field_value__icontains="COE")
    for field_value in field_values.iterator():
        department_name = (
            field_value.request_id.service_id.service_department_id.name
        )
        updated_value = replace_service_text(
            field_value.field_value,
            department_name,
        )
        if updated_value != field_value.field_value:
            request_field_value_model.objects.using(database).filter(
                pk=field_value.pk
            ).update(field_value=updated_value)

    history_entries = workflow_history_model.objects.using(database).select_related(
        "request_id__service_id__service_department_id"
    ).filter(remarks__icontains="COE")
    for history_entry in history_entries.iterator():
        department_name = (
            history_entry.request_id.service_id.service_department_id.name
        )
        updated_remarks = replace_service_text(
            history_entry.remarks,
            department_name,
        )
        if updated_remarks != history_entry.remarks:
            workflow_history_model.objects.using(database).filter(
                pk=history_entry.pk
            ).update(remarks=updated_remarks)

    templates = template_model.objects.using(database).filter(
        channel="EMAIL"
    ).only("pk", "subject", "template_body")
    for template in templates.iterator():
        subject = replace_template_text(template.subject)
        template_body = replace_template_text(template.template_body)
        if subject != template.subject or template_body != template.template_body:
            template_model.objects.using(database).filter(pk=template.pk).update(
                subject=subject,
                template_body=template_body,
            )


class Migration(migrations.Migration):
    dependencies = [  # noqa: RUF012
        ("notifications", "0016_common_request_tracking_url"),
        ("requests", "0003_requestfeeline"),
    ]

    operations = [  # noqa: RUF012
        migrations.RunPython(update_coe_text, migrations.RunPython.noop),
    ]
