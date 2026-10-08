"""
Embeddings Generation

Useful text features:
- Job Title
- Job Description
- Skills
"""

from student import StudentProfile


def get_alpha(nb_interactions: int, limit: int = 1) -> float:
    return limit + (1. - limit) / (nb_interactions + 1)


def create_preferences_vector():
    pass


def create_interactions_vector():
    pass


def create_user_embedding(user_profile: StudentProfile) -> None:
    """
    Creates an embedding for a unique user profile.

    User Profile embedding is hybrid:
    - cold-start: based on its set preferences
    - active user: improve with its interactions

    user_profile = alpha * vec_preferences + (1 - alpha) * vec_interactions
    with alpha = limit + (1 - limit) / (nb_interactions + 1)
    -> 0 interactions: the user profile is 100% defined by its settings
    -> increasing interactions: the user profile is also defined by its
    interactions, but we keep a minimum participating coeff of its settings
    limit (from o to 1)
    """
    alpha = 1.0

    
    pass


def create_job_embedding():
    """
    Creates an embedding for a unique job offer.
    """
    pass


if __name__ == "__main__":
    print("coucou")
