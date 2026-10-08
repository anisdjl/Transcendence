'''
Recommender's pipeline:

Each night, when the db is updated, we attribute a similarity
score to each job offer with each user.

The score is computed this way:
    - SQL filter on 'hard features': location, contract type, salary range...
    Based on the user's preferences.
    Eliminated candidates get a score of 0.
    - Winners' text features are vectorized, we choose look-alike
    texts that we can compare:
        - level 1: user's seek role / job's role or title
        - level 2: user's xp + education + small description of what
        is looking for / job's description
        - level 3: user's skills / job's looked skills
        - ... Any other pertinent features
    - We compute the cosine similarity of each pair of vector
    - We aggregate them to compute the total cosine similarity between
    a user's profile and a job offer
        Each cosine_sim is ponderated (total coeff = 1)
    - Finally, the regular database is filled with the corresponding score.

    - When printing the offers, show those with the highest scores and
    the most recent value.
'''

from fastapi import FastAPI


app = FastAPI()


def get_filtered_candidates(user_id: str) -> list[job_id: str]:
    '''
        This functions look at a user's preferences and at
        available job offers.
        It returns a list of job_id corresponding to the job
        offers that respect:
            - job.location is in user's preffered locations
            - job.salary range is in the user's preferred salary range
            (if no info: yes)
            - job.contract_type is in the user's preferred contracts
    '''
    pass


def vectorize_user_profile():
    '''
        This function creates semantic embeddings of a user and store
        it in the db using pgvector:
        Each user has these vectors:
            - v0: 'target role / position' (list)
            - v1: 'experiences' + 'education' + 'free text'
            - v3: 'skills'
    '''
    pass


def vectorize_job_offer():
    '''
        This function creates semantic embeddings of a job offer and store
        it in the db using pgvector:
        Each offer has these vectors:
            - v0: 'job title'
            - v1: 'job description'
            - v3: 'skills'
    '''
    pass


def compute_cosin_similarities():
    '''
        For each job offer, this function walks through v0, v1, v2, ... and
        computes the cosine_similarity
        with each user's v0, v1, v2, v3...
        Then it sums them up in the total similarity with this user
        and store it.

    '''
    pass


def generate_candidates():
    '''
        This
    '''
    pass


if __name__ == "__main__":
    print("Executed as main")
else:
    print("Executed as imported")