import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


# 1. Test: user-token không được xóa khóa học -> 403 Forbidden
def test_user_cannot_delete_course():
    response = client.delete(
        "/admin/courses/1",
        headers={"Authorization": "Bearer user-token"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Admin permission required"


# 2. Test: admin-token được xóa khóa học -> 200 OK
def test_admin_can_delete_course():
    response = client.delete(
        "/admin/courses/1",
        headers={"Authorization": "Bearer admin-token"},
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Course 1 has been deleted"
    assert response.headers.get("X-System-Name") == "Learning Management System"


# 3. Test: locked-token không được truy cập API bảo vệ -> 403 Forbidden
def test_locked_user_blocked():
    response = client.get(
        "/courses",
        headers={"Authorization": "Bearer locked-token"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Account is inactive or locked"


# 4. Test: /health không yêu cầu Token -> 200 OK
def test_health_check_public():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "UP"}
    assert response.headers.get("X-System-Name") == "Learning Management System"


# 5. Test: CORS Preflight OPTIONS cho origin hợp lệ -> 200 OK
def test_cors_preflight_allowed_origin():
    response = client.options(
        "/courses",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert response.headers.get("X-System-Name") == "Learning Management System"


# 6. Test: Website không được phép -> Không trả Access-Control-Allow-Origin
def test_cors_disallowed_origin():
    response = client.options(
        "/courses",
        headers={
            "Origin": "https://unknown-website.com",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert "access-control-allow-origin" not in response.headers