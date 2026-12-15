# CPU and GPU query comparison

## Query latency ranking

| Query | CPU (ms) | GPU (ms) | GPU − CPU (ms) |
| --- | ---: | ---: | ---: |
| Q1 | 863.44 | 3203.34 | +2339.90 |
| Q3 | 360.35 | 1490.04 | +1129.68 |
| Q4 | 443.11 | 1330.07 | +886.96 |
| Q5 | 304.23 | 1167.25 | +863.01 |
| Q8 | 304.83 | 1057.47 | +752.65 |
| Q12 | 112.92 | 809.21 | +696.29 |
| Q7 | 136.38 | 631.73 | +495.34 |
| Q21 | 221.87 | 716.00 | +494.12 |
| Q10 | 259.98 | 735.62 | +475.64 |
| Q9 | 346.43 | 735.87 | +389.43 |
| Q20 | 136.24 | 514.36 | +378.12 |
| Q13 | 592.22 | 953.92 | +361.70 |
| Q17 | 115.68 | 471.49 | +355.81 |
| Q19 | 70.19 | 411.70 | +341.50 |
| Q11 | 38.93 | 347.49 | +308.56 |
| Q2 | 149.17 | 452.90 | +303.73 |
| Q18 | 311.70 | 601.58 | +289.88 |
| Q15 | 54.39 | 299.66 | +245.27 |
| Q14 | 94.60 | 332.96 | +238.36 |
| Q6 | 33.34 | 215.85 | +182.51 |
| Q16 | 143.81 | 214.34 | +70.54 |
| Q22 | 75.12 | 129.94 | +54.81 |

## Operator family summaries

Shares use recorded operator time for one query execution. The CPU denominator sums worker durations. The GPU denominator sums task Computing durations. Both include Unclassified.

Average percentages across fully timed streams within each run, then across run means. Families absent from a fully timed execution contribute zero. A dash marks unavailable data.

### Q1

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 84.30 | 88.36 |
| Aggregation | `PERFECT_HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 10.93 | 9.51 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.00 | 0.22 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 4.77 | 1.83 |
| Partitioning and batch combining | — | `PARTITION` | 0.00 | 0.01 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.07 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q3

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 71.16 | 98.95 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 26.42 | 0.22 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 2.14 | 0.32 |
| Sorting and top-N | `TOP_N` | `MERGE_TOP_N`, `TOP_N` | 0.09 | 0.09 |
| Filtering | `FILTER` | `DYNAMIC_FILTER`, `FILTER` | 0.08 | 0.32 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 0.12 | 0.02 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.07 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.02 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q4

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 87.65 | 96.81 |
| Joins | `HASH_JOIN` | `HASH_JOIN`, `LEFT_DELIM_JOIN` | 8.10 | 0.77 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 0.38 | 1.34 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.02 | 0.41 |
| Filtering | `FILTER` | `DYNAMIC_FILTER`, `FILTER` | 2.61 | 0.43 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 1.24 | 0.01 |
| Intermediate results | — | `COLUMN_DATA_SCAN` | 0.00 | 0.00 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.18 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.04 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q5

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 65.91 | 97.60 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 32.82 | 0.70 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 1.04 | 0.14 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.01 | 0.48 |
| Filtering | — | `DYNAMIC_FILTER` | 0.00 | 0.71 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 0.21 | 0.03 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.22 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.11 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q8

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 78.29 | 97.13 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 21.66 | 0.74 |
| Aggregation | `PERFECT_HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 0.01 | 0.12 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.01 | 0.03 |
| Filtering | — | `DYNAMIC_FILTER` | 0.00 | 1.33 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 0.03 | 0.23 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.34 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.08 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q12

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 62.62 | 95.95 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 8.13 | 0.69 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 2.26 | 0.19 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.01 | 0.22 |
| Filtering | `FILTER` | `DYNAMIC_FILTER`, `FILTER` | 25.29 | 2.36 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 1.68 | 0.15 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.24 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.21 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q7

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 50.07 | 95.80 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 45.60 | 1.15 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 1.26 | 0.32 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.02 | 0.20 |
| Filtering | `FILTER` | `DYNAMIC_FILTER`, `FILTER` | 0.00 | 1.66 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 3.05 | 0.43 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.36 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.07 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q21

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 41.07 | 94.61 |
| Joins | `HASH_JOIN` | `HASH_JOIN`, `LEFT_DELIM_JOIN` | 50.54 | 1.96 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 2.01 | 0.37 |
| Sorting and top-N | `TOP_N` | `MERGE_TOP_N`, `TOP_N` | 0.04 | 0.53 |
| Filtering | `FILTER` | `DYNAMIC_FILTER`, `FILTER` | 5.84 | 2.01 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 0.50 | 0.02 |
| Intermediate results | — | `COLUMN_DATA_SCAN` | 0.00 | 0.01 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.46 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.04 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q10

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 63.47 | 95.27 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 20.49 | 1.05 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 13.80 | 1.64 |
| Sorting and top-N | `TOP_N` | `MERGE_TOP_N`, `TOP_N` | 0.18 | 0.81 |
| Filtering | — | `DYNAMIC_FILTER` | 0.00 | 0.87 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 2.06 | 0.04 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.25 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.06 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q9

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 24.03 | 92.27 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 65.34 | 1.81 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 2.77 | 0.48 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.03 | 0.14 |
| Filtering | — | `DYNAMIC_FILTER` | 0.00 | 4.56 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 7.83 | 0.21 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.48 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.04 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q20

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 62.85 | 95.76 |
| Joins | `HASH_JOIN` | `HASH_JOIN`, `LEFT_DELIM_JOIN` | 29.45 | 1.33 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 4.50 | 0.36 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.03 | 0.54 |
| Filtering | `FILTER` | `BUILD_FILTER`, `DYNAMIC_FILTER`, `FILTER` | 1.62 | 1.36 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 0.23 | 0.13 |
| Intermediate results | `CTE`, `CTE_SCAN` | `COLUMN_DATA_SCAN` | 1.32 | 0.00 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.39 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.01 | 0.11 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q13

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 56.26 | 99.15 |
| Joins | `HASH_JOIN` | `DENSE_COUNT_JOIN` | 4.37 | 0.35 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 38.90 | 0.14 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.02 | 0.32 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 0.44 | 0.00 |
| Partitioning and batch combining | — | `PARTITION` | 0.00 | 0.01 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.02 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q17

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 74.04 | 96.69 |
| Joins | `HASH_JOIN` | `HASH_JOIN`, `RIGHT_DELIM_JOIN` | 19.83 | 0.54 |
| Aggregation | `HASH_GROUP_BY`, `UNGROUPED_AGGREGATE` | `HASH_GROUP_BY`, `MERGE_AGGREGATE`, `MERGE_GROUP_BY`, `UNGROUPED_AGGREGATE` | 4.22 | 0.56 |
| Filtering | — | `DYNAMIC_FILTER`, `FILTER` | 0.00 | 1.56 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 0.07 | 0.08 |
| Intermediate results | `CTE`, `CTE_SCAN` | — | 1.83 | 0.00 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.54 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.03 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q19

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 89.76 | 96.07 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 1.26 | 0.21 |
| Aggregation | `UNGROUPED_AGGREGATE` | `MERGE_AGGREGATE`, `UNGROUPED_AGGREGATE` | 0.01 | 0.19 |
| Filtering | `FILTER` | `DYNAMIC_FILTER`, `FILTER` | 8.93 | 3.31 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 0.04 | 0.03 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.15 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.03 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q11

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 50.72 | 89.80 |
| Joins | `HASH_JOIN`, `NESTED_LOOP_JOIN` | `HASH_JOIN`, `NESTED_LOOP_JOIN` | 4.31 | 3.56 |
| Aggregation | `HASH_GROUP_BY`, `UNGROUPED_AGGREGATE` | `HASH_GROUP_BY`, `MERGE_AGGREGATE`, `MERGE_GROUP_BY`, `UNGROUPED_AGGREGATE` | 16.15 | 2.82 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.00 | 0.15 |
| Filtering | — | `DYNAMIC_FILTER` | 0.00 | 1.30 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 6.45 | 1.69 |
| Intermediate results | `CTE`, `CTE_SCAN` | `CTE` | 22.37 | 0.04 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.59 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.05 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q2

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 67.37 | 87.01 |
| Joins | `HASH_JOIN` | `HASH_JOIN`, `LEFT_DELIM_JOIN` | 12.81 | 5.08 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 8.59 | 3.10 |
| Sorting and top-N | `TOP_N` | `MERGE_TOP_N`, `TOP_N` | 0.56 | 1.78 |
| Filtering | — | `DYNAMIC_FILTER`, `FILTER` | 0.00 | 2.30 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 0.06 | 0.11 |
| Intermediate results | `CTE`, `CTE_SCAN` | `COLUMN_DATA_SCAN`, `CTE` | 10.60 | 0.02 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.37 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.01 | 0.23 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q18

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 16.27 | 86.05 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 5.43 | 0.81 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 72.58 | 9.99 |
| Sorting and top-N | `TOP_N` | `MERGE_TOP_N`, `TOP_N` | 0.01 | 0.34 |
| Filtering | `FILTER` | `DYNAMIC_FILTER`, `FILTER` | 4.52 | 2.26 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 1.18 | 0.02 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.46 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.07 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q15

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 58.71 | 96.31 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 0.20 | 0.62 |
| Aggregation | `HASH_GROUP_BY`, `UNGROUPED_AGGREGATE` | `HASH_GROUP_BY`, `MERGE_AGGREGATE`, `MERGE_GROUP_BY`, `UNGROUPED_AGGREGATE` | 32.79 | 2.31 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.01 | 0.25 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 8.08 | 0.28 |
| Intermediate results | `CTE`, `CTE_SCAN` | `CTE` | 0.20 | 0.01 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.09 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.13 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q14

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 45.47 | 98.09 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 51.45 | 0.96 |
| Aggregation | `UNGROUPED_AGGREGATE` | `MERGE_AGGREGATE`, `UNGROUPED_AGGREGATE` | 0.19 | 0.36 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 2.89 | 0.30 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.21 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.08 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q6

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 94.05 | 96.23 |
| Aggregation | `UNGROUPED_AGGREGATE` | `MERGE_AGGREGATE`, `UNGROUPED_AGGREGATE` | 1.50 | 3.33 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 4.45 | 0.39 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.05 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q16

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 13.42 | 37.84 |
| Joins | `HASH_JOIN` | `HASH_JOIN` | 16.64 | 3.28 |
| Aggregation | `HASH_GROUP_BY` | `HASH_GROUP_BY`, `MERGE_GROUP_BY` | 62.52 | 31.62 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 1.25 | 6.24 |
| Filtering | `FILTER` | `DYNAMIC_FILTER`, `FILTER` | 1.47 | 15.53 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 4.59 | 0.06 |
| Intermediate results | `COLUMN_DATA_SCAN` | — | 0.00 | 0.00 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.84 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.10 | 4.59 |
| Unclassified | — | — | 0.00 | 0.00 |

### Q22

| Family | CPU operators | GPU operators | CPU share (%) | GPU share (%) |
| --- | --- | --- | ---: | ---: |
| Base-table scans | `TABLE_SCAN` | `GPU_SCAN` | 31.08 | 84.83 |
| Joins | `HASH_JOIN`, `NESTED_LOOP_JOIN` | `HASH_JOIN`, `LEFT_DELIM_JOIN`, `NESTED_LOOP_JOIN` | 58.70 | 3.69 |
| Aggregation | `HASH_GROUP_BY`, `UNGROUPED_AGGREGATE` | `HASH_GROUP_BY`, `MERGE_AGGREGATE`, `MERGE_GROUP_BY`, `UNGROUPED_AGGREGATE` | 4.75 | 2.36 |
| Sorting and top-N | `ORDER_BY` | `MERGE_SORT`, `ORDER_BY`, `SORT_PARTITION`, `SORT_SAMPLE` | 0.10 | 0.50 |
| Filtering | `FILTER` | `DYNAMIC_FILTER`, `FILTER` | 1.76 | 6.96 |
| Projection and expressions | `PROJECTION` | `PROJECTION` | 0.55 | 0.79 |
| Intermediate results | `COLUMN_DATA_SCAN`, `CTE`, `CTE_SCAN` | `COLUMN_DATA_SCAN` | 3.05 | 0.03 |
| Partitioning and batch combining | — | `CONCAT`, `PARTITION` | 0.00 | 0.51 |
| Result collection | `RESULT_COLLECTOR` | `RESULT_COLLECTOR` | 0.00 | 0.32 |
| Unclassified | — | — | 0.00 | 0.00 |

## Scenario and latency method

TPC-H · seed ASC · N=4 · 0 warmup streams

For each query, average latency across streams within a run and then across runs. Gaps are GPU mean minus CPU mean.

## Manual review shortlist

Use CPU HTML and Quent to match tables, predicates, join keys, and input sizes where available. Follow pipeline dependencies and overlap before attributing a delay. Record findings in a separate review file.

### Q1 (+2339.90 ms gap)

- CPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.json>)
  - Stream 0 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-0/q01.html>)
  - Stream 1 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-1/q01.html>)
  - Stream 2 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-2/q01.html>)
  - Stream 3 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-3/q01.html>)
- CPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.json>)
  - Stream 0 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-0/q01.html>)
  - Stream 1 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-1/q01.html>)
  - Stream 2 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-2/q01.html>)
  - Stream 3 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-3/q01.html>)
- CPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.json>)
  - Stream 0 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-0/q01.html>)
  - Stream 1 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-1/q01.html>)
  - Stream 2 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-2/q01.html>)
  - Stream 3 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-3/q01.html>)
- GPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-01/on/n4.json>) · [Quent trace](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/quent>)
  - Stream 0 · label `n4_stream0_q1`
  - Stream 1 · label `n4_stream1_q1`
  - Stream 2 · label `n4_stream2_q1`
  - Stream 3 · label `n4_stream3_q1`
- GPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-02/on/n4.json>) · [Quent trace](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/quent>)
  - Stream 0 · label `n4_stream0_q1`
  - Stream 1 · label `n4_stream1_q1`
  - Stream 2 · label `n4_stream2_q1`
  - Stream 3 · label `n4_stream3_q1`
- GPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-03/on/n4.json>) · [Quent trace](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/quent>)
  - Stream 0 · label `n4_stream0_q1`
  - Stream 1 · label `n4_stream1_q1`
  - Stream 2 · label `n4_stream2_q1`
  - Stream 3 · label `n4_stream3_q1`

### Q3 (+1129.68 ms gap)

- CPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.json>)
  - Stream 0 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-0/q03.html>)
  - Stream 1 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-1/q03.html>)
  - Stream 2 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-2/q03.html>)
  - Stream 3 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-3/q03.html>)
- CPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.json>)
  - Stream 0 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-0/q03.html>)
  - Stream 1 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-1/q03.html>)
  - Stream 2 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-2/q03.html>)
  - Stream 3 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-3/q03.html>)
- CPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.json>)
  - Stream 0 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-0/q03.html>)
  - Stream 1 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-1/q03.html>)
  - Stream 2 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-2/q03.html>)
  - Stream 3 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-3/q03.html>)
- GPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-01/on/n4.json>) · [Quent trace](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/quent>)
  - Stream 0 · label `n4_stream0_q3`
  - Stream 1 · label `n4_stream1_q3`
  - Stream 2 · label `n4_stream2_q3`
  - Stream 3 · label `n4_stream3_q3`
- GPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-02/on/n4.json>) · [Quent trace](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/quent>)
  - Stream 0 · label `n4_stream0_q3`
  - Stream 1 · label `n4_stream1_q3`
  - Stream 2 · label `n4_stream2_q3`
  - Stream 3 · label `n4_stream3_q3`
- GPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-03/on/n4.json>) · [Quent trace](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/quent>)
  - Stream 0 · label `n4_stream0_q3`
  - Stream 1 · label `n4_stream1_q3`
  - Stream 2 · label `n4_stream2_q3`
  - Stream 3 · label `n4_stream3_q3`

### Q4 (+886.96 ms gap)

- CPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.json>)
  - Stream 0 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-0/q04.html>)
  - Stream 1 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-1/q04.html>)
  - Stream 2 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-2/q04.html>)
  - Stream 3 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/n4/stream-3/q04.html>)
- CPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.json>)
  - Stream 0 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-0/q04.html>)
  - Stream 1 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-1/q04.html>)
  - Stream 2 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-2/q04.html>)
  - Stream 3 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/n4/stream-3/q04.html>)
- CPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.json>)
  - Stream 0 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-0/q04.html>)
  - Stream 1 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-1/q04.html>)
  - Stream 2 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-2/q04.html>)
  - Stream 3 · [CPU HTML](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/n4/stream-3/q04.html>)
- GPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-01/on/n4.json>) · [Quent trace](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-01/on/n4.profiles/quent>)
  - Stream 0 · label `n4_stream0_q4`
  - Stream 1 · label `n4_stream1_q4`
  - Stream 2 · label `n4_stream2_q4`
  - Stream 3 · label `n4_stream3_q4`
- GPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-02/on/n4.json>) · [Quent trace](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-02/on/n4.profiles/quent>)
  - Stream 0 · label `n4_stream0_q4`
  - Stream 1 · label `n4_stream1_q4`
  - Stream 2 · label `n4_stream2_q4`
  - Stream 3 · label `n4_stream3_q4`
- GPU · [profiled result](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-03/on/n4.json>) · [Quent trace](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-03/on/n4.profiles/quent>)
  - Stream 0 · label `n4_stream0_q4`
  - Stream 1 · label `n4_stream1_q4`
  - Stream 2 · label `n4_stream2_q4`
  - Stream 3 · label `n4_stream3_q4`

## Sources

- [Results manifest](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/pairs.json>) at `/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/pairs.json`
- Database `/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/data/sf10.duckdb`
- DuckDB v2.0.0 · AMD EPYC 7313 16-Core Processor · NVIDIA GeForce RTX 3090 · GPU I/O `kvikio`
- CPU (3 ordinary results)
  - [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/off/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/off/n4.json>)
  - [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/off/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/off/n4.json>)
  - [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/off/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/off/n4.json>)
- GPU (3 ordinary results)
  - [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-01/off/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-01/off/n4.json>)
  - [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-02/off/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-02/off/n4.json>)
  - [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-03/off/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-03/off/n4.json>)

Operator data comes from these separate profiled results.

- CPU · [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-01/on/n4.json>)
- CPU · [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-02/on/n4.json>)
- CPU · [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/cpu/warmup-0/seed-ASC/sample-03/on/n4.json>)
- GPU · [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-01/on/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-01/on/n4.json>)
- GPU · [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-02/on/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-02/on/n4.json>)
- GPU · [/home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-03/on/n4.json](</home/ahurjui/projects/ETH_HS2026_SemesterProject/benchmark/results/profiling-overhead-20261206-195412-782050/gpu/warmup-0/seed-ASC/sample-03/on/n4.json>)
