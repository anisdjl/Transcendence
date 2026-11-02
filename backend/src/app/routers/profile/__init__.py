"""
/profile router.
"""

from fastapi import APIRouter

from app.routers.profile import education, student, work_experiences

router = APIRouter(tags=["profile"])
router.include_router(student.router, prefix="/profile")
router.include_router(work_experiences.router, prefix="/profile/work-experiences")
router.include_router(education.router, prefix="/profile/education")
