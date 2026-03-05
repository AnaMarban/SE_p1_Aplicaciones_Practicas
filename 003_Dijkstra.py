# 003_Dijkstra.py
# Día de hoy -> actividades del día -> mejor ruta entre lugares consecutivos (Dijkstra explícito)

from __future__ import annotations
import json, os, random
import heapq
from typing import Dict, List, Tuple, Optional

JSON_FILE = "agenda.json"
DAYS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

def load_data() -> Dict:
    if not os.path.exists(JSON_FILE):
        raise FileNotFoundError(f"No existe {JSON_FILE}. Primero ejecuta 001_InsertionSort.py.")
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def day_norm(s: str) -> str:
    s = s.strip()
    if not s:
        return s
    return s[:1].upper() + s[1:].lower()

def build_graph(places: List[str], edges: Dict[str, Dict[str, int]], traffic_random: bool = True) -> Dict[str, List[Tuple[str, int]]]:
    """
    edges:
      "A|B": {"no": 25, "yes": 45}
    Si traffic_random=True, decide aleatoriamente si hay tráfico por cada arista.
    """
    adj = {p: [] for p in places}

    for k, times in edges.items():
        try:
            u, v = k.split("|")
        except ValueError:
            continue
        if u not in adj or v not in adj:
            continue

        use_traffic = random.choice([True, False]) if traffic_random else False
        w = int(times["yes"] if use_traffic else times["no"])

        adj[u].append((v, w))
        adj[v].append((u, w))

    return adj

# -------- Dijkstra explícito --------
def dijkstra(adj: Dict[str, List[Tuple[str, int]]], src: str, dst: str) -> Tuple[int, List[str]]:
    dist = {n: 10**9 for n in adj}
    prev: Dict[str, Optional[str]] = {n: None for n in adj}
    dist[src] = 0
    pq = [(0, src)]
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

    # reconstruir camino
    path = []
    cur = dst
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return dist[dst], path

def main():
    data = load_data()
    places: List[str] = data.get("places", [])
    edges: Dict[str, Dict[str, int]] = data.get("edges", {})
    acts: List[Dict[str, str]] = data.get("activities", [])

    day = day_norm(input("¿Qué día es hoy? (Ej. Jueves): "))
    if day not in DAYS:
        print("Día inválido.")
        return

    today = [a for a in acts if a.get("day") == day]
    if not today:
        print(f"\nNo hay actividades registradas para {day}.")
        return

    # IMPORTANTE: asumimos que ya vienen ordenadas (Insertion/QuickSort).
    # Si quieres asegurar orden aquí sin librerías, corre 002_QuickSort.py antes.
    print(f"\n📅 Actividades de {day}:")
    for a in today:
        print(f"  {a['time']:5} | {a['place']}")

    adj = build_graph(places, edges, traffic_random=True)

    print("\n🗺️ Rutas sugeridas (entre actividades consecutivas):")
    for i in range(len(today) - 1):
        A = today[i]["place"]
        B = today[i + 1]["place"]

        if A == B:
            print(f"  {A} -> {B}: (mismo lugar)")
            continue

        cost, path = dijkstra(adj, A, B)
        if not path:
            print(f"  {A} -> {B}: ❌ No hay ruta en el mapa")
        else:
            print(f"  {A} -> {B}: {' -> '.join(path)} | {cost} min")

    print("\n(Nota: el tráfico se simuló aleatoriamente en esta ejecución.)")

if __name__ == "__main__":
    main()