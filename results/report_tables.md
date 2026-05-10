# Report Tables


## Dataset Statistics

| dataset | transactions | unique_items | avg_transaction_length |
| --- | --- | --- | --- |
| accidents_500 | 500 | 223 | 34.29 |
| accidents_1000 | 1000 | 247 | 34.29 |
| chess_500 | 500 | 62 | 37.00 |
| chess_1000 | 1000 | 69 | 37.00 |
| connect_50 | 50 | 65 | 43.00 |
| connect_100 | 100 | 69 | 43.00 |
| connect_200 | 200 | 78 | 43.00 |


## Main Runtime Comparison

| dataset | min_sup | Apriori time | LinearTable time | VerticalApriori time | ReducedApriori time | EarlyStopApriori time |
| --- | --- | --- | --- | --- | --- | --- |
| accidents_1000 | 0.8 | 0.149557 | 0.298271 | 0.020114 | 0.170563 | 0.571225 |
| accidents_1000 | 0.9 | 0.084006 | 0.102688 | 0.014901 | 0.092570 | 0.148661 |
| accidents_1000 | 0.95 | 0.077170 | 0.082185 | 0.014801 | 0.082528 | 0.092722 |
| accidents_500 | 0.8 | 0.068806 | 0.123632 | 0.012841 | 0.074166 | 0.237219 |
| accidents_500 | 0.9 | 0.035127 | 0.051581 | 0.007814 | 0.042054 | 0.058165 |
| accidents_500 | 0.95 | 0.038701 | 0.035943 | 0.007712 | 0.033986 | 0.046685 |
| chess_1000 | 0.995 | 0.123307 | 0.207460 | 0.017500 | 0.143421 | 0.320647 |
| chess_1000 | 0.998 | 0.099971 | 0.152153 | 0.015947 | 0.108951 | 0.196669 |
| chess_1000 | 1.0 | 0.100828 | 0.131885 | 0.025084 | 0.119790 | 0.194712 |
| chess_500 | 0.998 | 1.754679 | NA | 0.237719 | 1.812723 | NA |
| chess_500 | 1.0 | 1.808148 | NA | 0.252400 | 1.878623 | NA |


## Speedup vs Apriori

| dataset | min_sup | LinearTable | VerticalApriori | ReducedApriori | EarlyStopApriori |
| --- | --- | --- | --- | --- | --- |
| accidents_1000 | 0.8 | 0.501 | 7.435 | 0.877 | 0.262 |
| accidents_1000 | 0.9 | 0.818 | 5.638 | 0.907 | 0.565 |
| accidents_1000 | 0.95 | 0.939 | 5.214 | 0.935 | 0.832 |
| accidents_500 | 0.8 | 0.557 | 5.358 | 0.928 | 0.290 |
| accidents_500 | 0.9 | 0.681 | 4.495 | 0.835 | 0.604 |
| accidents_500 | 0.95 | 1.077 | 5.018 | 1.139 | 0.829 |
| chess_1000 | 0.995 | 0.594 | 7.046 | 0.860 | 0.385 |
| chess_1000 | 0.998 | 0.657 | 6.269 | 0.918 | 0.508 |
| chess_1000 | 1.0 | 0.765 | 4.020 | 0.842 | 0.518 |
| chess_500 | 0.998 | NA | 7.381 | 0.968 | NA |
| chess_500 | 1.0 | NA | 7.164 | 0.962 | NA |


## Memory Comparison

| dataset | min_sup | Apriori memory | LinearTable memory | VerticalApriori memory | ReducedApriori memory | EarlyStopApriori memory |
| --- | --- | --- | --- | --- | --- | --- |
| accidents_1000 | 0.8 | 0.186521 | 0.251255 | 0.239288 | 1.507961 | 0.181562 |
| accidents_1000 | 0.9 | 0.062050 | 0.132122 | 0.061737 | 1.384563 | 0.062050 |
| accidents_1000 | 0.95 | 0.061813 | 0.131939 | 0.058243 | 0.432106 | 0.061813 |
| accidents_500 | 0.8 | 0.178490 | 0.221945 | 0.212349 | 0.800711 | 0.178886 |
| accidents_500 | 0.9 | 0.056679 | 0.100178 | 0.046368 | 0.699604 | 0.056679 |
| accidents_500 | 0.95 | 0.056442 | 0.100178 | 0.041824 | 0.218086 | 0.056442 |
| chess_1000 | 0.995 | 0.064603 | 0.111496 | 0.076851 | 1.462158 | 0.065308 |
| chess_1000 | 0.998 | 0.028831 | 0.075752 | 0.041679 | 1.431461 | 0.029289 |
| chess_1000 | 1.0 | 0.028831 | 0.075752 | 0.041679 | 1.431461 | 0.029289 |
| chess_500 | 0.998 | 6.615865 | NA | 6.332569 | 6.638100 | NA |
| chess_500 | 1.0 | 6.356216 | NA | 6.578551 | 6.638100 | NA |


## Timeout Cases

| dataset | min_sup | algorithm |
| --- | --- | --- |
| chess_500 | 0.998 | LinearTable |
| chess_500 | 0.998 | EarlyStopApriori |
| chess_500 | 1.0 | LinearTable |
| chess_500 | 1.0 | EarlyStopApriori |
| connect_500 | 0.995 | Apriori |
| connect_500 | 0.995 | LinearTable |
| connect_500 | 0.995 | VerticalApriori |
| connect_500 | 0.995 | ReducedApriori |
| connect_500 | 0.995 | EarlyStopApriori |
| connect_500 | 0.998 | Apriori |
| connect_500 | 0.998 | LinearTable |
| connect_500 | 0.998 | VerticalApriori |
| connect_500 | 0.998 | ReducedApriori |
| connect_500 | 0.998 | EarlyStopApriori |
| connect_500 | 1.0 | Apriori |
| connect_500 | 1.0 | LinearTable |
| connect_500 | 1.0 | VerticalApriori |
| connect_500 | 1.0 | ReducedApriori |
| connect_500 | 1.0 | EarlyStopApriori |
| connect_100 | 0.995 | Apriori |
| connect_100 | 0.995 | LinearTable |
| connect_100 | 0.995 | VerticalApriori |
| connect_100 | 0.995 | ReducedApriori |
| connect_100 | 0.995 | EarlyStopApriori |
| connect_100 | 0.998 | Apriori |
| connect_100 | 0.998 | LinearTable |
| connect_100 | 0.998 | VerticalApriori |
| connect_100 | 0.998 | ReducedApriori |
| connect_100 | 0.998 | EarlyStopApriori |
| connect_100 | 1.0 | Apriori |
| connect_100 | 1.0 | LinearTable |
| connect_100 | 1.0 | VerticalApriori |
| connect_100 | 1.0 | ReducedApriori |
| connect_100 | 1.0 | EarlyStopApriori |
| connect_200 | 0.995 | Apriori |
| connect_200 | 0.995 | LinearTable |
| connect_200 | 0.995 | VerticalApriori |
| connect_200 | 0.995 | ReducedApriori |
| connect_200 | 0.995 | EarlyStopApriori |
| connect_200 | 0.998 | Apriori |
| connect_200 | 0.998 | LinearTable |
| connect_200 | 0.998 | VerticalApriori |
| connect_200 | 0.998 | ReducedApriori |
| connect_200 | 0.998 | EarlyStopApriori |
| connect_200 | 1.0 | Apriori |
| connect_200 | 1.0 | LinearTable |
| connect_200 | 1.0 | VerticalApriori |
| connect_200 | 1.0 | ReducedApriori |
| connect_200 | 1.0 | EarlyStopApriori |
| connect_50 | 0.995 | Apriori |
| connect_50 | 0.995 | LinearTable |
| connect_50 | 0.995 | VerticalApriori |
| connect_50 | 0.995 | ReducedApriori |
| connect_50 | 0.995 | EarlyStopApriori |
| connect_50 | 0.998 | Apriori |
| connect_50 | 0.998 | LinearTable |
| connect_50 | 0.998 | VerticalApriori |
| connect_50 | 0.998 | ReducedApriori |
| connect_50 | 0.998 | EarlyStopApriori |
| connect_50 | 1.0 | Apriori |
| connect_50 | 1.0 | LinearTable |
| connect_50 | 1.0 | VerticalApriori |
| connect_50 | 1.0 | ReducedApriori |
| connect_50 | 1.0 | EarlyStopApriori |


## Key Findings

- Best average speedup: VerticalApriori with 5.913x versus Apriori.

- VerticalApriori performed best on accidents_1000 at min_sup=0.8 with 7.435x speedup.

- Correct but slower on average: EarlyStopApriori, LinearTable, ReducedApriori. Their Python-level overhead was higher than their pruning benefit.

- Connect caused timeout cases because dense transactions can generate a very large candidate search space even at high min_sup.
