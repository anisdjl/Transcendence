"""
Hooks contains functions triggered by HTTP requests on users and items.
"""

from fastapi import Request
from sqlalchemy import select, text
from sqlalchemy.orm import Session
from app.database import engine
from app.models import JobOffer, Skill, User
from datetime import timedelta

def create_user_string_feature(user: User) -> str:
    """
    Creates a string that concatenates useful infos about a user.

    The returned string will be used as input for our embedding model.

    It should be syntaxically close to an offer string.
    """

    str = "Role: " + ". "

    # for i in range(len(user.skills)):
    #     if i == 0:
    #         str += "Skills: "
    #     str_skill = Skill[user.skills[i].skill_id]
    #     str += str_skill
    #     if i < len(user.skills):
    #         str += ", "
    #     else:
    #         str += ". "

    # if user.description is not None:
    #     str += "Description: "
    #     str += user.description

    return str


def create_offer_string_feature(offer: JobOffer) -> str:
    """
    Creates a string that concatenates useful infos about an offer.

    The returned string will be used as input for our embedding model.
    """

    str_offer = "Role: " + offer.title + ". "

    for i in range(len(offer.skills)):
        if i == 0:
            str_offer += "Skills: "
        str_skill = Skill[offer.skills[i].skill_id]
        str_offer += str_skill
        if i != len(offer.skills) - 1:
            str_offer += ", "

    if len(offer.skills) != 0:
        str_offer += ". "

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


def create_offer_embedding(jobOffer: JobOffer, request: Request):
    model = request.app.state.ml_model

    jobOffer.embedding = model.encode(create_offer_string_feature(jobOffer))

# Hooks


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
        user: User,
        request: Request,
        k: int = 5) -> list[JobOffer]:
    """
    Returns the top k offers similar to jobOffer.

    Search is performed in this order:
    - Perform hbsw search
    - Remove offers the user already applied for
    - Remove outdated offers (> 1 month)
    - Keep 10 best offers
    """

    session.execute(text("SET LOCAL hnsw.iterative_scan = strict_order;"))

    distance_expr = JobOffer.embedding.cosine_distance(jobOffer.embedding)
    similarity_expr = 1 - distance_expr

    subquery_pool = (
        select(
            JobOffer,
            similarity_expr.label('similarity')
        )
        # .where(~JobOffer.id.in_(user.)) : where user didnt applied to it
        .where(JobOffer.id != jobOffer.id)
        .where(timedelta(days=0) <= JobOffer.published_at < timedelta(days=30))
        .order_by(distance_expr.asc())
        .limit(k * 5)
        .subquery()
    )

    stmt = (
        select(subquery_pool)
        .order_by(
            subquery_pool.c.similarity.desc(),
            subquery_pool.c.published_at.desc()
        )
        .limit(k)
    )

    return session.execute(stmt).all()
