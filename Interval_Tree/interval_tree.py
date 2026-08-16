# ============================================================
# interval_tree.py
# Complete Interval Tree Implementation - Python Library
# DSA2 Project - Review 1
# ============================================================
# 
# WHAT IS AN INTERVAL TREE?
# An Interval Tree is an augmented Binary Search Tree (BST)
# where each node stores an interval [low, high].
#
# BST property  : ordered by 'low' value
# Augmentation  : each node also stores 'max' = maximum 'high'
#                 value in its entire subtree
#
# This augmentation allows efficient overlap and point queries.
# ============================================================


# ============================================================
# Node Class
# ============================================================

class IntervalNode:
    """
    Represents a single node in the Interval Tree.

    Attributes:
        low  (int) : Start of the interval
        high (int) : End of the interval
        max  (int) : Maximum 'high' value in this node's subtree
        left       : Left child node
        right      : Right child node
    """
    def __init__(self, low, high):
        self.low   = low
        self.high  = high
        self.max   = high   # Initially max = own high
        self.left  = None
        self.right = None

    def __repr__(self):
        return f"[{self.low}, {self.high}] (max={self.max})"


# ============================================================
# Interval Tree Class
# ============================================================

class IntervalTree:
    """
    Interval Tree — Augmented BST for storing and querying intervals.

    Operations:
        insert(low, high)          → O(log n)
        delete(low, high)          → O(log n)
        point_query(point)         → O(log n + k)
        overlap_query(low, high)   → O(log n + k)
        inorder()                  → O(n)
        is_empty()                 → O(1)
        size()                     → O(n)

    where k = number of results returned
    """

    def __init__(self):
        self.root = None

    # ----------------------------------------------------------
    # Helper: Update max value of a node based on its children
    # ----------------------------------------------------------
    def _update_max(self, node):
        if node is None:
            return
        node.max = node.high
        if node.left:
            node.max = max(node.max, node.left.max)
        if node.right:
            node.max = max(node.max, node.right.max)

    # ----------------------------------------------------------
    # OPERATION 1: INSERT
    # ----------------------------------------------------------
    def insert(self, low, high):
        """
        Insert interval [low, high] into the tree.
        BST insert based on 'low' value.
        Updates 'max' on the way back up.

        Time Complexity: O(log n) average, O(n) worst case
        """
        if low > high:
            raise ValueError(f"Invalid interval: low ({low}) must be <= high ({high})")
        self.root = self._insert(self.root, low, high)

    def _insert(self, node, low, high):
        # Base case: empty spot found, create new node
        if node is None:
            return IntervalNode(low, high)

        # BST insert: go left if low is smaller, right otherwise
        if low < node.low:
            node.left  = self._insert(node.left, low, high)
        else:
            node.right = self._insert(node.right, low, high)

        # Update max on the way back up
        self._update_max(node)
        return node

    # ----------------------------------------------------------
    # OPERATION 2: DELETE
    # ----------------------------------------------------------
    def delete(self, low, high):
        """
        Delete interval [low, high] from the tree.
        Uses inorder successor strategy for nodes with two children.

        Time Complexity: O(log n) average, O(n) worst case
        """
        self.root = self._delete(self.root, low, high)

    def _delete(self, node, low, high):
        if node is None:
            return None  # Interval not found

        if low < node.low:
            node.left  = self._delete(node.left, low, high)

        elif low > node.low:
            node.right = self._delete(node.right, low, high)

        else:
            # low matches — now check high too
            if node.high != high:
                # Same low but different high — search right subtree
                node.right = self._delete(node.right, low, high)

            else:
                # FOUND the node to delete
                if node.left is None:
                    return node.right   # Replace with right child
                if node.right is None:
                    return node.left    # Replace with left child

                # Node has TWO children
                # Find inorder successor = leftmost node in right subtree
                successor      = self._get_min(node.right)
                node.low       = successor.low
                node.high      = successor.high
                node.right     = self._delete(node.right, successor.low, successor.high)

        # Update max on the way back up
        self._update_max(node)
        return node

    def _get_min(self, node):
        """Get the leftmost (minimum low) node in subtree."""
        while node.left:
            node = node.left
        return node

    # ----------------------------------------------------------
    # OPERATION 3: POINT QUERY
    # ----------------------------------------------------------
    def point_query(self, point):
        """
        Find ALL intervals that contain the given point.
        i.e., intervals where low <= point <= high

        Uses max augmentation to prune subtrees early.

        Time Complexity: O(log n + k), k = number of results

        Args:
            point (int): The point to search for

        Returns:
            list of (low, high) tuples
        """
        result = []
        self._point_query(self.root, point, result)
        return result

    def _point_query(self, node, point, result):
        if node is None:
            return

        # PRUNING: if max of subtree < point, no interval can contain it
        if node.max < point:
            return

        # Search left subtree first
        self._point_query(node.left, point, result)

        # Check current node
        if node.low <= point <= node.high:
            result.append((node.low, node.high))

        # Search right subtree only if low <= point
        # (if low > point, right subtree also won't have valid intervals)
        if node.low <= point:
            self._point_query(node.right, point, result)

    # ----------------------------------------------------------
    # OPERATION 4: OVERLAP QUERY
    # ----------------------------------------------------------
    def overlap_query(self, low, high):
        """
        Find ALL intervals that overlap with the query interval [low, high].
        Two intervals [a,b] and [c,d] overlap if a <= d AND b >= c

        Uses max augmentation to prune subtrees early.

        Time Complexity: O(log n + k), k = number of results

        Args:
            low  (int): Start of query interval
            high (int): End of query interval

        Returns:
            list of (low, high) tuples
        """
        if low > high:
            raise ValueError(f"Invalid query interval: low ({low}) must be <= high ({high})")
        result = []
        self._overlap_query(self.root, low, high, result)
        return result

    def _overlap_query(self, node, low, high, result):
        if node is None:
            return

        # PRUNING: if max of subtree < low, no interval can overlap
        if node.max < low:
            return

        # Search left subtree
        self._overlap_query(node.left, low, high, result)

        # Check current node: overlaps if node.low <= high AND node.high >= low
        if node.low <= high and node.high >= low:
            result.append((node.low, node.high))

        # Search right subtree only if node.low <= high
        if node.low <= high:
            self._overlap_query(node.right, low, high, result)

    # ----------------------------------------------------------
    # OPERATION 5: INORDER TRAVERSAL
    # ----------------------------------------------------------
    def inorder(self):
        """
        Return all intervals in sorted order (by low value).
        Useful for verifying BST structure.

        Time Complexity: O(n)

        Returns:
            list of (low, high) tuples sorted by low
        """
        result = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node, result):
        if node is None:
            return
        self._inorder(node.left, result)
        result.append((node.low, node.high))
        self._inorder(node.right, result)

    # ----------------------------------------------------------
    # UTILITY METHODS
    # ----------------------------------------------------------
    def is_empty(self):
        """Check if tree is empty. O(1)"""
        return self.root is None

    def size(self):
        """Return total number of intervals in tree. O(n)"""
        return self._count(self.root)

    def _count(self, node):
        if node is None:
            return 0
        return 1 + self._count(node.left) + self._count(node.right)

    def height(self):
        """Return height of the tree. O(n)"""
        return self._height(self.root)

    def _height(self, node):
        if node is None:
            return 0
        return 1 + max(self._height(node.left), self._height(node.right))

    def __len__(self):
        return self.size()

    def __repr__(self):
        return f"IntervalTree(size={self.size()}, height={self.height()})"
