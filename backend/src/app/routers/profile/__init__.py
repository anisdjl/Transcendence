"""
/profile router.
"""

from fastapi import APIRouter

from app.routers.profile import education, student, work_experiences

router = APIRouter(tags=["profile"])
router.include_router(student.router, prefix="/api/profile")
router.include_router(work_experiences.router, prefix="/api/profile/work-experiences")
router.include_router(education.router, prefix="/api/profile/education")
