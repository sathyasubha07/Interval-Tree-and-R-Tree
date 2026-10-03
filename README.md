# Interval Tree and R-Tree

Two data structures implemented from scratch as Python libraries, each with a
notebook that tests it and measures its running time.

## Folder Structure

```
Interval-Tree-and-R-Tree/
|
|-- Interval_Tree/
|     interval_tree.py            library
|     test_interval_tree.ipynb    test cases, runtime table and graph
|     generate_interval_inputs.py creates the input files
|     interval_input_files/       10 input files (1000 to 100000 intervals)
|     interval_tree_runtime.png   runtime graph
|
|-- R_Tree/
|     r_tree.py                   library
|     test_r_tree.ipynb           test cases, runtime table and graph
|     generate_r_inputs.py        creates the input files
|     r_input_files/              10 input files (1000 to 100000 rectangles)
|     r_tree_runtime.png          runtime graph
|
|-- README.md
|-- LICENSE
```

## 1. Interval Tree

An Interval Tree is a binary search tree that stores intervals `[low, high]`.
The tree is ordered by `low`. Each node also stores `max`, the largest `high`
value in its subtree. When searching, `max` lets us skip subtrees that cannot
contain a match.

**Methods in `IntervalTree`**

| Method | Purpose |
|---|---|
| `insert(low, high)` | add an interval |
| `delete(low, high)` | remove an interval |
| `point_query(point)` | all intervals that contain the point |
| `overlap_query(low, high)` | all intervals that overlap the given interval |
| `inorder()` | all intervals sorted by low |
| `size()`, `height()`, `is_empty()` | information about the tree |

**Time complexity**
- insert, delete: O(log n) on average, O(n) in the worst case (the tree is not self-balancing)
- point_query, overlap_query: O(log n + k) on average, where k is the number of results

## 2. R-Tree

An R-Tree stores 2D rectangles. Nearby rectangles are grouped under a Minimum
Bounding Rectangle (MBR). Each node holds at most M entries (default 4). When
a node holds more than M entries it is split into two using the linear split method.

**Methods in `RTree`**

| Method | Purpose |
|---|---|
| `insert(x1, y1, x2, y2)` | add a rectangle |
| `search(x1, y1, x2, y2)` | all rectangles that overlap the query rectangle |
| `nearest_neighbor(x, y)` | the rectangle closest to the point |
| `size()`, `height()`, `is_empty()` | information about the tree |

The `Rectangle` class is a helper used by the tree (area, overlap check,
merge, distance to a point).

## Input Files

Each input file has one item per line.

- Interval Tree: `low,high`  (example: `9043,9091`)
- R-Tree: `x1,y1,x2,y2`  (example: `6266,223,6720,548`)

Sizes used: 1000, 5000, 10000, 25000, 40000, 50000, 60000, 75000, 90000, 100000.

To create the files again, run the generator inside each folder:

```
python generate_interval_inputs.py
python generate_r_inputs.py
```

## How to Run

Requirements: Python 3, Jupyter Notebook and matplotlib.

Open the notebook inside the folder and run all cells:

- `Interval_Tree/test_interval_tree.ipynb`
- `R_Tree/test_r_tree.ipynb`

Each notebook has three parts:
1. small test cases, where the answers can be checked by hand
2. edge cases (empty tree, single item, boundary values, and so on)
3. runtime measurement, which uses 10 runs per input size and averages them, then plots a graph

## Example

```python
from interval_tree import IntervalTree

tree = IntervalTree()
tree.insert(15, 20)
tree.insert(10, 30)
print(tree.overlap_query(14, 16))
```

```python
from r_tree import RTree

rt = RTree(max_entries=4)
rt.insert(1, 1, 4, 4)
rt.insert(3, 3, 6, 6)
print(rt.search(2, 2, 5, 5))
print(rt.nearest_neighbor(8, 2))
```
