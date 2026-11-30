class Rectangle:
    def __init__(self, x1, y1, x2, y2):
        self.x1 = min(x1, x2)
        self.y1 = min(y1, y2)
        self.x2 = max(x1, x2)
        self.y2 = max(y1, y2)

    def area(self):
        return (self.x2 - self.x1) * (self.y2 - self.y1)

    def overlaps(self, other):
        return (self.x1 <= other.x2 and self.x2 >= other.x1 and
                self.y1 <= other.y2 and self.y2 >= other.y1)

    def merge(self, other):
        # smallest rectangle that covers both
        return Rectangle(min(self.x1, other.x1), min(self.y1, other.y1),
                         max(self.x2, other.x2), max(self.y2, other.y2))

    def enlargement(self, other):
        return self.merge(other).area() - self.area()

    def center(self):
        return ((self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2)

    def distance_to_point(self, x, y):
        dx = max(self.x1 - x, 0, x - self.x2)
        dy = max(self.y1 - y, 0, y - self.y2)
        return (dx * dx + dy * dy) ** 0.5

    def as_tuple(self):
        return (self.x1, self.y1, self.x2, self.y2)


class Node:
    # leaf node: entries are Rectangles
    # internal node: entries are child Nodes
    def __init__(self, is_leaf):
        self.is_leaf = is_leaf
        self.entries = []
        self.mbr = None      # rectangle covering everything in this node

    def update_mbr(self):
        if not self.entries:
            self.mbr = None
            return
        self.mbr = get_rect(self.entries[0])
        for entry in self.entries[1:]:
            self.mbr = self.mbr.merge(get_rect(entry))


def get_rect(entry):
    if isinstance(entry, Node):
        return entry.mbr
    return entry


def bounding_rect(entries):
    result = get_rect(entries[0])
    for entry in entries[1:]:
        result = result.merge(get_rect(entry))
    return result


class RTree:
    def __init__(self, max_entries=4):
        self.max_entries = max_entries
        self.min_entries = max_entries // 2
        self.root = Node(True)
        self.count = 0

    # insert
    def insert(self, x1, y1, x2, y2):
        rect = Rectangle(x1, y1, x2, y2)
        new_node = self._insert(self.root, rect)
        self.count += 1
        if new_node:
            # root was split, so make a new root above both halves
            new_root = Node(False)
            new_root.entries = [self.root, new_node]
            new_root.update_mbr()
            self.root = new_root

    def _insert(self, node, rect):
        if node.is_leaf:
            node.entries.append(rect)
        else:
            child = self.choose_child(node, rect)
            new_child = self._insert(child, rect)
            if new_child:
                node.entries.append(new_child)
        node.update_mbr()
        if len(node.entries) > self.max_entries:
            return self.split(node)
        return None

    def choose_child(self, node, rect):
        # pick the child whose rectangle grows the least
        best = None
        for child in node.entries:
            if best is None:
                best = child
                continue
            grow = child.mbr.enlargement(rect)
            best_grow = best.mbr.enlargement(rect)
            if grow < best_grow or (grow == best_grow and child.mbr.area() < best.mbr.area()):
                best = child
        return best

    # split a node that has too many entries
    def split(self, node):
        entries = node.entries

        # pick the two entries whose centers are farthest apart
        seed1, seed2 = 0, 1
        farthest = -1
        for i in range(len(entries)):
            for j in range(i + 1, len(entries)):
                x1, y1 = get_rect(entries[i]).center()
                x2, y2 = get_rect(entries[j]).center()
                dist = (x1 - x2) ** 2 + (y1 - y2) ** 2
                if dist > farthest:
                    farthest = dist
                    seed1, seed2 = i, j

        group1 = [entries[seed1]]
        group2 = [entries[seed2]]
        rest = [e for k, e in enumerate(entries) if k != seed1 and k != seed2]

        while rest:
            # if one group needs all the rest to reach the minimum, give them
            if len(group1) + len(rest) == self.min_entries:
                group1 += rest
                break
            if len(group2) + len(rest) == self.min_entries:
                group2 += rest
                break
            entry = rest.pop()
            grow1 = bounding_rect(group1).enlargement(get_rect(entry))
            grow2 = bounding_rect(group2).enlargement(get_rect(entry))
            if grow1 <= grow2:
                group1.append(entry)
            else:
                group2.append(entry)

        node.entries = group1
        node.update_mbr()
        new_node = Node(node.is_leaf)
        new_node.entries = group2
        new_node.update_mbr()
        return new_node

    # search: all rectangles overlapping the query rectangle
    def search(self, x1, y1, x2, y2):
        query = Rectangle(x1, y1, x2, y2)
        result = []
        self._search(self.root, query, result)
        return result

    def _search(self, node, query, result):
        if node.mbr is None or not node.mbr.overlaps(query):
            return
        for entry in node.entries:
            if node.is_leaf:
                if entry.overlaps(query):
                    result.append(entry.as_tuple())
            else:
                self._search(entry, query, result)

    # nearest rectangle to a point
    def nearest_neighbor(self, x, y):
        best = [None, float('inf')]     # [rectangle, distance]
        self._nearest(self.root, x, y, best)
        return best[0]

    def _nearest(self, node, x, y, best):
        if node.mbr is None or node.mbr.distance_to_point(x, y) > best[1]:
            return
        if node.is_leaf:
            for rect in node.entries:
                dist = rect.distance_to_point(x, y)
                if dist < best[1]:
                    best[0] = rect.as_tuple()
                    best[1] = dist
        else:
            # go to the closest child first
            children = sorted(node.entries, key=lambda c: c.mbr.distance_to_point(x, y))
            for child in children:
                self._nearest(child, x, y, best)

    # delete
    def delete(self, x1, y1, x2, y2):
        target = Rectangle(x1, y1, x2, y2)
        found = self._delete(self.root, target)
        if found:
            self.count -= 1
            # shrink the tree if the root is left with one child or none
            if not self.root.is_leaf:
                if len(self.root.entries) == 0:
                    self.root = Node(True)
                elif len(self.root.entries) == 1:
                    self.root = self.root.entries[0]
        return found

    def _delete(self, node, target):
        if node.mbr is None or not node.mbr.overlaps(target):
            return False
        if node.is_leaf:
            for rect in node.entries:
                if rect.as_tuple() == target.as_tuple():
                    node.entries.remove(rect)
                    node.update_mbr()
                    return True
            return False
        for child in node.entries:
            if self._delete(child, target):
                if len(child.entries) == 0:
                    node.entries.remove(child)
                node.update_mbr()
                return True
        return False

    def size(self):
        return self.count

    def height(self):
        h = 1
        node = self.root
        while not node.is_leaf:
            node = node.entries[0]
            h += 1
        return h

    def is_empty(self):
        return self.count == 0
