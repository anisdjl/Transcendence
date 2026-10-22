"""
Hooks contains functions triggered by HTTP requests on users and items.
"""

from datetime import timedelta

from fastapi import Request, HTTPException, status
from sqlalchemy import exists, func, select, text
from sqlalchemy.orm import Session, aliased

from app.models import AppliedJob, JobOffer, SavedJob, User, Event, StudentProfile

SIMILAR_OFFERS_WINDOW = timedelta(days=30)
SIMILARITY_WEIGHT = 1.0


def create_user_string_feature(user: User) -> str:
    """
    Creates a string that concatenates useful infos about a user.

    The returned string will be used as input for our embedding model.

    It should be syntaxically close to an offer string.
    """

    profile = user.student_profile
    if profile is None:
        return ""

    parts = []
    skill_names = [student_skill.skill.name for student_skill in profile.skills]
    if skill_names:
        parts.append("Skills: " + ", ".join(skill_names) + ". ")
    if profile.bio:
        parts.append("Description: " + profile.bio)

    return "".join(parts)


def create_offer_string_feature(offer: JobOffer) -> str:
    """
    Creates a string that concatenates useful infos about an offer.

    The returned string will be used as input for our embedding model.
    """

    str_offer = "Role: " + offer.title + ". "

    skill_names = [job_skill.skill.name for job_skill in offer.skills]
    if skill_names:
        str_offer += "Skills: " + ", ".join(skill_names) + ". "

    if offer.description is not None:
        str_offer += "Description: "
        str_offer += offer.description

    return str_offer


def create_user_embedding(user: User, request: Request):
    """
    Creates an embedding for one user.

    u_e = a * pref_e + (1 - a) * inter_e
    a: interactions learning rate (a = lim + lim / (1 + nb_inter))
    with 0 <= limit <= 1
    pref_e: embedding of a user based on its preferences (cold start)
    inter_e: embedding of a user built on its interactions
    """
    model = request.app.state.ml_model

    user.embedding = model.encode(create_user_string_feature(user))

    user.embedding = model.encode(create_user_string_feature(user))


def create_offer_embedding(jobOffer: JobOffer, request: Request):
    model = request.app.state.ml_model

    jobOffer.embedding = model.encode(create_offer_string_feature(jobOffer))

# Hooks

def on_new_event(
        session: Session,
        event: Event,
        student_id: int
):
    """
    When a new event is created, we should:
    - 
    """
    student = session.get(StudentProfile, student_id)
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Student not found"
        )
    student_events = session.get(Event, student_id)
    if student_events is not None:
        
    
# First check the event db# hooks.on_new_event()
# Compute the score of the offer for this user
# Compute the new user embedding
    pass

def on_user_create(user: User, request: Request):
    print("Hook called: on_user_create")
    create_user_embedding(user, request)


def on_user_update(user: User, request: Request):
    print("Hook called: on_user_update")
    create_user_embedding(user, request)


def on_user_delete(user: User, request: Request):
    print("Hook called: on_user_delete")


def on_jobOffer_create(jobOffer: JobOffer, request: Request):
    print("Hook called: on_jobOffer_create")
    create_offer_embedding(jobOffer, request)


def on_jobOffer_update(jobOffer: JobOffer, request: Request):
    print("Hook called: on_jobOffer_update")
    create_offer_embedding(jobOffer, request)


def on_jobOffer_delete(jobOffer: JobOffer, request: Request):
    print("Hook called: on_jobOffer_delete")


def on_get_similar_jobOffers(
    session: Session,
    jobOffer: JobOffer,
    student_id: int,
    k: int = 5
) -> list[JobOffer]:
    """
    Returns the top k offers similar to jobOffer.

    Search is performed in this order:
    - Perform hnsw search, excluding the source offer, closed offers, drafts, offers
      published more than a month ago, and offers the student saved
      or applied for
    - Keep k * 5 nearest candidates
    - Re-rank them on a blend of similarity and recency, keep the k best
    """

    if jobOffer.embedding is None:
        return []

    session.execute(text("SET LOCAL hnsw.iterative_scan = strict_order;"))

    distance_expr = JobOffer.embedding.cosine_distance(jobOffer.embedding)
    similarity_expr = 1 - distance_expr

    subquery_pool = (
        select(JobOffer, similarity_expr.label("similarity"))
        .where(JobOffer.embedding.is_not(None))
        .where(JobOffer.id != jobOffer.id)
        .where(JobOffer.active.is_(True))
        .where(
            JobOffer.published_at <= func.now(),
            JobOffer.published_at > func.now() - SIMILAR_OFFERS_WINDOW,
        )
        .where(
            ~exists().where(
                SavedJob.job_offer_id == JobOffer.id,
                SavedJob.student_id == student_id,
            )
        )
        .where(
            ~exists().where(
                AppliedJob.job_offer_id == JobOffer.id,
                AppliedJob.student_id == student_id,
            )
        )
        .order_by(distance_expr.asc())
        .limit(k * 5)
        .subquery()
    )

    # Need to add a minimal similarity value: I dont want offers that are really different (if no similar are availables, dont show anything)
    # If results feel
    # "new but off-topic", raise SIMILARITY_WEIGHT.
    age_seconds = func.extract("epoch", func.now() - subquery_pool.c.published_at)
    recency = 1 - age_seconds / SIMILAR_OFFERS_WINDOW.total_seconds()
    score = (
        SIMILARITY_WEIGHT * subquery_pool.c.similarity
        + (1 - SIMILARITY_WEIGHT) * recency
    )

    offers_alias = aliased(JobOffer, subquery_pool)
    stmt = select(offers_alias).order_by(score.desc()).limit(k)

    return list(session.scalars(stmt).all())
