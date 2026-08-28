"""Import all models so SQLAlchemy can resolve every relationship."""

from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.exercise import Exercise
from app.models.lecture import Lecture
from app.models.module import Module
from app.models.progress import Progress
from app.models.user import User

__all__ = ["Course", "Enrollment", "Exercise", "Lecture", "Module", "Progress", "User"]
