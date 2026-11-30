class Node:
    def __init__(self, low, high):
        self.low = low
        self.high = high
        self.max = high      # biggest high value in this subtree
        self.left = None
        self.right = None


class IntervalTree:
    def __init__(self):
        self.root = None

    def update_max(self, node):
        node.max = node.high
        if node.left:
            node.max = max(node.max, node.left.max)
        if node.right:
            node.max = max(node.max, node.right.max)

    # insert
    def insert(self, low, high):
        if low > high:
            raise ValueError("low must be <= high")
        self.root = self._insert(self.root, low, high)

    def _insert(self, node, low, high):
        if node is None:
            return Node(low, high)
        if low < node.low:
            node.left = self._insert(node.left, low, high)
        else:
            node.right = self._insert(node.right, low, high)
        self.update_max(node)
        return node

    # delete
    def delete(self, low, high):
        self.root = self._delete(self.root, low, high)

    def _delete(self, node, low, high):
        if node is None:
            return None
        if low < node.low:
            node.left = self._delete(node.left, low, high)
        elif low > node.low or high != node.high:
            node.right = self._delete(node.right, low, high)
        else:
            # this is the node to delete
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            # two children: copy the smallest node of the right side here
            smallest = node.right
            while smallest.left:
                smallest = smallest.left
            node.low = smallest.low
            node.high = smallest.high
            node.right = self._delete(node.right, smallest.low, smallest.high)
        self.update_max(node)
        return node

    # find all intervals overlapping [low, high]
    def overlap_query(self, low, high):
        result = []
        self._overlap(self.root, low, high, result)
        return result

    def _overlap(self, node, low, high, result):
        if node is None or node.max < low:
            return
        self._overlap(node.left, low, high, result)
        if node.low <= high and node.high >= low:
            result.append((node.low, node.high))
        if node.low <= high:
            self._overlap(node.right, low, high, result)

    # find all intervals that contain the point
    def point_query(self, point):
        return self.overlap_query(point, point)

    # all intervals sorted by low
    def inorder(self):
        result = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node, result):
        if node is None:
            return
        self._inorder(node.left, result)
        result.append((node.low, node.high))
        self._inorder(node.right, result)

    def size(self):
        return len(self.inorder())

    def height(self):
        return self._height(self.root)

    def _height(self, node):
        if node is None:
            return 0
        return 1 + max(self._height(node.left), self._height(node.right))

    def is_empty(self):
        return self.root is None
