from rest_framework import serializers

from .models import InAppNotification


class InAppNotificationSerializer(serializers.ModelSerializer):
    request_number = serializers.SerializerMethodField()

    class Meta:
        model = InAppNotification
        fields = [
            "id",
            "request_id",
            "request_number",
            "event_identifier",
            "category",
            "actor_name",
            "verb",
            "title",
            "status_label",
            "message",
            "requires_action",
            "read_at",
            "created_at",
        ]
        read_only_fields = fields

    def get_request_number(self, notification):
        if notification.request_id_id is None:
            return None
        return notification.request_id.request_number
