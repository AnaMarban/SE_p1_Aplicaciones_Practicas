# 004_Kruskal.py
# MST con Kruskal (explícito): red mínima de lugares usados (costo SIN tráfico)

from __future__ import annotations
import json, os
from typing import Dict, List, Tuple

JSON_FILE = "agenda.json"

def load_data() -> Dict:
    if not os.path.exists(JSON_FILE):
        raise FileNotFoundError(f"No existe {JSON_FILE}. Primero ejecuta 001_InsertionSort.py.")
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

# -------- Union-Find (DSU) --------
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

# -------- Kruskal explícito --------
def kruskal_mst(nodes: List[str], edges: Dict[str, Dict[str, int]]) -> Tuple[List[Tuple[str, str, int]], int]:
    """
    Construye MST usando el costo SIN tráfico ('no').
    edges: "A|B" -> {"no": x, "yes": y}
    """
    edgelist: List[Tuple[str, str, int]] = []
    for k, t in edges.items():
        try:
            u, v = k.split("|")
        except ValueError:
            continue
        if u in nodes and v in nodes:
            edgelist.append((u, v, int(t["no"])))

    # ordenar por peso (sin usar sort de librería NO es prohibido normalmente,
    # pero si quieres 100% “algoritmo puro”, podríamos usar QuickSort aquí también.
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

def main():
    data = load_data()
    edges: Dict[str, Dict[str, int]] = data.get("edges", {})
    acts: List[Dict[str, str]] = data.get("activities", [])

    used_places = sorted({a.get("place") for a in acts if a.get("place")})
    if len(used_places) < 2:
        print("Necesitas al menos 2 lugares usados en actividades para calcular MST.")
        return

    mst, total = kruskal_mst(used_places, edges)

    if len(mst) != len(used_places) - 1:
        print("❌ No se pudo conectar todo (grafo incompleto).")
        print("Lugares usados:", used_places)
        print("Tip: asegúrate que existan edges para conectar esos lugares en agenda.json")
        return

    print("🌐 Red mínima (MST) con Kruskal (sin tráfico):\n")
    for u, v, w in mst:
        print(f"  {u} -- {v} | {w} min")
    print(f"\nCosto total mínimo: {total} min")

if __name__ == "__main__":
    main()