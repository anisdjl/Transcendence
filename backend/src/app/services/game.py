from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.game import StudentBadge, StudentGamification

# XP
XP_LOGIN = 20
XP_APPLY = 50
XP_SAVE_OFFER = 10

# BADGES
BADGE_STREAK_3 = "STREAK_3"
BADGE_STREAK_5 = "STREAK_5"
BADGE_STREAK_7 = "STREAK_7"

BADGE_FIRST_APPLY = "FIRST_APPLY"
BADGE_FIRST_SAVE = "FIRST_SAVE"


def get_or_create_gamification(
    session: Session, student_id: int
) -> StudentGamification:
    gamif = session.get(StudentGamification, student_id)
    if not gamif:
        gamif = StudentGamification(
            student_id=student_id,
            xp=0,
            level=1,
            current_streak=0,
            longest_streak=0,
            last_activity=None,
        )
        session.add(gamif)
        session.flush()
    return gamif


def create_award_if_not_present(
    session: Session, student_id: int, badge_code: str
) -> bool:
    stmt = select(StudentBadge).where(
        StudentBadge.student_id == student_id,
        StudentBadge.badge_code == badge_code,
    )

    if session.scalar(stmt) is None:
        badge = StudentBadge(student_id=student_id, badge_code=badge_code)
        session.add(badge)
        return True
    return False


def update_daily_presence(session: Session, student_id: int) -> None:
    """
    update the presence of the user
    if logged in today -> do nothing"
    if logged in yesterday -> streak + 1
    if innactive for more than 24h -> streak = 0
    """

    gamif = get_or_create_gamification(session, student_id)
    today = date.today()

    if gamif.last_activity == today:
        return

    yesterday = today - timedelta(days=1)
    if gamif.last_activity == yesterday:
        gamif.current_streak += 1
    else:
        gamif.current_streak = 1

    gamif.longest_streak = max(gamif.longest_streak, gamif.current_streak)

    gamif.last_activity = today
    add_xp(session, student_id, XP_LOGIN)

    if gamif.current_streak >= 3:
        create_award_if_not_present(session, student_id, BADGE_STREAK_3)
    if gamif.current_streak >= 5:
        create_award_if_not_present(session, student_id, BADGE_STREAK_5)
    if gamif.current_streak >= 7:
        create_award_if_not_present(session, student_id, BADGE_STREAK_7)


def add_xp(session: Session, student_id: int, amount: int) -> None:
    gamif = get_or_create_gamification(session, student_id)
    gamif.xp += amount
    gamif.level = (gamif.xp // 100) + 1
