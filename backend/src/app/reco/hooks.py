"""
Hooks contains functions triggered by HTTP requests on users and items.
"""

from fastapi import Request

from app.models import User, JobOffer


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
    pass


async def create_offer_embedding(jobOffer: JobOffer, request: Request):
    model = request.state.ml_model
    pass
