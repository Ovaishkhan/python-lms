import uuid

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.course import Course
from app.models.lecture import Lecture
from app.models.module import Module
from app.schemas.course import CourseCreate
from app.schemas.lecture import LectureCreate
from app.schemas.module import ModuleCreate


def list_courses(db: Session) -> list[Course]:
    return list(db.scalars(select(Course).order_by(Course.created_at.desc())))


def get_course(db: Session, course_id: uuid.UUID) -> Course | None:
    return db.get(Course, course_id)


def create_course(db: Session, payload: CourseCreate) -> Course:
    course = Course(**payload.model_dump())
    db.add(course)
    return _commit_and_refresh(db, course)


def list_modules(db: Session, course_id: uuid.UUID) -> list[Module]:
    return list(db.scalars(select(Module).where(Module.course_id == course_id).order_by(Module.position)))


def create_module(db: Session, course_id: uuid.UUID, payload: ModuleCreate) -> Module:
    module = Module(course_id=course_id, **payload.model_dump())
    db.add(module)
    return _commit_and_refresh(db, module)


def get_module(db: Session, module_id: uuid.UUID) -> Module | None:
    return db.get(Module, module_id)


def list_lectures(db: Session, module_id: uuid.UUID) -> list[Lecture]:
    return list(db.scalars(select(Lecture).where(Lecture.module_id == module_id).order_by(Lecture.position)))


def create_lecture(db: Session, module_id: uuid.UUID, payload: LectureCreate) -> Lecture:
    lecture = Lecture(module_id=module_id, **payload.model_dump())
    db.add(lecture)
    return _commit_and_refresh(db, lecture)


def _commit_and_refresh(db: Session, instance: Course | Module | Lecture):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise
    db.refresh(instance)
    return instance
