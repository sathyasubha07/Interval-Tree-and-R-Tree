from r_tree import RTree

tree = RTree(max_entries=4)

# insert
rectangles = [(1, 1, 4, 4), (3, 3, 6, 6), (7, 1, 9, 3),
              (5, 5, 8, 8), (2, 6, 5, 9), (10, 10, 12, 12)]
for r in rectangles:
    tree.insert(*r)

print("Size:", tree.size())
print("Height:", tree.height())

# search
print("\nRectangles overlapping (2, 2, 5, 5):", tree.search(2, 2, 5, 5))
print("Rectangles overlapping (20, 20, 30, 30):", tree.search(20, 20, 30, 30))

# nearest neighbor
print("\nNearest to (8, 2):", tree.nearest_neighbor(8, 2))
print("Nearest to (0, 0):", tree.nearest_neighbor(0, 0))

# delete
tree.delete(3, 3, 6, 6)
print("\nAfter deleting (3, 3, 6, 6), size:", tree.size())
print("Search (2, 2, 5, 5) now:", tree.search(2, 2, 5, 5))

# many inserts so that nodes split
big = RTree(max_entries=4)
for i in range(20):
    big.insert(i * 10, i * 10, i * 10 + 5, i * 10 + 5)
print("\n20 rectangles inserted, size:", big.size(), "height:", big.height())

# empty tree
empty = RTree()
print("\nEmpty tree search:", empty.search(0, 0, 10, 10))
print("Empty tree nearest:", empty.nearest_neighbor(5, 5))
