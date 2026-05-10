def format_itemset(itemset):
    """Format an itemset deterministically for validation messages."""
    return "{" + ", ".join(str(item) for item in sorted(itemset)) + "}"


def compare_outputs(result1, result2):
    """
    Compare two frequent itemset mining outputs.

    The comparison checks both discovered itemsets and their support counts.
    Returns a tuple: (is_same, differences).
    """
    itemsets1 = result1["all_frequent_itemsets"]
    itemsets2 = result2["all_frequent_itemsets"]
    keys1 = set(itemsets1)
    keys2 = set(itemsets2)
    differences = []

    only_in_first = sorted(keys1 - keys2, key=lambda itemset: sorted(itemset))
    only_in_second = sorted(keys2 - keys1, key=lambda itemset: sorted(itemset))

    for itemset in only_in_first:
        differences.append(
            f"Only in first result: {format_itemset(itemset)} "
            f"with support {itemsets1[itemset]}"
        )

    for itemset in only_in_second:
        differences.append(
            f"Only in second result: {format_itemset(itemset)} "
            f"with support {itemsets2[itemset]}"
        )

    shared_itemsets = sorted(keys1 & keys2, key=lambda itemset: sorted(itemset))

    for itemset in shared_itemsets:
        support1 = itemsets1[itemset]
        support2 = itemsets2[itemset]

        if support1 != support2:
            differences.append(
                f"Support mismatch for {format_itemset(itemset)}: "
                f"first={support1}, second={support2}"
            )

    return len(differences) == 0, differences
