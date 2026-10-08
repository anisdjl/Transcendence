"""
Embeddings Generation

Useful text features:
- Job Title
- Job Description
- Skills
"""

from app.models.student import StudentProfile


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

    # Step 1: create a string that represents a student profile:
    # Emploi recherche: {}. Competences: {}. Formation: {}, Experience professionnelle: {}.

    # Step 2: get_the-embedding of this text

    vect_pref = create_preferences_vector()

    # Step 3: get nb_interactions and get the interaction vector

    # Lecture de la db -> get_nb_interactions()
    
    vect_inter = create_interactions_vector()

    alpha = get_alpha(0, 0.5)

    final_user_embedding = alpha * vect_pref + (1 - alpha) * vect_inter

    print("User Id: {}, User Embedding: {}".format(user_profile.user_id, ))
    # Update the user embedding field


def create_job_embedding():
    """
    Creates an embedding for a unique job offer.
    """
    pass


if __name__ == "__main__":
    print("coucou")
