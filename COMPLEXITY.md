# Algorithm Complexity Analysis

| Function | Time Complexity | Space Complexity | Reason |
| --- | --- | --- | --- |
| `binary_search` | O(log n) | O(1) | Halves the search interval each iteration using only index pointers. |
| `merge_sort` | O(n log n) | O(n) | Splits the list into log n levels and allocates temporary merged lists at each level. |
| `find_duplicates` | O(n + d log d) | O(n) | Single pass with two sets takes O(n), followed by sorting the d unique duplicates. |
| `top_k_heaviest` | O(n log n) | O(n) | Sorts all n parcel tuples by weight and ID before slicing the top k IDs. |
| `shortest_route` | O((V + E) log V) | O(V) | Dijkstra's algorithm visits vertices and relaxes edges using a min-heap of size O(V). |

## Lookup Benchmark (`bench.py`)

Actual output for 500 random lookups per `n`:

```text
         n |    list (ms) | binary_search (ms) |     set (ms)
------------------------------------------------------------
     1,000 |        4.083 |              0.754 |        0.029
    10,000 |       34.867 |              0.906 |        0.052
   100,000 |      359.945 |              1.125 |        0.061
 1,000,000 |     3768.016 |              1.564 |        0.070
```

### Timing Pattern Notes
- `x in list` grows linearly (`O(n)`): each 10x increase in `n` increases runtime by ~10x (from ~4.1 ms to ~3,768 ms).
- `binary_search` grows logarithmically (`O(log n)`): even as `n` grows 1,000x (from 1,000 to 1,000,000), runtime only roughly doubles (from ~0.75 ms to ~1.56 ms).
- `x in set` stays nearly constant (`O(1)` average): hash table lookups remain under 0.08 ms across all tested sizes.
