"""
Endpoints for student profile.
"""

from fastapi import APIRouter, Depends, HTTPException, Response, status

router = APIRouter(prefix="/student-profile", tags=["student-profile"])



# CORE
# GET /{id}
# PATCH /{id}

# HELPERS
# GET /work-experiences
# POST /work-experiences
# PATCH /work-experiences/{id}
# DELETE /work-experiences/{id}

# GET /education
# POST /education
# PATCH /education/{id}
# DELETE /education/{id}

