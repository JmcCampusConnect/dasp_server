# DIGITAL ACADEMIC SERVICES PLATFORM

**API Design & Documentation**

Document 4 of 6 — REST API Specification

Version 1.0

Prepared: July 2026

Style: RESTful JSON over HTTPS, OpenAPI 3.0 compatible

## 1. API Conventions

- Base URL: https://api.dasp.\<institution\>.edu/v1/

- Format: JSON request/response bodies; Content-Type: application/json (multipart/form-data for file uploads).

- Authentication: Bearer JWT in the Authorization header, except OTP request/verify and login endpoints.

- Pagination: cursor-agnostic offset pagination via ?page= and ?page_size= query params, response wrapped as {count, next, previous, results}.

- Filtering/Sorting: query params, e.g., ?status=UNDER_VERIFICATION&ordering=-created_at.

- Errors: consistent JSON error envelope (Section 8).

- Versioning: URI-based (/v1/); breaking changes ship under /v2/ rather than mutating /v1/.

## 2. Authentication Endpoints

| **Method & Path**              | **Description**                                                       | **Auth** |
|--------------------------------|-----------------------------------------------------------------------|----------|
| POST /auth/student/otp/request | Send OTP to a student's registered mobile/email given register_number | Public   |
| POST /auth/student/otp/verify  | Verify OTP, returns access + refresh JWT                              | Public   |
| POST /auth/staff/login         | Username/password login for staff, dept admins, system admins         | Public   |
| POST /auth/token/refresh       | Exchange a valid refresh token for a new access token                 | Public   |
| POST /auth/logout              | Blacklist the current refresh token                                   | Bearer   |

## 3. Student-Facing Endpoints

| **Method & Path**             | **Description**                                                                            | **Auth**                           |
|-------------------------------|--------------------------------------------------------------------------------------------|------------------------------------|
| GET /students/me              | Current student's profile (auto-fetched master data)                                       | Bearer (Student)                   |
| GET /services                 | List/browse the service directory (filterable by department)                               | Bearer                             |
| GET /services/{service_code}  | Service detail: fields, required documents, fee, SLA                                       | Bearer                             |
| POST /requests                | Create a new request (draft) for a service                                                 | Bearer (Student)                   |
| PATCH /requests/{id}          | Update a draft request's field values before submission                                    | Bearer (Student, owner)            |
| POST /requests/{id}/documents | Upload a supporting document (multipart)                                                   | Bearer (Student, owner)            |
| POST /requests/{id}/submit    | Submit the request; validates required fields/documents, locks editing, moves to SUBMITTED | Bearer (Student, owner)            |
| GET /requests                 | List the current student's requests (My Requests), filterable by status                    | Bearer (Student)                   |
| GET /requests/{id}            | Full request detail incl. timeline, payment, documents                                     | Bearer (owner or authorized staff) |
| GET /requests/{id}/timeline   | Workflow history for the request                                                           | Bearer (owner or authorized staff) |
| GET /notifications            | The current user's notification feed                                                       | Bearer                             |

## 4. Payment Endpoints

| **Method & Path**                    | **Description**                                                                                                                | **Auth**                |
|--------------------------------------|--------------------------------------------------------------------------------------------------------------------------------|-------------------------|
| POST /requests/{id}/payment/initiate | Creates a gateway order and returns the checkout payload/redirect URL                                                          | Bearer (Student, owner) |
| POST /payments/webhook               | Gateway server-to-server callback; verifies signature, idempotent on gateway_txn_id, updates payment_status and request status | Gateway signature       |
| GET /requests/{id}/payment/receipt   | Download PDF payment receipt                                                                                                   | Bearer (owner)          |

## 5. Department Staff & Admin Endpoints

| **Method & Path**                                  | **Description**                                              | **Auth**                            |
|----------------------------------------------------|--------------------------------------------------------------|-------------------------------------|
| GET /department/requests?status=UNDER_VERIFICATION | Pending queue for the staff member's department/services     | Bearer (Staff/Admin)                |
| GET /department/requests/{id}                      | Full detail for review, including documents and field values | Bearer (Staff/Admin, in-department) |
| POST /department/requests/{id}/verify              | Mark documents verified/rejected with remarks                | Bearer (Staff)                      |
| POST /department/requests/{id}/forward             | Advance the request to the next workflow step                | Bearer (Staff/Admin)                |
| POST /department/requests/{id}/return              | Return to student for correction with mandatory remarks      | Bearer (Staff/Admin)                |
| POST /department/requests/{id}/approve             | Final approval (department admin/COE step)                   | Bearer (Dept Admin)                 |
| POST /department/requests/{id}/reject              | Reject with mandatory remarks                                | Bearer (Dept Admin)                 |
| POST /department/requests/{id}/complete            | Mark processing complete / certificate issued                | Bearer (Dept Admin)                 |
| GET /department/reports                            | Generate filtered report (service/status/date range)         | Bearer (Staff/Admin)                |
| GET /department/reports/export?format=pdf\|xlsx    | Export the above report                                      | Bearer (Staff/Admin)                |

## 6. System Administration Endpoints

| **Method & Path**                                     | **Description**                                                      | **Auth**              |
|-------------------------------------------------------|----------------------------------------------------------------------|-----------------------|
| GET/POST/PATCH/DELETE /admin/students                 | Student record CRUD; POST /admin/students/import for bulk CSV import | Bearer (System Admin) |
| GET/POST/PATCH/DELETE /admin/users                    | User & role management, incl. POST /admin/users/{id}/reset-password  | Bearer (System Admin) |
| GET/POST/PATCH/DELETE /admin/departments              | Department CRUD                                                      | Bearer (System Admin) |
| GET/POST/PATCH/DELETE /admin/services                 | Service catalogue CRUD                                               | Bearer (System Admin) |
| POST/PATCH/DELETE /admin/services/{id}/fields         | Configure a service's dynamic form fields                            | Bearer (System Admin) |
| POST/PATCH/DELETE /admin/services/{id}/documents      | Configure a service's required documents                             | Bearer (System Admin) |
| POST/PATCH/DELETE /admin/services/{id}/workflow-steps | Configure a service's approval workflow                              | Bearer (System Admin) |
| PATCH /admin/services/{id}/fee                        | Update fee configuration                                             | Bearer (System Admin) |
| GET/PATCH /admin/notification-templates               | Manage SMS/email templates per event                                 | Bearer (System Admin) |
| GET /admin/audit-logs                                 | Query the system audit trail                                         | Bearer (System Admin) |

## 7. Sample Request/Response

### 7.1 Submit a Request — POST /requests/{id}/submit

Response 200 OK:

```json
{
  "request_id": 4831,
  "request_number": "COE202600145",
  "current_status": "SUBMITTED",
  "service": { "service_code": "COE-001", "service_name": "Name / DOB Correction" },
  "fee_due": 250.00,
  "next_action": "PROCEED_TO_PAYMENT"
}
```

### 7.2 Service Detail — GET /services/COE-001

```json
{
  "service_code": "COE-001",
  "service_name": "Name / Date of Birth Correction",
  "department": "Controller of Examinations",
  "base_fee": 250.00,
  "sla_days": 7,
  "fields": [
    { "field_id": 12, "label": "Correction Type", "type": "RADIO",
      "options": ["Name", "Date of Birth", "Both"], "required": true },
    { "field_id": 13, "label": "Correct Name", "type": "TEXT", "required": false },
    { "field_id": 14, "label": "Reprint Required", "type": "RADIO",
      "options": ["Yes", "No"], "required": true }
  ],
  "documents": [
    { "document_name": "SSLC Mark Statement", "mandatory": true },
    { "document_name": "HSC Mark Statement", "mandatory": true }
  ]
}
```

## 8. Standard Error Envelope

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Correct Name is required when Correction Type includes Name.",
    "field": "field_13",
    "request_id": "a1b2c3d4"
  }
}
```

| **HTTP Status** | **Meaning**                                                 |
|-----------------|-------------------------------------------------------------|
| 400             | Validation error / malformed request                        |
| 401             | Missing or invalid/expired token                            |
| 403             | Authenticated but not authorized for this resource          |
| 404             | Resource not found                                          |
| 409             | Conflict (e.g., duplicate submission, already-paid request) |
| 422             | Business-rule violation (e.g., missing mandatory document)  |
| 429             | Rate limit exceeded (e.g., OTP requests)                    |
| 500             | Unexpected server error (logged with a correlation ID)      |

## 9. Rate Limiting

| **Endpoint group**        | **Limit**                                 |
|---------------------------|-------------------------------------------|
| OTP request               | 5 requests / 10 minutes / register_number |
| Login                     | 10 attempts / 15 minutes / IP             |
| Payment initiate          | 3 attempts / 5 minutes / request_id       |
| General authenticated API | 120 requests / minute / user              |

## 10. Documentation & Discoverability

- The API shall be documented using the OpenAPI 3.0 specification, auto-generated from DRF via drf-spectacular.

- An interactive Swagger UI / Redoc page shall be published for internal developers at /api/docs/ (never exposed publicly in production).

- A Postman collection shall be exported and version-controlled alongside the OpenAPI schema for QA use.
