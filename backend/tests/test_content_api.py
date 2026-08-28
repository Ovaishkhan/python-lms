import uuid

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.lecture import Lecture
from app.models.module import Module
from app.models.progress import Progress
from app.models.user import User


def course_payload(slug: str = "python-zero") -> dict:
    return {"title": "Python From Zero", "slug": slug, "description": "A foundation course.", "price": "49.99"}


def test_database_connection(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_and_retrieve_course(client):
    created = client.post("/api/v1/courses", json=course_payload())
    assert created.status_code == 201
    course = created.json()
    assert course["price"] == "49.99"
    fetched = client.get(f"/api/v1/courses/{course['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["slug"] == "python-zero"


def test_course_slug_is_unique(client):
    assert client.post("/api/v1/courses", json=course_payload()).status_code == 201
    assert client.post("/api/v1/courses", json=course_payload()).status_code == 409


def test_create_and_list_modules(client):
    course_id = client.post("/api/v1/courses", json=course_payload()).json()["id"]
    response = client.post(f"/api/v1/courses/{course_id}/modules", json={"title": "Basics", "position": 0})
    assert response.status_code == 201
    listed = client.get(f"/api/v1/courses/{course_id}/modules")
    assert listed.status_code == 200
    assert [module["title"] for module in listed.json()] == ["Basics"]
    assert client.post(f"/api/v1/courses/{course_id}/modules", json={"title": "Duplicate", "position": 0}).status_code == 409


def test_create_and_list_lectures(client):
    course_id = client.post("/api/v1/courses", json=course_payload()).json()["id"]
    module_id = client.post(f"/api/v1/courses/{course_id}/modules", json={"title": "Basics", "position": 0}).json()["id"]
    response = client.post(f"/api/v1/modules/{module_id}/lectures", json={"title": "Introduction", "position": 0, "duration_seconds": 60})
    assert response.status_code == 201
    listed = client.get(f"/api/v1/modules/{module_id}/lectures")
    assert listed.status_code == 200
    assert listed.json()[0]["duration_seconds"] == 60


def test_missing_parents_return_not_found(client):
    missing_id = uuid.uuid4()
    assert client.get(f"/api/v1/courses/{missing_id}").status_code == 404
    assert client.get("/api/v1/courses/not-a-uuid").status_code == 422
    assert client.post(f"/api/v1/courses/{missing_id}/modules", json={"title": "Nope", "position": 0}).status_code == 404
    assert client.get(f"/api/v1/modules/{missing_id}/lectures").status_code == 404
    assert client.post(f"/api/v1/modules/{missing_id}/lectures", json={"title": "Nope", "position": 0}).status_code == 404


def test_enrollment_and_progress_uniqueness(test_engine):
    with Session(test_engine) as db:
        user = User(name="Student", email="student@example.test", password_hash="not-a-real-password")
        course = Course(title="Course", slug="constraint-course", description="Test course")
        module = Module(title="Module", position=0)
        lecture = Lecture(title="Lecture", position=0)
        module.lectures.append(lecture)
        course.modules.append(module)
        db.add_all([user, course])
        db.commit()

        db.add_all([Enrollment(user_id=user.id, course_id=course.id), Enrollment(user_id=user.id, course_id=course.id)])
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

        db.add_all([Progress(user_id=user.id, lecture_id=lecture.id), Progress(user_id=user.id, lecture_id=lecture.id)])
        with pytest.raises(IntegrityError):
            db.commit()
