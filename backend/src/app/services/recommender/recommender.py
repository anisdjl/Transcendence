
'''
Recommender's pipeline:

Each night, when the db is updated, we attribute a similarity score to each job offer with each user.

The score is computed this way:
	- SQL filter on 'hard features': location, contract type, salary range... Based on the user's preferences.
	Eliminated candidates get a score of 0.
	- Winners' text features are vectorized, we choose look-alike texts that we can compare:
		- level 1: user's seek role / job's role or title
		- level 2: user's xp + education + small description of what is looking for / job's description
		- level 3: user's skills / job's looked skills
		- ... Any other pertinent features
	- We compute the cosine similarity of each pair of vector
	- We aggregate them to compute the total cosine similarity between a user's profile and a job offer
		Each cosine_sim is ponderated (total coeff = 1)
	- Finally, the regular database is filled with the corresponding score.

	- When printing the offers, show those with the highest scores and the most recent value.
'''

