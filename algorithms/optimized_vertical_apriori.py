from itertools import combinations

from algorithms.apriori import get_min_support_count


def build_vertical_tid_bitsets(transactions):
    """
    Build one transaction-ID bitset for each item.

    If an item appears in transaction tid, bit tid is set in that item's bitset.
    """
    item_tid_bitsets = {}

    for tid, transaction in enumerate(transactions):
        tid_bit = 1 << tid

        for item in transaction:
            item_tid_bitsets[item] = item_tid_bitsets.get(item, 0) | tid_bit

    return dict(sorted(item_tid_bitsets.items()))


def generate_frequent_1_itemsets_vertical(item_tid_bitsets, min_sup_count):
    """Find frequent 1-itemsets using bit_count support."""
    frequent_1_itemsets = {}
    itemset_tid_bitsets = {}

    for item, tid_bitset in sorted(item_tid_bitsets.items()):
        support = tid_bitset.bit_count()

        if support >= min_sup_count:
            itemset = frozenset({item})
            frequent_1_itemsets[itemset] = support
            itemset_tid_bitsets[itemset] = tid_bitset

    return frequent_1_itemsets, itemset_tid_bitsets


def generate_candidates(prev_frequent_itemsets, k):
    """
    Generate candidate k-itemsets from frequent (k-1)-itemsets.

    This keeps the same Apriori join logic as the baseline implementation.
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


def calculate_candidate_tid_bitset(candidate, single_item_tid_bitsets):
    """
    Calculate a candidate item's TID bitset by intersecting item bitsets.

    Bitwise AND keeps only transaction IDs that contain every item in the
    candidate.
    """
    sorted_items = sorted(candidate)

    def get_single_item_tid_bitset(item):
        if item in single_item_tid_bitsets:
            return single_item_tid_bitsets[item]

        return single_item_tid_bitsets[frozenset({item})]

    candidate_tid_bitset = get_single_item_tid_bitset(sorted_items[0])

    for item in sorted_items[1:]:
        candidate_tid_bitset = candidate_tid_bitset & get_single_item_tid_bitset(item)

    return candidate_tid_bitset


def count_support_vertical(candidates, single_item_tid_bitsets):
    """Count candidate support using vertical TID bitsets."""
    support_counts = {}
    candidate_tid_bitsets = {}

    for candidate in candidates:
        candidate_tid_bitset = calculate_candidate_tid_bitset(
            candidate, single_item_tid_bitsets
        )
        support_counts[candidate] = candidate_tid_bitset.bit_count()
        candidate_tid_bitsets[candidate] = candidate_tid_bitset

    return support_counts, candidate_tid_bitsets


def optimized_vertical_apriori(transactions, min_sup):
    """Run optimized Apriori using vertical transaction-ID bitsets."""
    min_sup_count = get_min_support_count(min_sup, len(transactions))
    single_item_tid_bitsets = build_vertical_tid_bitsets(transactions)
    frequent_itemsets_by_level = {}
    candidate_counts_by_level = {}

    frequent_1_itemsets, _ = (
        generate_frequent_1_itemsets_vertical(single_item_tid_bitsets, min_sup_count)
    )
    frequent_itemsets_by_level[1] = frequent_1_itemsets
    candidate_counts_by_level[1] = len(single_item_tid_bitsets)

    prev_frequent_itemsets = frequent_1_itemsets
    k = 2

    while prev_frequent_itemsets:
        candidates = generate_candidates(prev_frequent_itemsets, k)
        candidates = prune_candidates(candidates, prev_frequent_itemsets, k)
        candidate_counts_by_level[k] = len(candidates)

        if not candidates:
            break

        support_counts, _ = count_support_vertical(
            candidates, single_item_tid_bitsets
        )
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
