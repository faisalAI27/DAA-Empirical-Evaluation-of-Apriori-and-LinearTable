# Frequent Itemset Mining Project

This project compares the classical Apriori algorithm for frequent itemset
mining with a modern LinearTable-style frequent itemset mining approach and
optimized Apriori strategies. The current version contains five algorithms and
a small experiment framework.

## What Is Apriori?

Apriori is a classical algorithm used to find frequent itemsets in transaction
data. A frequent itemset is a group of items that appears together in at least a
minimum number of transactions.

The main idea is the Apriori property:

If an itemset is frequent, then all of its subsets must also be frequent.

This allows the algorithm to prune candidates early and avoid checking many
itemsets that cannot possibly be frequent.

## What Is LinearTable-Style FIM?

The LinearTable-inspired implementation stores each transaction as an integer
bitmask. Each item is assigned a bit position, and support counting uses bitwise
checks.

Apriori checks whether a candidate itemset is a subset of each transaction using
sets. The LinearTable-style version converts transactions and candidates into
binary form and checks containment with:

```python
(transaction_mask & candidate_mask) == candidate_mask
```

Both implementations return the same frequent itemsets for the same dataset and
minimum support.

## Optimization Strategy 1: Vertical TID Bitset Apriori

Baseline Apriori scans the transaction list repeatedly when counting support for
candidate itemsets. Vertical Apriori stores transaction IDs for each item as an
integer bitset.

For example, if item `1` appears in transactions `T0` and `T1`, its bitset is
`0b011`. To count support for an itemset, the algorithm performs bitwise AND on
the item bitsets and then uses `int.bit_count()`.

This reduces repeated transaction scanning and can improve support counting,
especially when many candidate itemsets are generated.

## Optimization Strategy 2: Transaction Reduction Apriori

Baseline Apriori scans all transactions at every candidate level. Transaction
Reduction Apriori removes items that are no longer useful and discards
transactions that are too short to contain the next larger itemset.

A transaction shorter than `k` cannot contain a `k`-itemset. After globally
infrequent items are removed, many transactions become shorter, so future
support counting scans less data.

This optimization is especially useful when transactions shrink after removing
infrequent items.

## Optimization Strategy 3: Early-Stopping Apriori

Early-Stopping Apriori avoids unnecessary transaction checks while counting a
candidate's support.

During counting, if the current support plus the remaining unchecked
transactions is still less than `min_sup`, the candidate cannot become
frequent. Counting for that candidate stops immediately.

This is useful when `min_sup` is high or when many candidates are weak, because
the algorithm avoids scanning the rest of the dataset for candidates that are
already impossible to keep.

## Project Structure

```text
fim_project/
├── datasets/
│   └── sample.txt
├── algorithms/
│   ├── __init__.py
│   ├── apriori.py
│   ├── linear_table.py
│   ├── optimized_early_stop_apriori.py
│   ├── optimized_reduced_apriori.py
│   └── optimized_vertical_apriori.py
├── experiments/
│   ├── __init__.py
│   ├── final_summary.py
│   ├── generate_plots.py
│   ├── generate_report_tables.py
│   ├── merge_final_summaries.py
│   ├── metrics.py
│   ├── prepare_graph_data.py
│   ├── run_benchmark_suite.py
│   ├── run_connect_safe_experiments.py
│   ├── run_experiments.py
│   ├── run_final_experiments.py
│   ├── summarize_results.py
│   └── validation.py
├── scripts/
│   ├── check_datasets.py
│   ├── create_benchmark_samples.py
│   ├── create_connect_small_samples.py
│   ├── create_sample_dataset.py
│   ├── dataset_stats.py
│   └── download_fimi_datasets.py
├── results/
│   └── .gitkeep
├── main.py
├── README.md
└── requirements.txt
```

## Dataset Format

The dataset uses a simple FIMI-style format:

- Each line is one transaction.
- Items are integers.
- Items are separated by spaces.

Example:

```text
1 2 3
1 2
1 3
```

## How To Run

From inside the `fim_project` folder, run:

```bash
python main.py --algorithm apriori --dataset datasets/sample.txt --min_sup 3
```

On some systems, especially macOS, use `python3` instead of `python`.

To run the LinearTable-style algorithm:

```bash
python main.py --algorithm linear_table --dataset datasets/sample.txt --min_sup 3
```

To run optimized Vertical Apriori:

```bash
python main.py --algorithm vertical_apriori --dataset datasets/sample.txt --min_sup 3
```

To run Transaction Reduction Apriori:

```bash
python main.py --algorithm reduced_apriori --dataset datasets/sample.txt --min_sup 3
```

To run Early-Stopping Apriori:

```bash
python main.py --algorithm early_stop_apriori --dataset datasets/sample.txt --min_sup 3
```

To run both algorithms on the same input:

```bash
python main.py --algorithm both --dataset datasets/sample.txt --min_sup 3
```

To run all algorithms:

```bash
python main.py --algorithm all --dataset datasets/sample.txt --min_sup 3
```

Fractional minimum support is also supported:

```bash
python main.py --algorithm apriori --dataset datasets/sample.txt --min_sup 0.4
```

For example, with 8 transactions, `--min_sup 0.5` means the minimum support
count is `ceil(0.5 * 8) = 4`.

To save a single run as a CSV file:

```bash
python main.py --algorithm apriori --dataset datasets/sample.txt --min_sup 3 --save_results results/single_run.csv
```

To use only the first N transactions from a dataset:

```bash
python main.py --algorithm apriori --dataset datasets/chess.dat --max_transactions 1000 --min_sup 0.7
```

## Benchmark Datasets

The project includes a helper script that tries to download common FIMI
benchmark datasets into the `datasets/` folder:

```bash
python scripts/download_fimi_datasets.py
```

Expected dataset files after download or manual placement:

- `datasets/chess.dat`
- `datasets/connect.dat`
- `datasets/accidents.dat`

If automatic download fails, download the datasets manually from a FIMI
repository and place them in `datasets/`.

To check dataset statistics:

```bash
python scripts/dataset_stats.py --dataset datasets/sample.txt
```

To create a smaller dataset from the first N transactions:

```bash
python scripts/create_sample_dataset.py --input datasets/chess.dat --output datasets/chess_1000.dat --limit 1000
```

Full Apriori on dense datasets such as Chess, Connect, and Accidents can be very
slow at low minimum support. Start with sampled datasets or `--max_transactions`
and use high `min_sup` values before running larger experiments.

## Running Multiple Experiments

Use the experiment runner to test the same dataset with multiple minimum
support values:

```bash
python -m experiments.run_experiments --algorithm apriori --dataset datasets/sample.txt --min_sups 2 3 4 --output results/apriori_sample_results.csv
```

Each experiment is run 3 times by default, and the output CSV stores averaged
time and memory values. The output CSV contains one row per minimum support
value.

To choose the number of repeated runs:

```bash
python -m experiments.run_experiments --algorithm linear_table --dataset datasets/sample.txt --min_sups 2 3 4 --runs 5 --output results/linear_table_sample_results.csv
```

To compare both algorithms in one CSV:

```bash
python -m experiments.run_experiments --algorithm both --dataset datasets/sample.txt --min_sups 2 3 4 --runs 3 --validate --output results/comparison_sample_results.csv
```

To compare Apriori, LinearTable, VerticalApriori, ReducedApriori, and
EarlyStopApriori:

```bash
python -m experiments.run_experiments --algorithm all --dataset datasets/sample.txt --min_sups 2 3 4 --runs 3 --validate --output results/all_sample_comparison.csv
```

For benchmark testing on a safe subset:

```bash
python -m experiments.run_experiments --algorithm all --dataset datasets/chess.dat --max_transactions 1000 --min_sups 0.98 0.99 1.0 --runs 3 --validate --output results/chess_sample_comparison.csv
```

## Running Real Benchmark Dataset Experiments

After downloading or manually placing benchmark datasets in `datasets/`, inspect
what is available:

```bash
python3 scripts/check_datasets.py
```

Create controlled 500- and 1000-transaction samples from Chess, Connect, and
Accidents:

```bash
python3 scripts/create_benchmark_samples.py
```

Run the safe benchmark suite on those samples:

```bash
python3 -m experiments.run_benchmark_suite
```

The benchmark suite has a per-case safety timeout. If Apriori becomes too slow
for a dense sample and support value, that case is skipped instead of blocking
the whole run.

The suite uses very high support values for dense Chess and Connect samples.
Lower values such as `0.8` on Chess can generate thousands of frequent
combinations even on 500 transactions.

Summarize the comparison CSV:

```bash
python3 -m experiments.summarize_results --input results/benchmark_sample_comparison.csv
```

Start with samples and high `min_sup`. Full dense datasets with low `min_sup`
can make Apriori very slow.

## Final Experiment Commands

Run the controlled final experiments used for report writing:

```bash
python3 -m experiments.run_final_experiments --runs 3 --timeout 10
```

The final runner uses benchmark samples and high `min_sup` values. Each
algorithm/minimum-support case has a safety timeout. Timed-out cases are saved
in the CSV with `status=skipped_timeout` instead of blocking the full run.

Create a clean report summary:

```bash
python3 -m experiments.final_summary --input results/final_experiment_results.csv --output results/final_summary.csv
```

Prepare graph-ready CSV files:

```bash
python3 -m experiments.prepare_graph_data --input results/final_summary.csv
```

## Report Artifacts

Create smaller Connect samples and run a safer Connect-only retry:

```bash
python3 scripts/create_connect_small_samples.py
python3 -m experiments.run_connect_safe_experiments
python3 -m experiments.connect_summary
python3 -m experiments.merge_final_summaries
```

Generate plots and Markdown tables for the report:

```bash
python3 -m experiments.generate_plots
python3 -m experiments.generate_report_tables
```

## Metrics Collected

The project currently records:

- Execution time in seconds.
- Peak Python memory usage in MB using `tracemalloc`.
- Number of repeated runs used for averaging.
- Number of transactions used.
- Total candidates generated.
- Total frequent itemsets found.
- Candidate counts grouped by itemset level.
- Frequent itemset counts grouped by itemset level.

## Current Status

- Baseline Apriori algorithm implemented from scratch.
- LinearTable-style bitmask algorithm implemented from scratch.
- Vertical TID Bitset Apriori optimization implemented from scratch.
- Transaction Reduction Apriori optimization implemented from scratch.
- Early-Stopping Apriori optimization implemented from scratch.
- Single-run CLI implemented.
- Multi-run experiment framework implemented.
- Additional optimized Apriori versions may be added later.

## Dependencies

Core mining algorithms use only Python standard libraries. Plot generation uses
`matplotlib`.
