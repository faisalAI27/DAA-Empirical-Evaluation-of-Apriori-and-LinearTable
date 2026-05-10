from itertools import combinations

from algorithms.apriori import generate_frequent_1_itemsets, get_min_support_count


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


def count_support_early_stop(transactions, candidates, min_sup_count):
    """
    Count support and stop weak candidates early.

    If current_support + remaining_transactions is below min_sup_count, the
    candidate can no longer become frequent, so counting stops for that
    candidate.
    """
    support_counts = {}
    early_stop_count = 0
    transaction_checks = 0
    total_transactions = len(transactions)

    for candidate in candidates:
        support = 0
        stopped_early = False

        for index, transaction in enumerate(transactions):
            remaining_transactions = total_transactions - index

            if support + remaining_transactions < min_sup_count:
                stopped_early = True
                break

            transaction_checks += 1

            if candidate.issubset(transaction):
                support += 1

        support_counts[candidate] = support

        if stopped_early:
            early_stop_count += 1

    return support_counts, early_stop_count, transaction_checks


def optimized_early_stop_apriori(transactions, min_sup):
    """Run Apriori with early stopping during support counting."""
    min_sup_count = get_min_support_count(min_sup, len(transactions))
    frequent_itemsets_by_level = {}
    candidate_counts_by_level = {}
    early_stopped_candidates_by_level = {}
    transaction_checks_by_level = {}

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

        support_counts, early_stop_count, transaction_checks = (
            count_support_early_stop(transactions, candidates, min_sup_count)
        )
        early_stopped_candidates_by_level[k] = early_stop_count
        transaction_checks_by_level[k] = transaction_checks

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
        "early_stopped_candidates_by_level": early_stopped_candidates_by_level,
        "transaction_checks_by_level": transaction_checks_by_level,
    }
