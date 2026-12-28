from uuid import UUID

import pytest

from fastapi.testclient import TestClient

from app.main import create_app


def test_list_departments_returns_seeded_departments() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/api/v1/departments")

    assert response.status_code == 200
    assert [department["name"] for department in response.json()] == [
        "Engineering",
        "Finance",
        "Human Resources",
    ]


def test_create_employee_returns_created_employee() -> None:
    with TestClient(create_app()) as client:
        department = client.get("/api/v1/departments").json()[0]
        response = client.post(
            "/api/v1/employees",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "ASHA@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": department["department_id"],
            },
        )

    assert response.status_code == 201
    created_employee = response.json()
    UUID(created_employee["employee_id"])
    assert created_employee == {
        "employee_id": created_employee["employee_id"],
        "first_name": "Asha",
        "last_name": "Rao",
        "email": "asha@example.com",
        "salary": "75000",
        "designation": "Engineer",
        "department_id": department["department_id"],
        "is_active": True,
        "deleted_at": None,
    }


def test_get_employee_by_id_and_return_404_for_unknown_id() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        create_response = client.post(
            "/api/v1/employees",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": department_id,
            },
        )
        employee_id = create_response.json()["employee_id"]
        get_response = client.get(f"/api/v1/employees/{employee_id}")
        missing_response = client.get(
            "/api/v1/employees/20000000-0000-0000-0000-000000000001",
        )

    assert create_response.status_code == 201
    assert get_response.status_code == 200
    assert get_response.json() == create_response.json()
    assert missing_response.status_code == 404


def test_employee_crud_endpoints() -> None:
    with TestClient(create_app()) as client:
        departments = client.get("/api/v1/departments").json()
        department_id = departments[0]["department_id"]
        replacement_department_id = departments[1]["department_id"]
        create_response = client.post(
            "/api/v1/employees",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": department_id,
            },
        )
        employee_id = create_response.json()["employee_id"]
        get_response = client.get(f"/api/v1/employees/{employee_id}")
        put_response = client.put(
            f"/api/v1/employees/{employee_id}",
            json={
                "first_name": "Nia",
                "last_name": "Shah",
                "email": "nia@example.com",
                "salary": 88000,
                "designation": "Senior Engineer",
                "department_id": replacement_department_id,
            },
        )
        patch_response = client.patch(
            f"/api/v1/employees/{employee_id}",
            json={"designation": "Lead Engineer"},
        )
        delete_response = client.delete(f"/api/v1/employees/{employee_id}")
        deleted_employee_response = client.get(
            f"/api/v1/employees/{employee_id}",
        )
        active_list_response = client.get("/api/v1/employees")
        all_employees_response = client.get(
            "/api/v1/employees",
            params={"include_inactive": True},
        )

    assert create_response.status_code == 201
    UUID(employee_id)
    assert get_response.status_code == 200
    assert get_response.json()["email"] == "asha@example.com"
    assert put_response.status_code == 200
    assert put_response.json()["department_id"] == replacement_department_id
    assert patch_response.status_code == 200
    assert patch_response.json()["designation"] == "Lead Engineer"
    assert patch_response.json()["first_name"] == "Nia"
    assert delete_response.status_code == 204
    assert delete_response.content == b""
    assert deleted_employee_response.status_code == 200
    assert deleted_employee_response.json()["is_active"] is False
    assert active_list_response.json()["total"] == 0
    assert all_employees_response.json()["total"] == 1


def test_list_employees_search_filter_pagination_and_sorting() -> None:
    with TestClient(create_app()) as client:
        departments = client.get("/api/v1/departments").json()
        engineering_id = next(
            department["department_id"]
            for department in departments
            if department["name"] == "Engineering"
        )
        finance_id = next(
            department["department_id"]
            for department in departments
            if department["name"] == "Finance"
        )
        employees = [
            {
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": engineering_id,
            },
            {
                "first_name": "Aarav",
                "last_name": "Das",
                "email": "aarav@example.com",
                "salary": 80000,
                "designation": "Analyst",
                "department_id": finance_id,
            },
            {
                "first_name": "Zara",
                "last_name": "Patel",
                "email": "zara@example.com",
                "salary": 90000,
                "designation": "Engineer",
                "department_id": engineering_id,
            },
        ]
        for employee in employees:
            assert client.post("/api/v1/employees", json=employee).status_code == 201

        default_response = client.get("/api/v1/employees")
        search_response = client.get("/api/v1/employees", params={"search": "ASHA"})
        designation_search_response = client.get(
            "/api/v1/employees",
            params={"search": "Engineer"},
        )
        department_response = client.get(
            "/api/v1/employees",
            params={"department_id": engineering_id},
        )
        page_response = client.get(
            "/api/v1/employees",
            params={
                "limit": 1,
                "offset": 1,
                "sort_by": "first_name",
                "sort_order": "asc",
            },
        )
        descending_response = client.get(
            "/api/v1/employees",
            params={"sort_by": "first_name", "sort_order": "desc"},
        )
        salary_response = client.get(
            "/api/v1/employees",
            params={"sort_by": "salary", "sort_order": "asc"},
        )
        invalid_query_response = client.get(
            "/api/v1/employees",
            params={"limit": 0, "sort_by": "unknown"},
        )

    assert default_response.status_code == 200
    assert default_response.json()["total"] == 3
    assert [
        employee["last_name"] for employee in default_response.json()["items"]
    ] == ["Das", "Patel", "Rao"]
    assert search_response.json()["total"] == 1
    assert search_response.json()["items"][0]["email"] == "asha@example.com"
    assert designation_search_response.json()["total"] == 0
    assert department_response.json()["total"] == 2
    assert page_response.json()["total"] == 3
    assert page_response.json()["items"][0]["first_name"] == "Asha"
    assert page_response.json()["limit"] == 1
    assert page_response.json()["offset"] == 1
    assert descending_response.status_code == 200
    assert [
        employee["first_name"]
        for employee in descending_response.json()["items"]
    ] == ["Zara", "Asha", "Aarav"]
    assert salary_response.status_code == 200
    assert [
        employee["salary"] for employee in salary_response.json()["items"]
    ] == ["75000", "80000", "90000"]
    assert invalid_query_response.status_code == 422


def test_create_employee_rejects_duplicate_email() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        payload = {
            "first_name": "Asha",
            "last_name": "Rao",
            "email": "asha@example.com",
            "salary": 75000,
            "designation": "Engineer",
            "department_id": department_id,
        }
        first_response = client.post("/api/v1/employees", json=payload)
        duplicate_response = client.post(
            "/api/v1/employees",
            json={**payload, "email": "ASHA@example.com"},
        )

    assert first_response.status_code == 201
    assert duplicate_response.status_code == 409


def test_create_employee_rejects_invalid_fields_and_unknown_department() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        invalid_fields_response = client.post(
            "/api/v1/employees",
            json={
                "first_name": " ",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 0,
                "designation": "Engineer",
                "department_id": department_id,
            },
        )
        unknown_department_response = client.post(
            "/api/v1/employees",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": "20000000-0000-0000-0000-000000000001",
            },
        )

    assert invalid_fields_response.status_code == 422
    assert unknown_department_response.status_code == 422


def test_put_employee_replaces_editable_fields() -> None:
    with TestClient(create_app()) as client:
        departments = client.get("/api/v1/departments").json()
        department_id = departments[0]["department_id"]
        replacement_department_id = departments[1]["department_id"]
        created = client.post(
            "/api/v1/employees",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": department_id,
            },
        )
        employee_id = created.json()["employee_id"]
        response = client.put(
            f"/api/v1/employees/{employee_id}",
            json={
                "first_name": "  Nia ",
                "last_name": "Shah",
                "email": "NIA@example.com",
                "salary": 88000,
                "designation": "Senior Engineer",
                "department_id": replacement_department_id,
            },
        )

    assert response.status_code == 200
    assert response.json() == {
        "employee_id": employee_id,
        "first_name": "Nia",
        "last_name": "Shah",
        "email": "nia@example.com",
        "salary": "88000",
        "designation": "Senior Engineer",
        "department_id": replacement_department_id,
        "is_active": True,
        "deleted_at": None,
    }


def test_employee_email_validation_rejects_bad_domains_on_all_write_routes() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        valid_payload = {
            "first_name": "Asha",
            "last_name": "Rao",
            "email": "asha@example.com",
            "salary": 75000,
            "designation": "Engineer",
            "department_id": department_id,
        }
        created = client.post("/api/v1/employees", json=valid_payload)
        employee_id = created.json()["employee_id"]
        malformed_payload = {**valid_payload, "email": "asha@example..com"}
        create_response = client.post("/api/v1/employees", json=malformed_payload)
        put_response = client.put(
            f"/api/v1/employees/{employee_id}",
            json=malformed_payload,
        )
        patch_response = client.patch(
            f"/api/v1/employees/{employee_id}",
            json={"email": "asha@example..com"},
        )

    assert created.status_code == 201
    assert create_response.status_code == 422
    assert put_response.status_code == 422
    assert patch_response.status_code == 422


def test_patch_employee_changes_only_supplied_fields() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        created = client.post(
            "/api/v1/employees",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": department_id,
            },
        )
        employee_id = created.json()["employee_id"]
        response = client.patch(
            f"/api/v1/employees/{employee_id}",
            json={"first_name": "  Nia "},
        )

    assert response.status_code == 200
    assert response.json()["first_name"] == "Nia"
    assert response.json()["last_name"] == "Rao"
    assert response.json()["email"] == "asha@example.com"
    assert response.json()["salary"] == "75000"
    assert response.json()["department_id"] == department_id
    assert response.json()["is_active"] is True
    assert response.json()["deleted_at"] is None


def test_update_employee_rejects_duplicate_email() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        first_employee = {
            "first_name": "Asha",
            "last_name": "Rao",
            "email": "asha@example.com",
            "salary": 75000,
            "designation": "Engineer",
            "department_id": department_id,
        }
        second_employee = {
            **first_employee,
            "first_name": "Nia",
            "email": "nia@example.com",
        }
        client.post("/api/v1/employees", json=first_employee)
        second_created = client.post("/api/v1/employees", json=second_employee)
        employee_id = second_created.json()["employee_id"]
        conflict_response = client.patch(
            f"/api/v1/employees/{employee_id}",
            json={"email": "ASHA@example.com"},
        )
        unchanged_response = client.get(f"/api/v1/employees/{employee_id}")

    assert second_created.status_code == 201
    assert conflict_response.status_code == 409
    assert conflict_response.json()["error"]["code"] == "duplicate_employee_email"
    assert unchanged_response.json()["email"] == "nia@example.com"


def test_employee_put_requires_all_editable_fields() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        created = client.post(
            "/api/v1/employees",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": department_id,
            },
        )
        employee_id = created.json()["employee_id"]
        response = client.put(
            f"/api/v1/employees/{employee_id}",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "designation": "Engineer",
                "department_id": department_id,
            },
        )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"first_name": None},
        {"salary": 0},
        {"email": "not-an-email"},
        {"first_name": " "},
    ],
)
def test_employee_patch_rejects_empty_or_invalid_values(
    payload: dict[str, object],
) -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        created = client.post(
            "/api/v1/employees",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": department_id,
            },
        )
        employee_id = created.json()["employee_id"]
        response = client.patch(
            f"/api/v1/employees/{employee_id}",
            json=payload,
        )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_employee_patch_rejects_unknown_department() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        created = client.post(
            "/api/v1/employees",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": department_id,
            },
        )
        employee_id = created.json()["employee_id"]
        response = client.patch(
            f"/api/v1/employees/{employee_id}",
            json={"department_id": "20000000-0000-0000-0000-000000000001"},
        )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_department_reference"


def test_delete_employee_soft_deactivates_and_preserves_history() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        created = client.post(
            "/api/v1/employees",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": department_id,
            },
        )
        employee_id = created.json()["employee_id"]
        delete_response = client.delete(f"/api/v1/employees/{employee_id}")
        get_response = client.get(f"/api/v1/employees/{employee_id}")
        default_list_response = client.get("/api/v1/employees")
        all_employees_response = client.get(
            "/api/v1/employees",
            params={"include_inactive": True},
        )
        repeated_delete_response = client.delete(f"/api/v1/employees/{employee_id}")
        after_repeat_response = client.get(f"/api/v1/employees/{employee_id}")

    deleted_at = get_response.json()["deleted_at"]
    assert delete_response.status_code == 204
    assert delete_response.content == b""
    assert get_response.status_code == 200
    assert get_response.json()["is_active"] is False
    assert deleted_at is not None
    assert default_list_response.json()["total"] == 0
    assert all_employees_response.json()["total"] == 1
    assert all_employees_response.json()["items"][0]["employee_id"] == employee_id
    assert repeated_delete_response.status_code == 204
    assert after_repeat_response.json()["deleted_at"] == deleted_at


def test_inactive_employee_email_remains_reserved() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        employee_payload = {
            "first_name": "Asha",
            "last_name": "Rao",
            "email": "asha@example.com",
            "salary": 75000,
            "designation": "Engineer",
            "department_id": department_id,
        }
        created = client.post("/api/v1/employees", json=employee_payload)
        employee_id = created.json()["employee_id"]
        delete_response = client.delete(f"/api/v1/employees/{employee_id}")
        duplicate_response = client.post(
            "/api/v1/employees",
            json={**employee_payload, "first_name": "Nia"},
        )

    assert created.status_code == 201
    assert delete_response.status_code == 204
    assert duplicate_response.status_code == 409
    assert duplicate_response.json()["error"]["code"] == "duplicate_employee_email"


def test_inactive_employee_can_be_updated_without_reactivation() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        created = client.post(
            "/api/v1/employees",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": department_id,
            },
        )
        employee_id = created.json()["employee_id"]
        delete_response = client.delete(f"/api/v1/employees/{employee_id}")
        patch_response = client.patch(
            f"/api/v1/employees/{employee_id}",
            json={"first_name": "Nia"},
        )
        put_response = client.put(
            f"/api/v1/employees/{employee_id}",
            json={
                "first_name": "Nia",
                "last_name": "Shah",
                "email": "nia@example.com",
                "salary": 80000,
                "designation": "Senior Engineer",
                "department_id": department_id,
            },
        )
        get_response = client.get(f"/api/v1/employees/{employee_id}")

    assert created.status_code == 201
    assert delete_response.status_code == 204
    assert patch_response.status_code == 200
    assert patch_response.json()["is_active"] is False
    assert put_response.status_code == 200
    assert put_response.json()["is_active"] is False
    assert get_response.json()["first_name"] == "Nia"
    assert get_response.json()["email"] == "nia@example.com"
    assert get_response.json()["is_active"] is False


def test_employee_routes_return_404_for_unknown_ids() -> None:
    missing_id = "20000000-0000-0000-0000-000000000001"

    with TestClient(create_app()) as client:
        get_response = client.get(f"/api/v1/employees/{missing_id}")
        put_response = client.put(
            f"/api/v1/employees/{missing_id}",
            json={
                "first_name": "Asha",
                "last_name": "Rao",
                "email": "asha@example.com",
                "salary": 75000,
                "designation": "Engineer",
                "department_id": "10000000-0000-0000-0000-000000000001",
            },
        )
        patch_response = client.patch(
            f"/api/v1/employees/{missing_id}",
            json={"first_name": "Asha"},
        )
        delete_response = client.delete(f"/api/v1/employees/{missing_id}")

    responses = (get_response, put_response, patch_response, delete_response)
    for response in responses:
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "employee_not_found"
        assert response.json()["request_id"] == response.headers["X-Request-ID"]


def test_employee_routes_reject_invalid_uuid_path_parameters() -> None:
    invalid_id = "not-a-uuid"
    valid_payload = {
        "first_name": "Asha",
        "last_name": "Rao",
        "email": "asha@example.com",
        "salary": 75000,
        "designation": "Engineer",
        "department_id": "10000000-0000-0000-0000-000000000001",
    }

    with TestClient(create_app()) as client:
        responses = (
            client.get(f"/api/v1/employees/{invalid_id}"),
            client.put(f"/api/v1/employees/{invalid_id}", json=valid_payload),
            client.patch(
                f"/api/v1/employees/{invalid_id}",
                json={"first_name": "Asha"},
            ),
            client.delete(f"/api/v1/employees/{invalid_id}"),
        )

    for response in responses:
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "validation_error"