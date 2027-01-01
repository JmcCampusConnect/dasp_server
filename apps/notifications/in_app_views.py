from django.utils import timezone
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from common.pagination import StandardPagination
from .in_app_serializers import InAppNotificationSerializer
from .models import InAppNotification, InAppNotificationCategory


class InboxPagination(StandardPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class InAppNotificationViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = InAppNotificationSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = InboxPagination

    def get_queryset(self):
        queryset = InAppNotification.objects.filter(
            recipient_id=self.request.user
        ).select_related("request_id")

        category = self.request.query_params.get("category", "").strip().upper()
        if category:
            if category not in InAppNotificationCategory.values:
                raise ValidationError(
                    {"category": "Choose either DIRECT or UPDATE."}
                )
            queryset = queryset.filter(category=category)

        unread = self.request.query_params.get("unread")
        if unread is not None:
            normalized = unread.strip().lower()
            if normalized not in {"true", "false", "1", "0"}:
                raise ValidationError(
                    {"unread": "Use true or false to filter unread notifications."}
                )
            queryset = queryset.filter(
                read_at__isnull=normalized in {"true", "1"}
            )

        return queryset

    @action(detail=False, methods=["get"], url_path="unread-count")
    def unread_count(self, request):
        count = InAppNotification.objects.filter(
            recipient_id=request.user,
            read_at__isnull=True,
        ).count()
        return Response({"unread_count": count}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="read")
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        if notification.requires_action:
            raise ValidationError(
                {"detail": "This notification remains unread until its required action is completed."}
            )
        if notification.read_at is None:
            notification.read_at = timezone.now()
            notification.save(update_fields=["read_at"])
        return Response(
            self.get_serializer(notification).data,
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["post"], url_path="mark-all-read")
    def mark_all_read(self, request):
        updated_count = InAppNotification.objects.filter(
            recipient_id=request.user,
            read_at__isnull=True,
            requires_action=False,
        ).update(read_at=timezone.now())
        unread_count = InAppNotification.objects.filter(
            recipient_id=request.user,
            read_at__isnull=True,
        ).count()
        return Response(
            {"updated_count": updated_count, "unread_count": unread_count},
            status=status.HTTP_200_OK,
        )
