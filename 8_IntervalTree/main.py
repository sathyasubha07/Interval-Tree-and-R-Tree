from interval_tree import IntervalTree

tree = IntervalTree()

# insert
for low, high in [(15, 20), (10, 30), (17, 19), (5, 20), (12, 15), (30, 40)]:
    tree.insert(low, high)

print("Intervals in sorted order:", tree.inorder())
print("Size:", tree.size())
print("Height:", tree.height())

# point query
print("\nIntervals containing 18:", tree.point_query(18))
print("Intervals containing 50:", tree.point_query(50))

# overlap query
print("\nIntervals overlapping [14, 16]:", tree.overlap_query(14, 16))
print("Intervals overlapping [41, 50]:", tree.overlap_query(41, 50))

# delete
tree.delete(10, 30)
print("\nAfter deleting (10, 30):", tree.inorder())
print("Size:", tree.size())

# empty tree
empty = IntervalTree()
print("\nIs empty tree empty?", empty.is_empty())
print("Query on empty tree:", empty.point_query(5))
