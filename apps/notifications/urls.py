from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .in_app_views import InAppNotificationViewSet
from .views import NotificationTemplateViewSet

router = DefaultRouter()
router.register("templates", NotificationTemplateViewSet, basename="notification-template")
router.register("inbox", InAppNotificationViewSet, basename="in-app-notification")

urlpatterns = [
    path("", include(router.urls)),
]
