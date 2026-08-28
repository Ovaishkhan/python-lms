import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.course import CourseCreate, CourseRead
from app.schemas.lecture import LectureCreate, LectureRead
from app.schemas.module import ModuleCreate, ModuleRead
from app.services import content

router = APIRouter()


@router.get("/courses", response_model=list[CourseRead])
def get_courses(db: Session = Depends(get_db)):
    return content.list_courses(db)


@router.get("/courses/{course_id}", response_model=CourseRead)
def get_course(course_id: uuid.UUID, db: Session = Depends(get_db)):
    course = content.get_course(db, course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@router.post("/courses", response_model=CourseRead, status_code=status.HTTP_201_CREATED)
def post_course(payload: CourseCreate, db: Session = Depends(get_db)):
    try:
        return content.create_course(db, payload)
    except IntegrityError:
        raise HTTPException(status_code=409, detail="A course with this slug already exists") from None


@router.get("/courses/{course_id}/modules", response_model=list[ModuleRead])
def get_modules(course_id: uuid.UUID, db: Session = Depends(get_db)):
    if content.get_course(db, course_id) is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return content.list_modules(db, course_id)


@router.post("/courses/{course_id}/modules", response_model=ModuleRead, status_code=status.HTTP_201_CREATED)
def post_module(course_id: uuid.UUID, payload: ModuleCreate, db: Session = Depends(get_db)):
    if content.get_course(db, course_id) is None:
        raise HTTPException(status_code=404, detail="Course not found")
    try:
        return content.create_module(db, course_id, payload)
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Module position is already in use for this course") from None


@router.get("/modules/{module_id}/lectures", response_model=list[LectureRead])
def get_lectures(module_id: uuid.UUID, db: Session = Depends(get_db)):
    if content.get_module(db, module_id) is None:
        raise HTTPException(status_code=404, detail="Module not found")
    return content.list_lectures(db, module_id)


@router.post("/modules/{module_id}/lectures", response_model=LectureRead, status_code=status.HTTP_201_CREATED)
def post_lecture(module_id: uuid.UUID, payload: LectureCreate, db: Session = Depends(get_db)):
    if content.get_module(db, module_id) is None:
        raise HTTPException(status_code=404, detail="Module not found")
    try:
        return content.create_lecture(db, module_id, payload)
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Lecture position is already in use for this module") from None
