from django.contrib.auth.hashers import make_password
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import Role, User
from apps.departments.models import AcademicDepartment, ServiceDepartment
from apps.requests.models import Request, RequestFieldValue
from apps.services.models import Service, ServiceField
from apps.students.models import Student


class ConditionalLogicSerializerTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        student_role, _ = Role.objects.get_or_create(name="STUDENT")
        staff_role, _ = Role.objects.get_or_create(name="SERVICE_DEPT_STAFF")

        acad_dept, _ = AcademicDepartment.objects.get_or_create(
            code="MCA",
            defaults={
                "degree": "M.C.A.",
                "branch": "COMPUTER APPLICATIONS",
                "stream": "AIDED",
            },
        )
        svc_dept, _ = ServiceDepartment.objects.get_or_create(
            code="COE",
            defaults={"name": "Controller of Examinations"},
        )

        cls.student_user = User.objects.create(
            username="24MCA901",
            email="student901@example.com",
            password_hash=make_password("pass"),
            role_id=student_role,
            is_active=True,
        )
        cls.student = Student.objects.create(
            register_number="24MCA901",
            name="Test Student",
            user_id=cls.student_user,
            academic_department_id=acad_dept,
            mobile_number="9999999999",
            year_of_admission="2024",
            stream="AIDED",
        )

        cls.staff_user = User.objects.create(
            username="COE_TEST_STAFF",
            email="coestaff@example.com",
            password_hash=make_password("pass"),
            role_id=staff_role,
            service_department_id=svc_dept,
            is_active=True,
        )

        cls.service = Service.objects.create(
            code="TST-001",
            name="Test Conditional Service",
            service_department_id=svc_dept,
            base_fee=0,
            sla_days=5,
            is_active=True,
        )

        cls.purpose_field = ServiceField.objects.create(
            service_id=cls.service,
            field_label="Purpose",
            field_type="DROPDOWN",
            is_required=True,
            display_order=1,
            options_json=["Passport", "Other"],
            conditional_logic=None,
        )
        cls.other_field = ServiceField.objects.create(
            service_id=cls.service,
            field_label="Specify Other Purpose",
            field_type="TEXT",
            is_required=False,
            display_order=2,
            conditional_logic={
                "depends_on_field_id": cls.purpose_field.id,
                "operator": "equals",
                "value": "Other",
            },
        )
        cls.multi_rule_field = ServiceField.objects.create(
            service_id=cls.service,
            field_label="Extra Details",
            field_type="TEXT",
            is_required=False,
            display_order=3,
            conditional_logic=[
                {
                    "depends_on_field_id": cls.purpose_field.id,
                    "operator": "in",
                    "value": ["Other"],
                },
                {
                    "depends_on_field_id": cls.other_field.id,
                    "operator": "not_equals",
                    "value": "None",
                },
            ],
        )

        cls.request_obj = Request.objects.create(
            request_number="COE202690001",
            student_id=cls.student,
            service_id=cls.service,
            current_status="SUBMITTED",
        )
        RequestFieldValue.objects.create(
            request_id=cls.request_obj,
            field_id=cls.purpose_field,
            field_value="Passport",
        )
        RequestFieldValue.objects.create(
            request_id=cls.request_obj,
            field_id=cls.other_field,
            field_value="Stale hidden value",
        )
        RequestFieldValue.objects.create(
            request_id=cls.request_obj,
            field_id=cls.multi_rule_field,
            field_value=None,
        )

    def setUp(self):
        self.client = APIClient()

    def _assert_form_data_contains_conditional_logic(self, form_data, expected_keys):
        self.assertEqual(len(form_data), 3)
        by_field_id = {item["field_id"]: item for item in form_data}

        for item in form_data:
            for key in expected_keys:
                self.assertIn(key, item)

        self.assertIsNone(by_field_id[self.purpose_field.id]["conditional_logic"])
        self.assertEqual(
            by_field_id[self.other_field.id]["conditional_logic"],
            {
                "depends_on_field_id": self.purpose_field.id,
                "operator": "equals",
                "value": "Other",
            },
        )
        self.assertIsInstance(by_field_id[self.multi_rule_field.id]["conditional_logic"], list)
        self.assertEqual(len(by_field_id[self.multi_rule_field.id]["conditional_logic"]), 2)

    def test_my_request_detail_exposes_conditional_logic(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get(
            f"/api/requests/my/{self.request_obj.id}/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self._assert_form_data_contains_conditional_logic(
            response.data["form_data"],
            {"id", "field_id", "field_label", "field_type", "field_value", "display_order", "conditional_logic", "created_at"},
        )

    def test_student_request_detail_exposes_conditional_logic(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get(
            f"/api/requests/{self.request_obj.id}/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self._assert_form_data_contains_conditional_logic(
            response.data["form_data"],
            {"id", "field_id", "field_label", "field_type", "field_value", "display_order", "conditional_logic", "created_at"},
        )

    def test_department_queue_detail_exposes_conditional_logic(self):
        self.client.force_authenticate(user=self.staff_user)
        response = self.client.get(
            f"/api/department-queue/{self.request_obj.id}/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self._assert_form_data_contains_conditional_logic(
            response.data["form_data"],
            {"id", "field_id", "field_label", "field_type", "field_value", "display_order", "conditional_logic"},
        )
