from __future__ import annotations
import json, os, random, heapq
from typing import Dict, List, Tuple, Optional, Set

JSON_FILE = "agenda.json"
DAYS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

def load_data() -> Dict:
    if not os.path.exists(JSON_FILE):
        raise FileNotFoundError("No existe agenda.json. Ejecuta 001_InsertionSort.py primero.")
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("places", [])
    data.setdefault("edges", {})
    data.setdefault("activities", [])
    return data

def normalize_day(s: str) -> str:
    s = s.strip()
    if not s:
        return s
    return s[:1].upper() + s[1:].lower()

def build_graph_with_weights(
    places: List[str],
    edges: Dict[str, Dict[str, int]],
    traffic_random: bool = True
) -> Tuple[Dict[str, List[Tuple[str, int]]], Dict[Tuple[str, str], int]]:
    adj = {p: [] for p in places}
    wmap: Dict[Tuple[str, str], int] = {}

    for k, t in edges.items():
        parts = k.split("|")
        if len(parts) != 2:
            continue
        u, v = parts
        if u not in adj or v not in adj:
            continue

        use_traffic = random.choice([True, False]) if traffic_random else False
        w = int(t["yes"] if use_traffic else t["no"])

        adj[u].append((v, w))
        adj[v].append((u, w))
        wmap[(u, v)] = w
        wmap[(v, u)] = w

    return adj, wmap

def dijkstra(adj: Dict[str, List[Tuple[str, int]]], src: str, dst: str) -> Tuple[int, List[str]]:
    dist = {n: 10**9 for n in adj}
    prev: Dict[str, Optional[str]] = {n: None for n in adj}
    dist[src] = 0

    pq: List[Tuple[int, str]] = [(0, src)]
    visited = set()

    while pq:
        d, u = heapq.heappop(pq)
        if u in visited:
            continue
        visited.add(u)
        if u == dst:
            break

        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))

    if dist[dst] >= 10**9:
        return 10**9, []

    path: List[str] = []
    cur: Optional[str] = dst
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return dist[dst], path

def fixed_positions(places: List[str]) -> Dict[str, Tuple[float, float]]:
    # Layout “tipo mapa” (ajústalo a tu gusto)
    base = {
        "Casa": (0.0, 1.2),
        "CETI": (2.0, 0.3),
        "Trabajo": (1.0, -1.2),
        "Super": (-1.3, -0.5),
        "Gym": (-1.3, 0.7),
    }

    pos: Dict[str, Tuple[float, float]] = {}
    remaining = []

    for p in places:
        if p in base:
            pos[p] = base[p]
        else:
            remaining.append(p)

    # Si aparece algún lugar nuevo, lo acomodamos “a un lado”
    x0 = 2.8
    y0 = 1.0
    for i, p in enumerate(sorted(remaining)):
        pos[p] = (x0, y0 - 0.5 * i)

    return pos

def draw_day_route(
    places: List[str],
    edges: Dict[str, Dict[str, int]],
    wmap: Dict[Tuple[str, str], int],
    day: str,
    today: List[Dict[str, str]],
    highlight_edges: Set[Tuple[str, str]],
) -> None:
    import matplotlib.pyplot as plt

    pos = fixed_positions(places)

    fig = plt.figure(figsize=(10, 6))
    ax = fig.add_subplot(111)
    ax.set_title(f"Ruta del día (Dijkstra) - {day}")
    ax.axis("off")

    # Dibuja todas las conexiones en gris (una sola vez por arista)
    drawn = set()
    for k in edges.keys():
        u, v = k.split("|")
        if (v, u) in drawn:
            continue
        drawn.add((u, v))

        if u not in pos or v not in pos:
            continue

        x1, y1 = pos[u]
        x2, y2 = pos[v]
        ax.plot([x1, x2], [y1, y2], linewidth=1.2, color="0.75", zorder=1)

        # etiqueta de peso (el peso real usado está en wmap; si no existe, usa "no")
        w = wmap.get((u, v))
        if w is None:
            w = int(edges[k]["no"])
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        ax.text(mx, my, str(w), fontsize=9, ha="center", va="center", color="0.25", zorder=2)

    # Ruta del día en color
    for (u, v) in highlight_edges:
        if u not in pos or v not in pos:
            continue
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        ax.plot([x1, x2], [y1, y2], linewidth=4.0, color="tab:red", zorder=3)

    # Nodos
    xs = [pos[p][0] for p in places if p in pos]
    ys = [pos[p][1] for p in places if p in pos]
    ax.scatter(xs, ys, s=900, zorder=4)

    for p, (x, y) in pos.items():
        ax.text(x, y, p, ha="center", va="center", fontsize=10, zorder=5)

    # Lista de rutina a la izquierda
    lines = [f"{a['time']}  {a['place']}" for a in today]
    text = "Rutina:\n" + "\n".join(lines)
    ax.text(-2.4, 1.2, text, fontsize=10, va="top", ha="left")

    plt.tight_layout()
    plt.show()
    plt.close(fig)

def main():
    data = load_data()
    places: List[str] = data.get("places", [])
    edges: Dict[str, Dict[str, int]] = data.get("edges", {})
    acts: List[Dict[str, str]] = data.get("activities", [])

    day = normalize_day(input("¿Qué día es hoy?: "))
    if day not in DAYS:
        print("Día inválido.")
        return

    today = [a for a in acts if a.get("day") == day]
    if not today:
        print("No hay registros para ese día.")
        return

    print(f"\nRegistros de {day}:")
    for a in today:
        print(f"{a['time']:5} | {a['place']}")

    adj, wmap = build_graph_with_weights(places, edges, traffic_random=True)

    print("\nRutas (entre registros consecutivos):")
    highlight: Set[Tuple[str, str]] = set()
    ok_any = False

    for i in range(len(today) - 1):
        A = today[i]["place"]
        B = today[i + 1]["place"]

        if A == B:
            print(f"{A} -> {B}: mismo lugar")
            continue

        cost, path = dijkstra(adj, A, B)
        if not path:
            print(f"{A} -> {B}: no hay ruta")
            continue

        ok_any = True
        print(f"{A} -> {B}: {' -> '.join(path)} | {cost} min")

        for j in range(len(path) - 1):
            highlight.add((path[j], path[j + 1]))

    if not ok_any:
        print("No se pudo formar una ruta del día con los registros actuales.")
        return

    draw_day_route(places, edges, wmap, day, today, highlight)

if __name__ == "__main__":
    main()