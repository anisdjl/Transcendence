"""
Hooks contains functions triggered by HTTP requests on users and items.
"""

import math
from datetime import datetime, timedelta

import numpy as np
from fastapi import HTTPException, Request, status
from sqlalchemy import ColumnElement, and_, exists, func, or_, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, aliased

from app.models import (
    Department,
    JobOffer,
    Location,
    RemoteLevelEnum,
    StudentLocationPreference,
    StudentOfferInteraction,
    StudentProfile,
    User,
)
from app.services.offers import job_offer_out_options

RECO_WINDOW = timedelta(days=30)
MIN_RECO_WITH_PREFERENCES = 5
LOCATIONS_COUNTRY_CODE = "FR"
SIMILARITY_WEIGHT = 1.0
REVERSIBLE_STATES = {"saved_at", "masked_at"}
INTERACTION_WEIGHTS = {
    "clicked_at": 1.0,
    "viewed_10s_at": 2.0,
    "saved_at": 4.0,
    "site_visited_at": 6.0,
    "applied_at": 8.0,
}
PREF_WEIGHT_LIMIT = 0.05


def create_user_string_feature(user: User) -> str:
    """
    Creates a string that concatenates useful infos about a user.

    The returned string will be used as input for our embedding model.

    It should be syntaxically close to an offer string.
    """

    profile = user.student_profile
    if profile is None:
        return ""

    sections = []

    if profile.desired_roles:
        sections.append("Role: " + ", ".join(profile.desired_roles) + ".")

    skill_names = [student_skill.skill.name for student_skill in profile.skills]
    if skill_names:
        sections.append("Skills: " + ", ".join(skill_names) + ".")

    descriptions = []
    for xp in profile.work_experiences:
        details = f" {xp.description}" if xp.description else ""
        descriptions.append(f"{xp.title}.{details}")
    for edu in profile.education:
        details = ", ".join(
            field
            for field in (edu.degree, edu.field_of_study, edu.description)
            if field
        )
        descriptions.append(f"{edu.title}. {details}" if details else f"{edu.title}.")
    if descriptions:
        sections.append("Description: " + " ".join(descriptions))

    return " ".join(sections)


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


def _normalize(vector) -> np.ndarray | None:
    vector = np.asarray(vector, dtype=np.float32)
    norm = np.linalg.norm(vector)
    if norm == 0:
        return None
    return vector / norm


def compute_interaction_score(interaction: StudentOfferInteraction) -> float:
    """
    Sums the weights of the states reached by the interaction.

    Always >= 0. masked_at has no weight: masked offers are excluded
    from the recommendations instead.
    """

    return sum(
        weight
        for state, weight in INTERACTION_WEIGHTS.items()
        if getattr(interaction, state) is not None
    )


def update_interaction_embedding(session: Session, student: StudentProfile):
    """
    Rebuilds the embedding of a student from its interactions.

    inter_e = normalize(sum(score_i * offer_e_i)), over the offers with a
    positive score that are not masked. nb_interactions is the number of
    offers taken into account.
    """

    rows = session.execute(
        select(StudentOfferInteraction.score, JobOffer.embedding)
        .join(JobOffer, JobOffer.id == StudentOfferInteraction.job_offer_id)
        .where(StudentOfferInteraction.student_id == student.id)
        .where(StudentOfferInteraction.masked_at.is_(None))
        .where(StudentOfferInteraction.score > 0)
        .where(JobOffer.embedding.is_not(None))
    ).all()

    student.nb_interactions = len(rows)
    if not rows:
        student.inter_embedding = None
        return

    weighted_sum = sum(
        score * np.asarray(embedding, dtype=np.float32) for score, embedding in rows
    )
    student.inter_embedding = _normalize(weighted_sum)


def update_student_embedding(student: StudentProfile):
    """
    Combines the two embeddings of a student into its global embedding.

    u_e = a * pref_e + (1 - a) * inter_e
    a: interactions learning rate (a = lim + lim / (1 + nb_inter))
    with 0 <= lim <= 0.15 so that a <= 1
    pref_e: embedding of a user based on its preferences (cold start)
    inter_e: embedding of a user built on its interactions
    When one of them is missing, the other one is used alone.
    """

    if student.pref_embedding is None:
        pref = None
    else:
        pref = _normalize(student.pref_embedding)

    if student.inter_embedding is None:
        inter = None
    else:
        inter = _normalize(student.inter_embedding)

    if pref is None or inter is None:
        if pref is None:
            student.embedding = inter
        else:
            student.embedding = pref
        return

    a = PREF_WEIGHT_LIMIT + PREF_WEIGHT_LIMIT / (1 + student.nb_interactions)
    student.embedding = _normalize(a * pref + (1 - a) * inter)


def create_user_embedding(user: User, request: Request):
    """
    Creates the preferences embedding of a student, then updates its
    global embedding.

    A profile with nothing to encode has no preferences embedding.
    """

    profile = user.student_profile
    if profile is None:
        return

    model = request.app.state.ml_model

    str_profile = create_user_string_feature(user)
    if str_profile:
        profile.pref_embedding = model.encode(str_profile)
    else:
        profile.pref_embedding = None
    update_student_embedding(profile)


def student_preference_filters(student: StudentProfile) -> list[ColumnElement[bool]]:
    """
    Builds the WHERE conditions matching the offers to the student preferences.

    - An empty preference is no constraint
    - An offer missing the matching info (NULL) is kept
    - Location: the offer must match at least one preference, on its most
      precise level (city, else department, else region, else country).
      Full remote offers match any location.
    """

    filters: list[ColumnElement[bool]] = []

    contract_type_ids = [ct.contract_type_id for ct in student.contract_types]
    if contract_type_ids:
        filters.append(
            or_(
                JobOffer.contract_type_id.in_(contract_type_ids),
                JobOffer.contract_type_id.is_(None),
            )
        )

    if student.accepted_remote_levels:
        filters.append(
            or_(
                JobOffer.remote_level.in_(student.accepted_remote_levels),
                JobOffer.remote_level.is_(None),
            )
        )

    if student.min_salary is not None:
        filters.append(
            or_(
                JobOffer.salary_max >= student.min_salary,
                JobOffer.salary_max.is_(None),
            )
        )

    if student.location_preferences:
        pref = StudentLocationPreference
        location_match = exists().where(
            pref.student_id == student.id,
            Location.id == JobOffer.location_id,
            Department.code == Location.department_code,
            or_(
                pref.location_id == Location.id,
                and_(
                    pref.location_id.is_(None),
                    pref.department_code == Location.department_code,
                ),
                and_(
                    pref.location_id.is_(None),
                    pref.department_code.is_(None),
                    pref.region_code == Department.region_code,
                ),
                and_(
                    pref.location_id.is_(None),
                    pref.department_code.is_(None),
                    pref.region_code.is_(None),
                    pref.country_code == LOCATIONS_COUNTRY_CODE,
                ),
            ),
        )
        filters.append(
            or_(
                location_match,
                JobOffer.location_id.is_(None),
                JobOffer.remote_level == RemoteLevelEnum.full_remote,
            )
        )

    return filters


def create_offer_embedding(jobOffer: JobOffer, request: Request):
    model = request.app.state.ml_model

    jobOffer.embedding = model.encode(create_offer_string_feature(jobOffer))


# Hooks


def on_new_interaction(
    session: Session,
    student: StudentProfile,
    job_offer: JobOffer,
    changes: dict[str, datetime | None],
) -> StudentOfferInteraction:
    """
    Applies the dates sent by the frontend to the (student, offer) interactions.

    - Creates the pair if it does not exist yet
    - Writes each date of changes. A state absent from changes is untouched
    - Recomputes the score, then the student's embeddings when the score or the masked state changed
    - saved_at and masked_at can be cleared with None and keep their first date
    - Raises a 409 when None targets any other state that already has a date
    """

    session.execute(
        select(StudentProfile.id)
        .where(StudentProfile.id == student.id)
        .with_for_update()
    )
    # Insert the interaction or do nothing
    session.execute(
        insert(StudentOfferInteraction)
        .values(student_id=student.id, job_offer_id=job_offer.id)
        .on_conflict_do_nothing(index_elements=["student_id", "job_offer_id"])
    )
    interaction = session.scalars(
        select(StudentOfferInteraction)
        .where(
            StudentOfferInteraction.student_id == student.id,
            StudentOfferInteraction.job_offer_id == job_offer.id,
        )
        .execution_options(populate_existing=True)
    ).one()

    old_score = interaction.score
    was_masked = interaction.masked_at is not None

    for state, new_date in changes.items():
        current_date = getattr(interaction, state)

        if state in REVERSIBLE_STATES:
            if new_date is None or current_date is None:
                setattr(interaction, state, new_date)
            continue

        # Other states are reached once: their first date is kept
        if current_date is not None:
            if new_date is None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"{state} is already set and can not be cleared",
                )
            continue
        setattr(interaction, state, new_date)

    interaction.score = compute_interaction_score(interaction)

    is_masked = interaction.masked_at is not None
    if interaction.score != old_score or is_masked != was_masked:
        session.flush()
        update_interaction_embedding(session, student)
        update_student_embedding(student)

    return interaction


def on_user_create(user: User, request: Request):
    create_user_embedding(user, request)


def on_user_update(user: User, request: Request):
    create_user_embedding(user, request)


def on_user_delete(user: User, request: Request):
    pass


def on_jobOffer_create(jobOffer: JobOffer, request: Request):
    create_offer_embedding(jobOffer, request)


def on_jobOffer_update(jobOffer: JobOffer, request: Request):
    create_offer_embedding(jobOffer, request)


def on_get_similar_jobOffers(
    session: Session,
    jobOffer: JobOffer,
    student_id: int,
    page: int = 1,
    page_size: int = 5,
    max_candidatures: int = 50,
) -> tuple[list[JobOffer], int, int]:
    """
    Returns the top k offers similar to jobOffer.

    Search is performed in this order:
    - Perform hnsw search, excluding the source offer, closed offers, drafts, offers
      published more than a month ago, and offers the student masked, saved or applied for
    - Keep k * 5 nearest candidates
    - Re-rank them on a blend of similarity and recency, keep the k best
    """

    if jobOffer.embedding is None:
        return [], 0, 0

    session.execute(text("SET LOCAL hnsw.iterative_scan = strict_order;"))

    distance_expr = JobOffer.embedding.cosine_distance(jobOffer.embedding)
    similarity_expr = 1 - distance_expr

    subquery_pool = (
        select(JobOffer, similarity_expr.label("similarity"))
        .where(JobOffer.embedding.is_not(None))
        .where(JobOffer.is_confirmed.is_(True))
        .where(JobOffer.id != jobOffer.id)
        .where(JobOffer.active.is_(True))
        .where(
            JobOffer.published_at <= func.now(),
            JobOffer.published_at > func.now() - RECO_WINDOW,
            or_(JobOffer.expires_at > func.now(), JobOffer.expires_at.is_(None)),
        )
        .where(
            ~exists().where(
                StudentOfferInteraction.job_offer_id == JobOffer.id,
                StudentOfferInteraction.student_id == student_id,
                or_(
                    StudentOfferInteraction.masked_at.is_not(None),
                    StudentOfferInteraction.applied_at.is_not(None),
                    StudentOfferInteraction.saved_at.is_not(None),
                ),
            )
        )
        .order_by(distance_expr.asc())
        .limit(max_candidatures)
        .subquery()
    )

    age_seconds = func.extract("epoch", func.now() - subquery_pool.c.published_at)
    recency = 1 - age_seconds / RECO_WINDOW.total_seconds()
    score = (
        SIMILARITY_WEIGHT * subquery_pool.c.similarity
        + (1 - SIMILARITY_WEIGHT) * recency
    )

    offers_alias = aliased(JobOffer, subquery_pool)

    count_stmt = select(func.count()).select_from(subquery_pool)
    total_items = session.scalar(count_stmt) or 0
    total_pages = math.ceil(total_items / page_size) if total_items > 0 else 0

    offset = (page - 1) * page_size

    stmt = (
        select(offers_alias)
        .options(*job_offer_out_options(offers_alias))
        .order_by(score.desc())
        .offset(offset)
        .limit(page_size)
    )

    items = list(session.scalars(stmt).all())
    return items, total_items, total_pages


def on_get_recommended_jobOffers(
    session: Session,
    student: StudentProfile,
    page: int = 1,
    page_size: int = 10,
    max_candidatures: int = 100,
) -> tuple[list[JobOffer], int, int]:
    """
    Returns the top k closest offers to the student profile.
    """

    if student.embedding is None:
        return [], 0, 0

    session.execute(text("SET LOCAL hnsw.iterative_scan = strict_order;"))

    distance_expr = JobOffer.embedding.cosine_distance(student.embedding)
    similarity_expr = 1 - distance_expr

    def build_pool(preference_filters: list[ColumnElement[bool]]):
        return (
            select(JobOffer, similarity_expr.label("similarity"))
            .where(JobOffer.is_confirmed.is_(True))
            .where(JobOffer.embedding.is_not(None))
            .where(JobOffer.active.is_(True))
            .where(
                JobOffer.published_at <= func.now(),
                JobOffer.published_at > func.now() - RECO_WINDOW,
                or_(JobOffer.expires_at > func.now(), JobOffer.expires_at.is_(None)),
            )
            .where(
                ~exists().where(
                    StudentOfferInteraction.job_offer_id == JobOffer.id,
                    StudentOfferInteraction.student_id == student.id,
                    or_(
                        StudentOfferInteraction.masked_at.is_not(None),
                        StudentOfferInteraction.applied_at.is_not(None),
                        StudentOfferInteraction.saved_at.is_not(None),
                    ),
                )
            )
            .where(*preference_filters)
            .order_by(distance_expr.asc())
            .limit(max_candidatures)
            .subquery()
        )

    preference_filters = student_preference_filters(student)
    subquery_pool = build_pool(preference_filters)
    if preference_filters:
        nb_filtered = session.scalar(select(func.count()).select_from(subquery_pool))
        if (nb_filtered or 0) < MIN_RECO_WITH_PREFERENCES:
            subquery_pool = build_pool([])

    age_seconds = func.extract("epoch", func.now() - subquery_pool.c.published_at)
    recency = 1 - age_seconds / RECO_WINDOW.total_seconds()
    score = (
        SIMILARITY_WEIGHT * subquery_pool.c.similarity
        + (1 - SIMILARITY_WEIGHT) * recency
    )

    offers_alias = aliased(JobOffer, subquery_pool)

    count_stmt = select(func.count()).select_from(subquery_pool)
    total_items = session.scalar(count_stmt) or 0
    total_pages = math.ceil(total_items / page_size) if total_items > 0 else 0

    offset = (page - 1) * page_size
    stmt = (
        select(offers_alias)
        .options(*job_offer_out_options(offers_alias))
        .order_by(score.desc())
        .offset(offset)
        .limit(page_size)
    )
    items = list(session.scalars(stmt).all())

    return items, total_items, total_pages
