from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


def test_department_crud_endpoints() -> None:
    with TestClient(create_app()) as client:
        create_response = client.post(
            "/api/v1/departments",
            json={"name": "  Operations  "},
        )
        department_id = create_response.json()["department_id"]
        get_response = client.get(f"/api/v1/departments/{department_id}")
        replace_response = client.put(
            f"/api/v1/departments/{department_id}",
            json={"name": "Operations and Support"},
        )
        patch_response = client.patch(
            f"/api/v1/departments/{department_id}",
            json={"name": "Operations"},
        )
        delete_response = client.delete(f"/api/v1/departments/{department_id}")
        missing_response = client.get(f"/api/v1/departments/{department_id}")

    assert create_response.status_code == 201
    UUID(department_id)
    assert create_response.json()["name"] == "Operations"
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Operations"
    assert replace_response.status_code == 200
    assert replace_response.json()["name"] == "Operations and Support"
    assert patch_response.status_code == 200
    assert patch_response.json()["name"] == "Operations"
    assert delete_response.status_code == 204
    assert delete_response.content == b""
    assert missing_response.status_code == 404


def test_department_routes_return_404_for_unknown_ids() -> None:
    missing_id = "20000000-0000-0000-0000-000000000001"

    with TestClient(create_app()) as client:
        get_response = client.get(f"/api/v1/departments/{missing_id}")
        put_response = client.put(
            f"/api/v1/departments/{missing_id}",
            json={"name": "Operations"},
        )
        patch_response = client.patch(
            f"/api/v1/departments/{missing_id}",
            json={"name": "Operations"},
        )
        delete_response = client.delete(f"/api/v1/departments/{missing_id}")

    assert get_response.status_code == 404
    assert put_response.status_code == 404
    assert patch_response.status_code == 404
    assert delete_response.status_code == 404
    for response in (get_response, put_response, patch_response, delete_response):
        assert response.json()["error"]["code"] == "department_not_found"
        assert response.json()["request_id"] == response.headers["X-Request-ID"]


def test_department_delete_is_blocked_while_employee_references_it() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        employee_response = client.post(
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
        delete_response = client.delete(f"/api/v1/departments/{department_id}")
        get_response = client.get(f"/api/v1/departments/{department_id}")

    assert employee_response.status_code == 201
    assert delete_response.status_code == 409
    assert delete_response.json()["error"]["code"] == "department_in_use"
    assert (
        delete_response.json()["request_id"]
        == delete_response.headers["X-Request-ID"]
    )
    assert get_response.status_code == 200


def test_department_delete_is_blocked_by_inactive_employee_reference() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        employee_response = client.post(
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
        employee_id = employee_response.json()["employee_id"]
        employee_delete_response = client.delete(
            f"/api/v1/employees/{employee_id}",
        )
        department_delete_response = client.delete(
            f"/api/v1/departments/{department_id}",
        )

    assert employee_response.status_code == 201
    assert employee_delete_response.status_code == 204
    assert department_delete_response.status_code == 409
    assert (
        department_delete_response.json()["error"]["code"]
        == "department_in_use"
    )


def test_department_name_validation_rejects_empty_values() -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        create_response = client.post(
            "/api/v1/departments",
            json={"name": " "},
        )
        patch_response = client.patch(
            f"/api/v1/departments/{department_id}",
            json={},
        )

    assert create_response.status_code == 422
    assert patch_response.status_code == 422
    assert create_response.json()["error"]["code"] == "validation_error"
    assert patch_response.json()["error"]["code"] == "validation_error"


def test_department_list_reflects_crud_changes_and_remains_sorted() -> None:
    with TestClient(create_app()) as client:
        create_response = client.post(
            "/api/v1/departments",
            json={"name": "Operations"},
        )
        department_id = create_response.json()["department_id"]
        list_after_create = client.get("/api/v1/departments")
        update_response = client.patch(
            f"/api/v1/departments/{department_id}",
            json={"name": "Customer Success"},
        )
        list_after_update = client.get("/api/v1/departments")
        delete_response = client.delete(f"/api/v1/departments/{department_id}")
        list_after_delete = client.get("/api/v1/departments")

    assert create_response.status_code == 201
    assert "Operations" in [
        department["name"] for department in list_after_create.json()
    ]
    assert update_response.status_code == 200
    updated_names = [department["name"] for department in list_after_update.json()]
    assert "Customer Success" in updated_names
    assert updated_names == sorted(updated_names, key=str.casefold)
    assert delete_response.status_code == 204
    assert "Customer Success" not in [
        department["name"] for department in list_after_delete.json()
    ]


def test_department_names_may_be_duplicated() -> None:
    with TestClient(create_app()) as client:
        duplicate_response = client.post(
            "/api/v1/departments",
            json={"name": "Engineering"},
        )
        list_response = client.get("/api/v1/departments")

    assert duplicate_response.status_code == 201
    engineering_names = [
        department["name"]
        for department in list_response.json()
        if department["name"] == "Engineering"
    ]
    assert len(engineering_names) == 2


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": ""},
        {"name": " "},
        {"name": "D" * 101},
    ],
)
def test_create_department_rejects_invalid_names(payload: dict[str, str]) -> None:
    with TestClient(create_app()) as client:
        response = client.post("/api/v1/departments", json=payload)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


@pytest.mark.parametrize(
    ("method", "payload"),
    [
        ("put", {}),
        ("put", {"name": " "}),
        ("put", {"name": "D" * 101}),
        ("patch", {}),
        ("patch", {"name": None}),
        ("patch", {"name": " "}),
        ("patch", {"name": "D" * 101}),
    ],
)
def test_department_updates_reject_invalid_names(
    method: str,
    payload: dict[str, str | None],
) -> None:
    with TestClient(create_app()) as client:
        department_id = client.get("/api/v1/departments").json()[0]["department_id"]
        response = client.request(
            method,
            f"/api/v1/departments/{department_id}",
            json=payload,
        )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_department_routes_reject_invalid_uuid_path_parameters() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/api/v1/departments/not-a-uuid")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_department_openapi_documents_shared_error_responses() -> None:
    schema = create_app().openapi()
    expected_error_schema = {
        "$ref": "#/components/schemas/ErrorResponse",
    }

    department_responses = (
        ("/api/v1/departments/{department_id}", "get", "404"),
        ("/api/v1/departments/{department_id}", "get", "422"),
        ("/api/v1/departments", "post", "422"),
        ("/api/v1/departments/{department_id}", "put", "404"),
        ("/api/v1/departments/{department_id}", "put", "422"),
        ("/api/v1/departments/{department_id}", "patch", "404"),
        ("/api/v1/departments/{department_id}", "patch", "422"),
        ("/api/v1/departments/{department_id}", "delete", "404"),
        ("/api/v1/departments/{department_id}", "delete", "409"),
        ("/api/v1/departments/{department_id}", "delete", "422"),
    )

    for path, method, status_code in department_responses:
        response_schema = schema["paths"][path][method]["responses"][status_code][
            "content"
        ]["application/json"]["schema"]
        assert response_schema == expected_error_schema
