from itertools import combinations

from algorithms.apriori import generate_frequent_1_itemsets, get_min_support_count


def reduce_transactions_by_frequent_items(transactions, frequent_items, min_length):
    """
    Remove useless items and transactions for the next Apriori level.

    A transaction shorter than min_length cannot contain a min_length-itemset.
    """
    reduced_transactions = []

    for transaction in transactions:
        reduced_transaction = {
            item for item in transaction if item in frequent_items
        }

        if len(reduced_transaction) >= min_length:
            reduced_transactions.append(reduced_transaction)

    return reduced_transactions


def generate_candidates(prev_frequent_itemsets, k):
    """Generate candidate k-itemsets from frequent (k-1)-itemsets."""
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
                break

    return candidates


def prune_candidates(candidates, prev_frequent_itemsets, k):
    """
    Remove candidates that violate the Apriori property.

    Every (k-1)-subset of a candidate must be frequent.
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


def count_support_reduced(transactions, candidates):
    """Count support using the reduced transaction list."""
    support_counts = {candidate: 0 for candidate in candidates}

    for transaction in transactions:
        for candidate in candidates:
            if candidate.issubset(transaction):
                support_counts[candidate] += 1

    return support_counts


def get_items_from_itemsets(itemsets):
    """Return the set of items that appear in a dictionary of itemsets."""
    items = set()

    for itemset in itemsets:
        items.update(itemset)

    return items


def optimized_reduced_apriori(transactions, min_sup):
    """Run Apriori with transaction reduction at each candidate level."""
    min_sup_count = get_min_support_count(min_sup, len(transactions))
    frequent_itemsets_by_level = {}
    candidate_counts_by_level = {}
    transactions_by_level = {1: len(transactions)}

    frequent_1_itemsets = generate_frequent_1_itemsets(transactions, min_sup_count)
    frequent_itemsets_by_level[1] = frequent_1_itemsets
    candidate_counts_by_level[1] = len(
        {frozenset({item}) for transaction in transactions for item in transaction}
    )

    current_transactions = transactions
    prev_frequent_itemsets = frequent_1_itemsets
    k = 2

    while prev_frequent_itemsets:
        frequent_items = get_items_from_itemsets(prev_frequent_itemsets)
        current_transactions = reduce_transactions_by_frequent_items(
            current_transactions, frequent_items, k
        )
        transactions_by_level[k] = len(current_transactions)

        candidates = generate_candidates(prev_frequent_itemsets, k)
        candidates = prune_candidates(candidates, prev_frequent_itemsets, k)
        candidate_counts_by_level[k] = len(candidates)

        if not candidates:
            break

        support_counts = count_support_reduced(current_transactions, candidates)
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
        "transactions_by_level": transactions_by_level,
    }
