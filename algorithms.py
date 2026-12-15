import heapq


# AI-assisted (Gemini 4 Hydrogen), checked by me
def binary_search(sorted_items, target):
    """Return the index of target in sorted_items, or -1 if not found."""
    low = 0
    high = len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        value = sorted_items[mid]
        if value == target:
            return mid
        if value < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


# AI-assisted (Gemini 4 Hydrogen), checked by me
def _merge(left, right, key_fn):
    """Merge two sorted lists stably using key_fn."""
    merged = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if key_fn(left[i]) <= key_fn(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


# AI-assisted (Gemini 4 Hydrogen), checked by me
def merge_sort(items, key=None):
    """Return a new stably sorted list in ascending order without modifying items."""
    if len(items) <= 1:
        return list(items)
    key_fn = key if key is not None else (lambda x: x)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key=key_fn)
    right = merge_sort(items[mid:], key=key_fn)
    return _merge(left, right, key_fn)


# AI-assisted (Gemini 4 Hydrogen), checked by me
def find_duplicates(ids):
    """Return sorted unique IDs that appear more than once in O(n) time."""
    seen = set()
    duplicates = set()
    for item_id in ids:
        if item_id in seen:
            duplicates.add(item_id)
        else:
            seen.add(item_id)
    return sorted(duplicates)


# AI-assisted (Gemini 4 Hydrogen), checked by me
def top_k_heaviest(parcels, k):
    """Return IDs of the k heaviest parcels, breaking ties by smaller parcel ID."""
    if k <= 0:
        return []
    ordered = sorted(parcels, key=lambda item: (-item[1], item[0]))
    return [parcel_id for parcel_id, _ in ordered[:k]]


# AI-assisted (Gemini 4 Hydrogen), checked by me
def build_graph(rows):
    """Build an undirected weighted adjacency dictionary from (town_a, town_b, km) rows."""
    graph = {}
    for town_a, town_b, km in rows:
        distance = int(km)
        graph.setdefault(town_a, {})[town_b] = distance
        graph.setdefault(town_b, {})[town_a] = distance
    return graph


# AI-assisted (Gemini 4 Hydrogen), checked by me
def shortest_route(graph, start, end):
    """Find the shortest route between start and end using Dijkstra's algorithm."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")
    if end not in graph:
        raise ValueError(f"Unknown town: {end}")
    if start == end:
        return (0, [start])

    distances = {start: 0}
    previous = {}
    heap = [(0, start)]

    while heap:
        current_dist, current = heapq.heappop(heap)
        if current == end:
            path = []
            node = end
            while node is not None:
                path.append(node)
                node = previous.get(node)
            path.reverse()
            return (current_dist, path)

        if current_dist > distances.get(current, float("inf")):
            continue

        for neighbor, weight in graph[current].items():
            new_dist = current_dist + weight
            if new_dist < distances.get(neighbor, float("inf")):
                distances[neighbor] = new_dist
                previous[neighbor] = current
                heapq.heappush(heap, (new_dist, neighbor))

    return (None, [])
