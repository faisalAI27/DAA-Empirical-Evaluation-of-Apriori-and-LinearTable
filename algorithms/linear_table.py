from itertools import combinations

from algorithms.apriori import get_min_support_count


def build_item_mapping(transactions):
    """Assign each unique item a deterministic bit position."""
    all_items = sorted({item for transaction in transactions for item in transaction})
    item_to_bit = {item: index for index, item in enumerate(all_items)}
    bit_to_item = {index: item for item, index in item_to_bit.items()}

    return item_to_bit, bit_to_item


def transaction_to_bitmask(transaction, item_to_bit):
    """Convert one transaction set into an integer bitmask."""
    mask = 0

    for item in transaction:
        bit_index = item_to_bit[item]
        mask = mask | (1 << bit_index)

    return mask


def convert_transactions_to_bitmasks(transactions, item_to_bit):
    """Convert all transactions into integer bitmasks."""
    return [
        transaction_to_bitmask(transaction, item_to_bit)
        for transaction in transactions
    ]


def itemset_to_bitmask(itemset, item_to_bit):
    """Convert an itemset into an integer bitmask."""
    mask = 0

    for item in itemset:
        bit_index = item_to_bit[item]
        mask = mask | (1 << bit_index)

    return mask


def bitmask_to_itemset(mask, bit_to_item):
    """Convert an integer bitmask back into a frozenset of original items."""
    items = []
    bit_index = 0

    while mask:
        if mask & 1:
            items.append(bit_to_item[bit_index])

        mask = mask >> 1
        bit_index += 1

    return frozenset(items)


def generate_frequent_1_itemsets_bit(transactions, min_sup_count, item_to_bit):
    """Count support of single items before starting larger bitwise counts."""
    item_counts = {
        frozenset({item}): 0
        for item in sorted(item_to_bit)
    }

    for transaction in transactions:
        for item in transaction:
            itemset = frozenset({item})
            item_counts[itemset] += 1

    frequent_itemsets = {
        itemset: support
        for itemset, support in item_counts.items()
        if support >= min_sup_count
    }

    return dict(sorted(frequent_itemsets.items(), key=lambda pair: sorted(pair[0])))


def generate_candidates(prev_frequent_itemsets, k):
    """
    Generate candidate k-itemsets from frequent (k-1)-itemsets.

    This is the same Apriori join idea, but later support counting is done
    using bitmasks instead of repeated set subset checks.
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
    Apply the Apriori property before bitwise support counting.

    Every (k-1)-subset of a candidate must be present in the previous frequent
    itemset level.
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


def count_support_bitwise(transaction_masks, candidates, item_to_bit):
    """Count candidate support using bitwise containment checks."""
    support_counts = {candidate: 0 for candidate in candidates}
    candidate_masks = {
        candidate: itemset_to_bitmask(candidate, item_to_bit)
        for candidate in candidates
    }

    for transaction_mask in transaction_masks:
        for candidate, candidate_mask in candidate_masks.items():
            if (transaction_mask & candidate_mask) == candidate_mask:
                support_counts[candidate] += 1

    return support_counts


def linear_table_fim(transactions, min_sup):
    """Run a simplified LinearTable-style frequent itemset mining algorithm."""
    min_sup_count = get_min_support_count(min_sup, len(transactions))
    item_to_bit, bit_to_item = build_item_mapping(transactions)
    transaction_masks = convert_transactions_to_bitmasks(transactions, item_to_bit)
    frequent_itemsets_by_level = {}
    candidate_counts_by_level = {}

    frequent_1_itemsets = generate_frequent_1_itemsets_bit(
        transactions, min_sup_count, item_to_bit
    )
    frequent_itemsets_by_level[1] = frequent_1_itemsets
    candidate_counts_by_level[1] = len(item_to_bit)

    prev_frequent_itemsets = frequent_1_itemsets
    k = 2

    while prev_frequent_itemsets:
        candidates = generate_candidates(prev_frequent_itemsets, k)
        candidates = prune_candidates(candidates, prev_frequent_itemsets, k)
        candidate_counts_by_level[k] = len(candidates)

        if not candidates:
            break

        support_counts = count_support_bitwise(
            transaction_masks, candidates, item_to_bit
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
