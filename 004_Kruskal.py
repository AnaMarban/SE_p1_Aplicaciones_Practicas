from __future__ import annotations
import json, os, math
from typing import Dict, List, Tuple, Set

JSON_FILE = "agenda.json"

def load_data() -> Dict:
    if not os.path.exists(JSON_FILE):
        raise FileNotFoundError("No existe agenda.json. Ejecuta 001_InsertionSort.py primero.")
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("places", [])
    data.setdefault("edges", {})
    data.setdefault("activities", [])
    return data

class DSU:
    def __init__(self, items: List[str]):
        self.parent = {x: x for x in items}
        self.rank = {x: 0 for x in items}

    def find(self, x: str) -> str:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: str, b: str) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True

def kruskal_mst(nodes: List[str], edges: Dict[str, Dict[str, int]]) -> Tuple[List[Tuple[str, str, int]], int]:
    edgelist: List[Tuple[str, str, int]] = []
    for k, t in edges.items():
        u, v = k.split("|")
        if u in nodes and v in nodes:
            edgelist.append((u, v, int(t["no"])))  # sin tráfico

    edgelist.sort(key=lambda x: x[2])

    dsu = DSU(nodes)
    mst: List[Tuple[str, str, int]] = []
    total = 0

    for u, v, w in edgelist:
        if dsu.union(u, v):
            mst.append((u, v, w))
            total += w
            if len(mst) == len(nodes) - 1:
                break

    return mst, total

def fixed_positions(places: List[str]) -> Dict[str, Tuple[float, float]]:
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

    x0, y0 = 2.8, 1.0
    for i, p in enumerate(sorted(remaining)):
        pos[p] = (x0, y0 - 0.5 * i)

    return pos

def show_mst_plot(places: List[str], mst: List[Tuple[str, str, int]]) -> None:
    try:
        import matplotlib.pyplot as plt
    except Exception:
        print("No se pudo mostrar imagen: falta matplotlib. Instala con: python -m pip install matplotlib")
        return

    pos = fixed_positions(places)

    fig = plt.figure(figsize=(10, 6))
    ax = fig.add_subplot(111)
    ax.set_title("Kruskal")
    ax.axis("off")

    mst_edges: Set[Tuple[str, str]] = set((u, v) for u, v, _ in mst)

    # MST en gris oscuro
    for u, v, w in mst:
        if u not in pos or v not in pos:
            continue
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        ax.plot([x1, x2], [y1, y2], linewidth=3.0, color="0.35", zorder=2)
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        ax.text(mx, my, str(w), fontsize=9, ha="center", va="center", color="0.15", zorder=3)

    # Nodos
    xs = [pos[p][0] for p in places if p in pos]
    ys = [pos[p][1] for p in places if p in pos]
    ax.scatter(xs, ys, s=900, zorder=4)

    for p, (x, y) in pos.items():
        ax.text(x, y, p, ha="center", va="center", fontsize=10, zorder=5)

    plt.tight_layout()
    plt.show()
    plt.close(fig)

def main():
    data = load_data()
    edges: Dict[str, Dict[str, int]] = data.get("edges", {})
    acts: List[Dict[str, str]] = data.get("activities", [])
    places_all: List[str] = data.get("places", [])

    used_places = sorted({a.get("place") for a in acts if a.get("place")})
    if len(used_places) < 2:
        print("No hay suficientes lugares usados para construir el MST.")
        return

    mst, total = kruskal_mst(used_places, edges)
    if len(mst) != len(used_places) - 1:
        print("No se pudo conectar todo (grafo incompleto).")
        print("Lugares usados:", used_places)
        return

    print("MST (Kruskal, sin tráfico):")
    for u, v, w in mst:
        print(f"{u} -- {v} | {w} min")
    print(f"Costo total: {total} min")

    # Si quieres ver la imagen, descomenta:
    show_mst_plot(places_all, mst)

if __name__ == "__main__":
    main()