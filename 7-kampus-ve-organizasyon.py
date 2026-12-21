"""7. Kampüs hatlarını seç ve organizasyon ağacını gez.

Girdi campus_links.csv ve org_chart.csv. Çıktı en ucuz bağlantı ağı,
simetrik matrisin sıkıştırılmış hali ve yöneticiye göre ağaç gezintileridir.
"""

from sys import getsizeof

from veri_io import adim_yukle, csv_rows, write_rows

temas = adim_yukle("6-temas-kumeleri")
laboratuvar = adim_yukle("5-laboratuvar")


def read_links(folder):
    buildings = {}
    edges = []
    for row in csv_rows(folder, "campus_links.csv"):
        left, right = row["building_a"], row["building_b"]
        buildings[left] = buildings[right] = None
        edges.append((left, right, int(row["cost_k_tl"])))
    return list(buildings), edges


def kruskal(buildings, edges):
    indices = {name: index for index, name in enumerate(buildings)}
    components = temas.WeightedQuickUnion(len(buildings))
    chosen = []
    for edge in laboratuvar.merge_sort(edges, key=lambda edge: edge[2]):
        left, right, _ = edge
        # Aynı kümenin iki ucunu birleştirmek döngü oluşturur. union bu durumda False verir.
        if components.union(indices[left], indices[right]):
            chosen.append(edge)
            # Her kabul iki kümeyi birleştirir. n binada n-1 hatla tek küme kalır.
            if len(chosen) == len(buildings) - 1:
                break
    if buildings and len(chosen) != len(buildings) - 1:
        raise ValueError("campus graph is disconnected")
    return chosen


def route_matrix(buildings, edges):
    indices = {building: index for index, building in enumerate(buildings)}
    matrix = [[0] * len(buildings) for _ in buildings]
    for left, right, cost in edges:
        row, column = indices[left], indices[right]
        current = matrix[row][column]
        if current == 0 or cost < current:
            # Kablo iki yönlü. A'dan B'ye ve B'den A'ya aynı maliyeti yazıyoruz.
            matrix[row][column] = cost
            matrix[column][row] = cost
    return matrix


def prim(buildings, matrix, start="Data Center"):
    size = len(buildings)
    if size == 0:
        return []

    indices = {name: index for index, name in enumerate(buildings)}
    infinity = float("inf")
    # İlk bina ücretsiz başlar. Diğerleri için henüz bir bağlantı bulmadık.
    best_cost = [infinity] * size
    best_cost[indices[start]] = 0
    previous = [-1] * size
    used = [False] * size
    chosen = []

    for _ in buildings:
        # Ağın dışında kalan en ucuz binayı bul.
        next_building = -1
        cheapest = infinity
        for candidate in range(size):
            if not used[candidate] and best_cost[candidate] < cheapest:
                cheapest = best_cost[candidate]
                next_building = candidate
        if next_building == -1:
            raise ValueError("Kampüs grafı bağlı değil.")

        used[next_building] = True
        parent = previous[next_building]
        if parent != -1:
            chosen.append((buildings[parent], buildings[next_building], cheapest))

        # Yeni binadan diğer binalara daha ucuz bağlantı varsa güncelle.
        for candidate, cost in enumerate(matrix[next_building]):
            if used[candidate] or cost == 0:
                continue
            if cost < best_cost[candidate]:
                best_cost[candidate] = cost
                previous[candidate] = next_building
    return chosen


def lower_triangle(matrix):
    values = []
    for row in range(len(matrix)):
        for column in range(row + 1):
            values.append(matrix[row][column])
    return values


def triangle_index(row, column):
    if row < column:
        row, column = column, row
    # Önceki satırlar 1 + 2 + ... + row hücre içerir.
    return row * (row + 1) // 2 + column


def container_bytes(matrix):
    """Count the list containers; scalar objects are shared by representations."""
    return getsizeof(matrix) + sum(getsizeof(row) for row in matrix)


class OrgNode:
    def __init__(self, node_id, name, role):
        self.node_id = node_id
        self.name = name
        self.role = role
        self.children = []


def read_org_chart(folder):
    rows = list(csv_rows(folder, "org_chart.csv"))
    nodes = {}
    for row in rows:
        node_id = row["node_id"]
        nodes[node_id] = OrgNode(node_id, row["name"], row["role"])

    # Tüm düğümler oluştuktan sonra çocukları üstlerine bağla.
    roots = []
    for row in rows:
        node, parent_id = nodes[row["node_id"]], row["parent_id"]
        if parent_id:
            nodes[parent_id].children.append(node)
        else:
            roots.append(node)
    if len(roots) != 1 or len(nodes) != len(rows):
        raise ValueError("organization must have one root and unique node IDs")
    if sum(1 for _ in org_levels(roots[0])) != len(nodes):
        raise ValueError("organization contains an unreachable reporting cycle")
    return roots[0], nodes


def org_levels(root):
    level, depth = [root], 0
    while level:
        following = []
        for node in level:
            yield node, depth
            following.extend(node.children)
        level = following
        depth += 1


def headcount(manager):
    count = 0
    for child in manager.children:
        # 1 doğrudan bağlı kişiyi, özyinelemeli çağrı da onun ekibini sayar.
        count += 1 + headcount(child)
    return count


class BinaryOrgNode:
    def __init__(self, org_node):
        self.org_node = org_node
        self.left = None
        self.right = None


def to_binary(org_node):
    node = BinaryOrgNode(org_node)
    previous = None
    for child in org_node.children:
        sibling = to_binary(child)
        # İlk çocuk sola, kalan çocuklar sağ kardeş zincirine bağlanır.
        if previous is None:
            node.left = sibling
        else:
            previous.right = sibling
        previous = sibling
    return node


def depth_first(root, order):
    if order not in ("pre", "in", "post"):
        raise ValueError("order must be 'pre', 'in', or 'post'")
    traversal = []

    def visit(node):
        if node is None:
            return
        if order == "pre":
            traversal.append(node.org_node)
        visit(node.left)
        if order == "in":
            traversal.append(node.org_node)
        visit(node.right)
        if order == "post":
            traversal.append(node.org_node)

    visit(root)
    return traversal


def breadth_first(root):
    level = [root] if root is not None else []
    while level:
        following = []
        for node in level:
            yield node.org_node
            if node.left is not None:
                following.append(node.left)
            if node.right is not None:
                following.append(node.right)
        level = following


def mirror(node):
    if node is not None:
        node.left, node.right = node.right, node.left
        mirror(node.left)
        mirror(node.right)


def binary_shape(node):
    if node is None:
        return None
    return node.org_node.node_id, binary_shape(node.left), binary_shape(node.right)


def _is_complete(root):
    if root is None:
        return True
    level = [root]
    seen_empty = False
    while level:
        next_level = []
        for node in level:
            for child in (node.left, node.right):
                if child is None:
                    seen_empty = True
                elif seen_empty:
                    # Soldan sağa ilk boş konumdan sonra düğüm gelirse complete değildir.
                    return False
                else:
                    next_level.append(child)
        level = next_level
    return True


def _shape_checks(node):
    if node is None:
        return -1, True, True, True

    left_height, left_full, left_perfect, left_balanced = _shape_checks(node.left)
    right_height, right_full, right_perfect, right_balanced = _shape_checks(node.right)
    height = max(left_height, right_height) + 1

    # Full: düğümde sıfır ya da iki çocuk olmalı.
    same_child_state = (node.left is None) == (node.right is None)
    full = same_child_state and left_full and right_full
    # Perfect: iki alt ağaç perfect ve eşit yükseklikte.
    perfect = left_height == right_height and left_perfect and right_perfect
    balanced = abs(left_height - right_height) <= 1 and left_balanced and right_balanced
    return height, full, perfect, balanced


def binary_types(root):
    height, full, perfect, balanced = _shape_checks(root)
    complete = _is_complete(root)
    return {"height": height, "full": full, "complete": complete,
            "perfect": perfect, "balanced": balanced}


# Notebook örneği. Önce kablo ağını, sonra ayrı organizasyon ağacını ele al.

def _show_network(veri, cikti, ayrintili):
    buildings, candidates = read_links(veri)
    matrix = route_matrix(buildings, candidates)
    compact = lower_triangle(matrix)
    kruskal_edges = kruskal(buildings, candidates)
    prim_edges = prim(buildings, matrix)

    all_cost = sum(edge[2] for edge in candidates)
    kruskal_cost = sum(edge[2] for edge in kruskal_edges)
    prim_cost = sum(edge[2] for edge in prim_edges)
    assert kruskal_cost == prim_cost
    saving = all_cost - kruskal_cost

    print(f"Aday ağ: {len(candidates)} hat, {all_cost} bin TL")
    print(f"Kruskal: {len(kruskal_edges)} hat, {kruskal_cost} bin TL")
    print(f"Prim: {len(prim_edges)} hat, {prim_cost} bin TL")
    print("Tasarruf:", saving, "bin TL")
    print("Matris hücreleri:", len(buildings) ** 2, "→", len(compact))
    dense_bytes = container_bytes(matrix)
    compact_bytes = getsizeof(compact)
    print("Matris kapsayıcı belleği:", dense_bytes, "→", compact_bytes, "bayt")
    print("Bellek tasarrufu:", dense_bytes - compact_bytes, "bayt")
    for name, edges in (("Kruskal", kruskal_edges), ("Prim", prim_edges)):
        if ayrintili:
            print(name, "hatları:")
            for start, end, cost in edges:
                print(f"  {start} → {end}: {cost} bin TL")
        else:
            print(name, "ilk 3 hat:", edges[:3])

    columns = ("baslangic", "bitis", "bin_tl")
    write_rows(f"{cikti}/07-kampus-hatlari.csv", columns, kruskal_edges)
    write_rows(f"{cikti}/07-prim-hatlari.csv", columns, prim_edges)
    return saving


def _show_org_chart(veri, cikti, manager_id, ayrintili):
    root, nodes = read_org_chart(veri)
    binary = to_binary(root)
    shapes = binary_types(binary)
    original = binary_shape(binary)
    mirror(binary)
    mirror(binary)
    assert binary_shape(binary) == original

    degree = max(len(node.children) for node in nodes.values())
    leaves = [node.name for node in nodes.values() if not node.children]
    manager = root if manager_id is None else nodes[manager_id]
    print("Ağaç derecesi:", degree, "| Yaprak:", len(leaves))
    print("Yönetici:", manager.name, "| Altındaki personel:", headcount(manager))
    if ayrintili:
        print("Yapraklar:", ", ".join(leaves))
    print("İkili ağacın özellikleri:", shapes)
    print("İki aynalama sonunda bağlantılar doğrulandı.")

    visit_orders = []
    orders = (
        ("Pre-order", depth_first(binary, "pre")),
        ("In-order", depth_first(binary, "in")),
        ("Post-order", depth_first(binary, "post")),
        ("BFS", list(breadth_first(binary))),
    )
    for label, visited in orders:
        if ayrintili:
            print(label + ":", " → ".join(node.name for node in visited))
        else:
            print(label, "ilk 3:", [node.name for node in visited[:3]])
        for node in visited:
            visit_orders.append((label, node.node_id, node.name))

    levels = []
    for node, level in org_levels(root):
        is_leaf = not node.children
        levels.append((node.node_id, node.name, level, is_leaf))
    write_rows(f"{cikti}/07-organizasyon-seviyeleri.csv",
               ("kimlik", "ad", "seviye", "yaprak"), levels)
    write_rows(f"{cikti}/07-organizasyon-dolasimlari.csv", ("sira", "kimlik", "ad"), visit_orders)


def calistir(veri, cikti, manager_id=None, ayrintili=False):
    saving = _show_network(veri, cikti, ayrintili)
    _show_org_chart(veri, cikti, manager_id, ayrintili)
    return saving
