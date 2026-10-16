"""
Hooks contains functions triggered by HTTP requests on users and items.
"""

from fastapi import Request

from app.models import JobOffer, User, JobSkill, Skill, StudentProfile


def create_user_string_feature(user: User) -> str:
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
    str = "Role: " + offer.title + ". "

    for i in range(len(offer.skills)):
        if i == 0:
            str += "Skills: "
        str_skill = Skill[offer.skills[i].skill_id]
        str += str_skill
        if i < len(offer.skills):
            str += ", "
        else:
            str += ". "

    if offer.description is not None:
        str += "Description: "
        str += offer.description

    return str


async def create_user_embedding(user: User, request: Request):
    """
    Creates an embedding for one user.

    u_e = a * pref_e + (1 - a) * inter_e
    a: interactions learning rate (a = lim + lim / (1 + nb_inter))
    with 0 <= limit <= 1
    pref_e: embedding of a user based on its preferences (cold start)
    inter_e: embedding of a user built on its interactions
    """
    model = request.state.ml_model


async def create_offer_embedding(jobOffer: JobOffer, request: Request):
    model = request.state.ml_model


# Hooks


def on_user_create(user: User, request: Request):
    print("Hook called: on_user_create")


def on_user_update(user: User, request: Request):
    print("Hook called: on_user_update")


def on_user_delete(user: User, request: Request):
    print("Hook called: on_user_delete")


def on_jobOffer_create(jobOffer: JobOffer, request: Request):
    print("Hook called: on_jobOffer_create")


def on_jobOffer_update(jobOffer: JobOffer, request: Request):
    print("Hook called: on_jobOffer_update")


def on_jobOffer_delete(jobOffer: JobOffer, request: Request):
    print("Hook called: on_jobOffer_delete")
