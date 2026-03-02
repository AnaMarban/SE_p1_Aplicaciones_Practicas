"""Este código implementa el algoritmo de Kruskal para conectar varios nodos (ciudades) con el menor costo total posible.
Se modelan conexiones con distintos costos y el algoritmo selecciona solo las necesarias 
para que todas las ciudades queden conectadas sin formar ciclos"""

from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class Cable:
    # Conexión posible entre dos ciudades
    ciudad1: str
    ciudad2: str
    costo_miles_usd: float
    distancia_km: float


class UnionFind:
    # Estructura para controlar qué ciudades ya están conectadas

    def __init__(self, elementos: List[str]):
        self.parent = {e: e for e in elementos}
        self.rank = {e: 0 for e in elementos}

    def find(self, x: str) -> str:
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x: str, y: str) -> bool:
        raiz_x = self.find(x)
        raiz_y = self.find(y)

        # Si tienen la misma raíz, ya estaban conectadas
        if raiz_x == raiz_y:
            return False

        # Unión por rango
        if self.rank[raiz_x] < self.rank[raiz_y]:
            self.parent[raiz_x] = raiz_y
        elif self.rank[raiz_x] > self.rank[raiz_y]:
            self.parent[raiz_y] = raiz_x
        else:
            self.parent[raiz_y] = raiz_x
            self.rank[raiz_x] += 1

        return True


def kruskal_red(ciudades: List[str], cables_posibles: List[Cable]) -> Tuple[List[Cable], float]:
    # Ordenar por costo (estrategia greedy)
    cables_ordenados = sorted(cables_posibles, key=lambda c: c.costo_miles_usd)

    uf = UnionFind(ciudades)

    seleccionados = []
    costo_total = 0

    for cable in cables_ordenados:
        if uf.union(cable.ciudad1, cable.ciudad2):
            seleccionados.append(cable)
            costo_total += cable.costo_miles_usd

            # Cuando ya tenemos n-1 conexiones, está completo
            if len(seleccionados) == len(ciudades) - 1:
                break

    return seleccionados, costo_total / 1000  # en millones


def main():

    ciudades = [
        "Madrid",
        "Barcelona",
        "Valencia",
        "Bilbao",
        "Sevilla",
        "Málaga",
        "Zaragoza",
    ]

    cables_posibles = [
        Cable("Madrid", "Barcelona", 850, 620),
        Cable("Madrid", "Valencia", 520, 380),
        Cable("Madrid", "Bilbao", 620, 450),
        Cable("Barcelona", "Valencia", 450, 330),
        Cable("Valencia", "Málaga", 680, 500),
        Cable("Bilbao", "Zaragoza", 340, 250),
        Cable("Madrid", "Zaragoza", 380, 280),
        Cable("Madrid", "Sevilla", 720, 530),
        Cable("Sevilla", "Málaga", 280, 210),
        Cable("Barcelona", "Bilbao", 820, 600),
        Cable("Zaragoza", "Valencia", 320, 240),
        Cable("Sevilla", "Valencia", 650, 480),
    ]

    seleccionados, costo_total = kruskal_red(ciudades, cables_posibles)

    print("Cables seleccionados:")
    distancia_total = 0

    for i, cable in enumerate(seleccionados, 1):
        print(f"{i}. {cable.ciudad1} - {cable.ciudad2} | ${cable.costo_miles_usd}K | {cable.distancia_km} km")
        distancia_total += cable.distancia_km

    print("\nResumen:")
    print("Total de conexiones:", len(seleccionados))
    print("Costo total:", f"${costo_total:.2f} millones USD")
    print("Distancia total:", f"{distancia_total} km")


if __name__ == "__main__":
    main()