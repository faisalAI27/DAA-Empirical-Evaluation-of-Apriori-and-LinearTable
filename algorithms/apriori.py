from itertools import combinations
from math import ceil


def load_transactions(file_path):
    """
    Read a FIMI-style transaction file.

    Each line is one transaction and contains integer items separated by spaces.
    Empty lines are skipped.
    """
    transactions = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            stripped_line = line.strip()

            if not stripped_line:
                continue

            transaction = {int(item) for item in stripped_line.split()}
            transactions.append(transaction)

    return transactions


def get_min_support_count(min_sup, total_transactions):
    """
    Convert minimum support into an absolute support count.

    min_sup can be:
    - a float between 0 and 1, such as 0.5
    - an integer >= 1, such as 3
    """
    if total_transactions <= 0:
        raise ValueError("total_transactions must be greater than 0")

    if isinstance(min_sup, float) and 0 < min_sup <= 1:
        return ceil(min_sup * total_transactions)

    if isinstance(min_sup, int) and min_sup >= 1:
        return min_sup

    raise ValueError("min_sup must be a float between 0 and 1, or an integer >= 1")


def generate_frequent_1_itemsets(transactions, min_sup_count):
    """Count single items and keep only those meeting minimum support."""
    item_counts = {}

    for transaction in transactions:
        for item in transaction:
            itemset = frozenset({item})
            item_counts[itemset] = item_counts.get(itemset, 0) + 1

    frequent_itemsets = {
        itemset: support
        for itemset, support in item_counts.items()
        if support >= min_sup_count
    }

    return dict(sorted(frequent_itemsets.items(), key=lambda pair: sorted(pair[0])))


def generate_candidates(prev_frequent_itemsets, k):
    """
    Generate candidate k-itemsets from frequent (k-1)-itemsets.

    Apriori joins two frequent itemsets only when their first k-2 sorted items
    match. This avoids many duplicate and invalid joins.
    """
    candidates = set()
    prev_itemsets = sorted([tuple(sorted(itemset)) for itemset in prev_frequent_itemsets])

    for i in range(len(prev_itemsets)):
        for j in range(i + 1, len(prev_itemsets)):
            first_itemset = prev_itemsets[i]
            second_itemset = prev_itemsets[j]

            if first_itemset[: k - 2] == second_itemset[: k - 2]:
                candidate = frozenset(first_itemset) | frozenset(second_itemset)

                if len(candidate) == k:
                    candidates.add(candidate)
            else:
                # Since itemsets are sorted, later itemsets will not match either.
                break

    return candidates


def prune_candidates(candidates, prev_frequent_itemsets, k):
    """
    Remove candidates that violate the Apriori property.

    A k-itemset can be frequent only if all of its (k-1)-subsets are frequent.
    """
    pruned_candidates = set()
    prev_frequent_set = set(prev_frequent_itemsets)

    for candidate in candidates:
        all_subsets_frequent = True

        for subset in combinations(candidate, k - 1):
            if frozenset(subset) not in prev_frequent_set:
                all_subsets_frequent = False
                break

        if all_subsets_frequent:
            pruned_candidates.add(candidate)

    return pruned_candidates


def count_support(transactions, candidates):
    """Count how many transactions contain each candidate itemset."""
    support_counts = {candidate: 0 for candidate in candidates}

    for transaction in transactions:
        for candidate in candidates:
            if candidate.issubset(transaction):
                support_counts[candidate] += 1

    return support_counts


def apriori(transactions, min_sup):
    """Run the complete Apriori algorithm."""
    min_sup_count = get_min_support_count(min_sup, len(transactions))
    frequent_itemsets_by_level = {}
    candidate_counts_by_level = {}

    frequent_1_itemsets = generate_frequent_1_itemsets(transactions, min_sup_count)
    frequent_itemsets_by_level[1] = frequent_1_itemsets
    candidate_counts_by_level[1] = len(
        {frozenset({item}) for transaction in transactions for item in transaction}
    )

    prev_frequent_itemsets = frequent_1_itemsets
    k = 2

    while prev_frequent_itemsets:
        candidates = generate_candidates(prev_frequent_itemsets, k)
        candidates = prune_candidates(candidates, prev_frequent_itemsets, k)
        candidate_counts_by_level[k] = len(candidates)

        if not candidates:
            break

        support_counts = count_support(transactions, candidates)
        current_frequent_itemsets = {
            itemset: support
            for itemset, support in support_counts.items()
            if support >= min_sup_count
        }
        current_frequent_itemsets = dict(
            sorted(current_frequent_itemsets.items(), key=lambda pair: sorted(pair[0]))
        )

        if not current_frequent_itemsets:
            break

        frequent_itemsets_by_level[k] = current_frequent_itemsets
        prev_frequent_itemsets = current_frequent_itemsets
        k += 1

    all_frequent_itemsets = {}
    for level_itemsets in frequent_itemsets_by_level.values():
        all_frequent_itemsets.update(level_itemsets)

    total_candidates_generated = sum(candidate_counts_by_level.values())
    total_frequent_itemsets = len(all_frequent_itemsets)

    return {
        "frequent_itemsets_by_level": frequent_itemsets_by_level,
        "all_frequent_itemsets": all_frequent_itemsets,
        "candidate_counts_by_level": candidate_counts_by_level,
        "total_candidates_generated": total_candidates_generated,
        "total_frequent_itemsets": total_frequent_itemsets,
    }
