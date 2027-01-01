from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from apps.departments.models import ServiceDepartment
from apps.services.models import Service


class ServiceDirectoryPublicIdentifierTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        department = ServiceDepartment.objects.create(
            code="PUBLIC-TEST",
            name="Public Test Department",
        )
        self.service = Service.objects.create(
            code="PUBLIC-001",
            name="Public Identifier Service",
            service_department_id=department,
        )

    def test_service_detail_can_be_retrieved_by_service_code(self):
        response = self.client.get(
            f"/api/services/service-directory/code/{self.service.code}/detail/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], self.service.code)

    def test_inactive_service_is_not_available_by_service_code(self):
        self.service.is_active = False
        self.service.save(update_fields=["is_active"])

        response = self.client.get(
            f"/api/services/service-directory/code/{self.service.code}/detail/"
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
