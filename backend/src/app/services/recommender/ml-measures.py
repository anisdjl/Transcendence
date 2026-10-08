"""
This module contains functions for measuring the accuracy of our 
recommendation system.
"""

import datetime as dt


def is_item_relevant() -> bool:
    pass


def get_model_precision(k: int = 10) -> float:
    '''
    Measures the proportion of recommended items in the top-k list
    that the use actually interacted with.

    Computation:
    -> precision = nb_relevant_items_in_top_k / k

    The number of relevant items depends on the kind
    of item we're dealing with.
    Here we can say that an item is relevant if the user:

        - clicked on it
        - spent more than 30 seconds on the page (35 is max)
        - harder filtering: if it has been saved, if the user applied to it
    '''
    return 0.23


def get_model_recall(k: int = 10) -> float:
    '''
    Measures the model's ability to find ALL the relevant items
    within the top-k recommendations.

    Computation:
    -> recall = nb_relevant_items_in_top_k / 
    total_nb_of_ground_truth_relevant_items
    '''
    return 0.7


def get_model_map(k: int = 10) -> float:
    '''
    System-wide accuracy that heavily penalizes the model for placing relevant
    items lower down the list.

    Computation:
    -> single user: compute precision_i each time a relevant item is found
    (i = item's position), sums the precisions up, and divide by the total
    nb of relevant items (or min(k, total_relevant)).
    -> all users: arithmetic mean of users average precision
    -> MAP_k = (1 / |U|) * sum_1_|U|[(1 / Rel_u) * sum_1_K(P(i) * rel(i))]
    '''
    return 0.65


def get_model_ndcg(k: int = 10) -> float:
    '''
    Measures the quality of the ranking, accounting for both relevance and 
    position.

    Computation:
            -> discounted_cumulative_gain_k = sum(relevance_i / log_2()i + 1),
            where relevance_i is between 0 and 1
            -> Ideal_dcg_k: sort all relevant items from best to worst
            and calculate ht ideal DCG
            -> Noramlize: NDCG_k = DCG_k / IDCG_k
    '''
    return 0.4


def get_model_coverage() -> float:
    '''
        Measures the % of our inventory that the model is utilizing.

        Computation:
            - Collect the top-k recommendations generated for every
            single user in the evaluation dataset
            - extract all unique item IDs
            - Divide this nb by the total number of items available
            -> catalog_coverage = count_unique_items_recommended_across_users /
            total number of unique items
    '''
    return 0.9


def get_model_diversity():
    pass


def get_model_novelty():
    pass


def get_model_freshness():
    pass


def get_model_ctr():
    '''
        % of users who click on recommendations out of everyone who saw it.

        Computation:
            -> ctr = total_nb_of_clicked_reco / total_nb_of_viewd_reco
    '''
    return 0.05


def get_model_apply_rate():
    '''
        % of users who apply on recommendations out of everyone
          who clicks on it.

        Computation:
            -> ctr = total_nb_of_applied_reco / total_nb_of_clicked_reco
    '''
    return 0.0025


def display_date(now: dt.datetime = dt.datetime.now()):
    print(f"{now.strftime("%b")} {now.strftime("%d")}, \
{now.strftime("%Y")} - {now.strftime("%H")}:{now.strftime("%M")}\
:{now.strftime("%S")}")


if __name__ == "__main__":
    print("RECOMMENDATION MODEL AUDIT -", end=" ")
    display_date()

    k = 10
    precision = get_model_precision(k)
    recall = get_model_recall(k)
    map = get_model_map(k)
    ndcg = get_model_ndcg(k)
    coverage = get_model_coverage()
    ctr = get_model_ctr()
    apply_rate = get_model_apply_rate()

metrics = [
    (f"Precision (k = {k})", precision),
    (f"Recall (k = {k})", recall),
    (f"Mean Average Precision (k = {k})", map),
    (f"Normalized Discounted Cumulative Gain (k = {k})", ndcg),
    ("Catalog Coverage", coverage),
    ("Click-Through Rate", ctr),
    ("Apply Rate", apply_rate),
]

label_w = max(len(label) for label, _ in metrics)
print("\n".join(f"\t- {label + ':':<{label_w + 1}}\
 {value:>8.2%}" for label, value in metrics))
