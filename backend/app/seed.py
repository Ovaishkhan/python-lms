"""Optional, idempotent development data seed."""

import bcrypt
from sqlalchemy import select

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.course import Course
from app.models.enums import UserRole
from app.models.lecture import Lecture
from app.models.module import Module
from app.models.user import User


def main() -> None:
    settings = get_settings()
    if not settings.dev_admin_email or not settings.dev_admin_password:
        raise SystemExit("Set DEV_ADMIN_EMAIL and DEV_ADMIN_PASSWORD before running the seed.")

    with SessionLocal() as db:
        admin = db.scalar(select(User).where(User.email == settings.dev_admin_email))
        if admin is None:
            password_hash = bcrypt.hashpw(
                settings.dev_admin_password.encode(), bcrypt.gensalt()
            ).decode()
            db.add(User(name="Development Admin", email=settings.dev_admin_email,
                        password_hash=password_hash, role=UserRole.ADMIN))

        course = db.scalar(select(Course).where(Course.slug == "python-from-zero-to-projects"))
        if course is None:
            course = Course(title="Python From Zero to Projects", slug="python-from-zero-to-projects",
                            description="Small development-only sample course.", short_description="Sample course")
            basics = Module(title="Python Basics", position=0)
            conditions = Module(title="Conditions", position=1)
            basics.lectures = [Lecture(title="Introduction to Python", position=0), Lecture(title="Variables", position=1)]
            conditions.lectures = [Lecture(title="if Statement", position=0), Lecture(title="if-else", position=1)]
            course.modules = [basics, conditions]
            db.add(course)
        db.commit()
    print("Development seed completed.")


if __name__ == "__main__":
    main()
