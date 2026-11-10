from datetime import datetime, date
from pydantic import BaseModel, ConfigDict
from decimal import Decimal


class StudentBadgesOut(BaseModel):
	model_config = ConfigDict(from_attributes=True)

	badge_code: str
	earned_at: datetime

class StudentGamificationOut(BaseModel):
	model_config = ConfigDict(from_attributes=True)

	xp: int
	level: int
	current_streak: int
	longest_streak: int
	last_activity: date | None = None
	badges: list[StudentBadgesOut] = []
