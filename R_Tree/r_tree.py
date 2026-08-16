# ============================================================
# r_tree.py
# Complete R-Tree Implementation - Python Library
# DSA2 Project - Review 1
# ============================================================
#
# WHAT IS AN R-TREE?
# An R-Tree is a tree data structure for storing 2D spatial
# data (rectangles, points, polygons).
#
# Core idea: Group nearby rectangles together using
# Minimum Bounding Rectangles (MBR).
#
# Each internal node stores MBRs of its children.
# Each leaf node stores actual rectangles.
#
# When a node exceeds max capacity (M), it SPLITS into two.
# This keeps the tree balanced.
# ============================================================


# ============================================================
# Rectangle Class — Core Building Block
# ============================================================

class Rectangle:
    """
    Represents a 2D axis-aligned rectangle (or MBR).

    Attributes:
        x1, y1 : Bottom-left corner
        x2, y2 : Top-right corner
    """

    def __init__(self, x1, y1, x2, y2):
        # Always ensure x1 <= x2, y1 <= y2
        self.x1 = min(x1, x2)
        self.y1 = min(y1, y2)
        self.x2 = max(x1, x2)
        self.y2 = max(y1, y2)

    def area(self):
        """Return area of this rectangle."""
        return (self.x2 - self.x1) * (self.y2 - self.y1)

    def overlaps(self, other):
        """
        Check if this rectangle overlaps with another.
        Two rects overlap if they intersect on both axes.
        """
        return (self.x1 <= other.x2 and self.x2 >= other.x1 and
                self.y1 <= other.y2 and self.y2 >= other.y1)

    def contains_point(self, x, y):
        """Check if point (x, y) is inside this rectangle."""
        return self.x1 <= x <= self.x2 and self.y1 <= y <= self.y2

    def enlargement_needed(self, other):
        """
        How much area increase is needed to include 'other' in this rect?
        Used during insert to choose best subtree.
        """
        new_x1 = min(self.x1, other.x1)
        new_y1 = min(self.y1, other.y1)
        new_x2 = max(self.x2, other.x2)
        new_y2 = max(self.y2, other.y2)
        new_area = (new_x2 - new_x1) * (new_y2 - new_y1)
        return new_area - self.area()

    def merge(self, other):
        """
        Return the MBR (smallest bounding rectangle)
        that contains both this and other rectangle.
        """
        return Rectangle(
            min(self.x1, other.x1),
            min(self.y1, other.y1),
            max(self.x2, other.x2),
            max(self.y2, other.y2)
        )

    def min_distance(self, x, y):
        """
        Minimum distance from point (x, y) to this rectangle.
        If point is inside, distance = 0.
        """
        dx = max(self.x1 - x, 0, x - self.x2)
        dy = max(self.y1 - y, 0, y - self.y2)
        return (dx ** 2 + dy ** 2) ** 0.5

    def center(self):
        """Return center point of this rectangle."""
        return ((self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2)

    def __repr__(self):
        return f"Rect({self.x1},{self.y1},{self.x2},{self.y2})"

    def __eq__(self, other):
        if not isinstance(other, Rectangle):
            return False
        return (self.x1 == other.x1 and self.y1 == other.y1 and
                self.x2 == other.x2 and self.y2 == other.y2)


# ============================================================
# R-Tree Node Class
# ============================================================

class RTreeNode:
    """
    A node in the R-Tree.

    Attributes:
        is_leaf  : True if this is a leaf node (stores actual rectangles)
        entries  : List of (Rectangle, child)
                   - Leaf node   : (Rectangle, Rectangle) — actual data
                   - Internal node: (Rectangle, RTreeNode) — child pointer
        mbr      : Minimum Bounding Rectangle of all entries in this node
    """

    def __init__(self, is_leaf=True):
        self.is_leaf = is_leaf
        self.entries = []
        self.mbr = None

    def update_mbr(self):
        """Recalculate MBR based on current entries."""
        if not self.entries:
            self.mbr = None
            return
        rects = [e[0] for e in self.entries]
        self.mbr = rects[0]
        for r in rects[1:]:
            self.mbr = self.mbr.merge(r)

    def __repr__(self):
        return f"RTreeNode(leaf={self.is_leaf}, entries={len(self.entries)}, mbr={self.mbr})"


# ============================================================
# R-Tree Class
# ============================================================

class RTree:
    """
    R-Tree — Spatial index for 2D rectangles.

    Uses Linear Split algorithm for node overflow handling.

    Operations:
        insert(x1, y1, x2, y2)         → O(log n)
        search(x1, y1, x2, y2)         → O(log n + k)
        nearest_neighbor(x, y)          → O(log n)
        size()                          → O(1)
        height()                        → O(log n)
        is_empty()                      → O(1)

    Args:
        max_entries (int): Maximum entries per node M (default=4)
    """

    def __init__(self, max_entries=4):
        self.max_entries = max_entries
        self.min_entries = max(1, max_entries // 2)
        self.root        = RTreeNode(is_leaf=True)
        self._size       = 0

    # ----------------------------------------------------------
    # OPERATION 1: INSERT
    # ----------------------------------------------------------

    def insert(self, x1, y1, x2, y2):
        """
        Insert rectangle [x1, y1, x2, y2] into the R-Tree.

        Steps:
        1. Find best leaf node (minimum area enlargement)
        2. Insert into leaf
        3. If leaf overflows → split
        4. Propagate split up to root if needed

        Time Complexity: O(log n)
        """
        rect     = Rectangle(x1, y1, x2, y2)
        new_node = self._insert(self.root, rect)
        self._size += 1

        # If root was split, create new root
        if new_node:
            old_root = self.root
            old_root.update_mbr()
            new_node.update_mbr()

            new_root         = RTreeNode(is_leaf=False)
            new_root.entries = [
                (old_root.mbr, old_root),
                (new_node.mbr, new_node)
            ]
            new_root.update_mbr()
            self.root = new_root

    def _insert(self, node, rect):
        """Recursive insert. Returns new node if split occurred."""
        if node.is_leaf:
            # Insert into leaf
            node.entries.append((rect, rect))
            node.update_mbr()

            # Check overflow
            if len(node.entries) > self.max_entries:
                return self._split(node)
            return None

        else:
            # Choose best child (minimum area enlargement)
            best_entry = self._choose_subtree(node, rect)
            new_node   = self._insert(best_entry[1], rect)

            # Update chosen child's MBR
            idx              = node.entries.index(best_entry)
            node.entries[idx] = (best_entry[1].mbr, best_entry[1])
            node.update_mbr()

            # If child split, add new node to current node
            if new_node:
                new_node.update_mbr()
                node.entries.append((new_node.mbr, new_node))
                node.update_mbr()

                # Check overflow
                if len(node.entries) > self.max_entries:
                    return self._split(node)
            return None

    def _choose_subtree(self, node, rect):
        """
        Choose child entry with minimum area enlargement.
        Tie-break: choose smaller area.
        """
        best            = None
        best_enlargement = float('inf')
        best_area       = float('inf')

        for entry in node.entries:
            child_rect  = entry[0]
            enlargement = child_rect.enlargement_needed(rect)
            area        = child_rect.area()

            if (enlargement < best_enlargement or
                    (enlargement == best_enlargement and area < best_area)):
                best             = entry
                best_enlargement = enlargement
                best_area        = area

        return best

    # ----------------------------------------------------------
    # NODE SPLIT — Linear Split Algorithm
    # ----------------------------------------------------------

    def _split(self, node):
        """
        Split an overflowing node into two nodes.

        Linear Split Steps:
        1. Pick 2 seeds — most separated pair
        2. Assign remaining entries to the group with less enlargement

        Returns the new (second) node after split.
        """
        entries = node.entries[:]

        # Step 1: Pick seeds
        seed1, seed2 = self._pick_seeds(entries)

        group1    = [seed1]
        group2    = [seed2]
        remaining = [e for e in entries if e != seed1 and e != seed2]

        # Step 2: Distribute remaining entries
        while remaining:
            # Force assign if one group needs all remaining to reach min
            if len(group1) + len(remaining) == self.min_entries:
                group1.extend(remaining)
                break
            if len(group2) + len(remaining) == self.min_entries:
                group2.extend(remaining)
                break

            entry = remaining.pop(0)

            # Calculate current MBR for each group
            mbr1 = group1[0][0]
            for e in group1[1:]:
                mbr1 = mbr1.merge(e[0])

            mbr2 = group2[0][0]
            for e in group2[1:]:
                mbr2 = mbr2.merge(e[0])

            # Assign to group with less enlargement
            d1 = mbr1.enlargement_needed(entry[0])
            d2 = mbr2.enlargement_needed(entry[0])

            if d1 <= d2:
                group1.append(entry)
            else:
                group2.append(entry)

        # Update original node with group1
        node.entries = group1
        node.update_mbr()

        # Create new node with group2
        new_node         = RTreeNode(is_leaf=node.is_leaf)
        new_node.entries = group2
        new_node.update_mbr()

        return new_node

    def _pick_seeds(self, entries):
        """
        Pick two most separated entries as seeds.
        Uses center-to-center distance.
        """
        best_pair       = (entries[0], entries[1])
        best_separation = float('-inf')

        for i in range(len(entries)):
            for j in range(i + 1, len(entries)):
                cx1, cy1 = entries[i][0].center()
                cx2, cy2 = entries[j][0].center()
                dist     = ((cx1 - cx2) ** 2 + (cy1 - cy2) ** 2) ** 0.5

                if dist > best_separation:
                    best_separation = dist
                    best_pair       = (entries[i], entries[j])

        return best_pair

    # ----------------------------------------------------------
    # OPERATION 2: RANGE SEARCH
    # ----------------------------------------------------------

    def search(self, x1, y1, x2, y2):
        """
        Find ALL rectangles that overlap with query rectangle.

        Steps:
        1. If node MBR doesn't overlap query → prune (skip)
        2. If leaf → check each entry for overlap
        3. If internal → recurse into overlapping children

        Time Complexity: O(log n + k), k = number of results

        Returns:
            list of (x1, y1, x2, y2) tuples
        """
        query   = Rectangle(x1, y1, x2, y2)
        results = []
        self._search(self.root, query, results)
        return results

    def _search(self, node, query, results):
        if node is None or node.mbr is None:
            return

        # Prune: skip if no overlap with node's MBR
        if not node.mbr.overlaps(query):
            return

        if node.is_leaf:
            for rect, data in node.entries:
                if rect.overlaps(query):
                    results.append((rect.x1, rect.y1, rect.x2, rect.y2))
        else:
            for child_rect, child_node in node.entries:
                if child_rect.overlaps(query):
                    self._search(child_node, query, results)

    # ----------------------------------------------------------
    # OPERATION 3: NEAREST NEIGHBOR
    # ----------------------------------------------------------

    def nearest_neighbor(self, x, y):
        """
        Find the rectangle CLOSEST to point (x, y).

        Uses branch-and-bound with min-distance pruning:
        - Sort children by min distance to query point
        - Prune branches that can't improve current best

        Time Complexity: O(log n) average

        Returns:
            (x1, y1, x2, y2) tuple or None if tree is empty
        """
        if self.root is None or self.root.mbr is None:
            return None

        best      = [None]
        best_dist = [float('inf')]
        self._nearest_neighbor(self.root, x, y, best, best_dist)
        return best[0]

    def _nearest_neighbor(self, node, x, y, best, best_dist):
        if node is None or node.mbr is None:
            return

        # Prune: if min distance to this node > best found, skip
        if node.mbr.min_distance(x, y) > best_dist[0]:
            return

        if node.is_leaf:
            for rect, data in node.entries:
                dist = rect.min_distance(x, y)
                if dist < best_dist[0]:
                    best_dist[0] = dist
                    best[0]      = (rect.x1, rect.y1, rect.x2, rect.y2)
        else:
            # Visit children sorted by min distance (better pruning)
            children = [
                (child_rect.min_distance(x, y), child_rect, child_node)
                for child_rect, child_node in node.entries
            ]
            children.sort(key=lambda c: c[0])

            for dist, child_rect, child_node in children:
                if dist <= best_dist[0]:
                    self._nearest_neighbor(child_node, x, y, best, best_dist)

    # ----------------------------------------------------------
    # UTILITY METHODS
    # ----------------------------------------------------------

    def size(self):
        """Return total number of rectangles stored. O(1)"""
        return self._size

    def height(self):
        """Return height of the tree. O(log n)"""
        return self._height(self.root)

    def _height(self, node):
        if node is None or node.is_leaf:
            return 1
        return 1 + self._height(node.entries[0][1])

    def is_empty(self):
        """Check if tree is empty. O(1)"""
        return self._size == 0

    def __len__(self):
        return self._size

    def __repr__(self):
        return (f"RTree(size={self.size()}, height={self.height()}, "
                f"max_entries={self.max_entries})")
