"""
/profile router.
"""

from fastapi import APIRouter

from app.routers.profile import education, student, work_experiences

router = APIRouter(prefix="/profile", tags=["profile"])
router.include_router(student.router)
router.include_router(work_experiences.router, prefix="/work-experiences")
router.include_router(education.router, prefix="/education")
