"""Este código implementa el algoritmo de Dijkstra para encontrar la ruta más corta entre dos puntos en un mapa representado como grafo.
Se crean ubicaciones y carreteras con distancias, y el algoritmo calcula cuál es el camino más corto entre un origen y un destino"""

import heapq
from typing import Dict, List, Tuple
from dataclasses import dataclass


@dataclass
class Ubicacion:
    # Nodo del grafo (punto en el mapa)
    nombre: str
    latitud: float
    longitud: float


class Mapa:

    def __init__(self):
        # Diccionario de ubicaciones
        self.ubicaciones: Dict[str, Ubicacion] = {}
        # Grafo: {origen: [(destino, distancia), ...]}
        self.carreteras: Dict[str, List[Tuple[str, float]]] = {}

    def agregar_ubicacion(self, nombre: str, lat: float, lon: float):
        self.ubicaciones[nombre] = Ubicacion(nombre, lat, lon)
        if nombre not in self.carreteras:
            self.carreteras[nombre] = []

    def agregar_carretera(self, desde: str, hacia: str, distancia: float, bidireccional: bool = True):
        self.carreteras[desde].append((hacia, distancia))
        if bidireccional:
            self.carreteras[hacia].append((desde, distancia))

    def dijkstra(self, origen: str, destino: str) -> Tuple[float, List[str]]:
        # Inicializar distancias
        distancias = {nodo: float('inf') for nodo in self.ubicaciones}
        distancias[origen] = 0

        anterior = {nodo: None for nodo in self.ubicaciones}

        # Cola de prioridad (min-heap)
        cola = [(0, origen)]
        visitados = set()

        while cola:
            distancia_actual, nodo_actual = heapq.heappop(cola)

            if nodo_actual in visitados:
                continue

            visitados.add(nodo_actual)

            if nodo_actual == destino:
                break

            for vecino, peso in self.carreteras.get(nodo_actual, []):
                nueva_distancia = distancia_actual + peso

                if nueva_distancia < distancias[vecino]:
                    distancias[vecino] = nueva_distancia
                    anterior[vecino] = nodo_actual
                    heapq.heappush(cola, (nueva_distancia, vecino))

        # Reconstrucción del camino
        camino = []
        actual = destino
        while actual is not None:
            camino.append(actual)
            actual = anterior[actual]

        camino.reverse()

        return distancias[destino], camino


def main():

    mapa = Mapa()

    ubicaciones = {
        "Casa": (28.5355, -81.3891),
        "Trabajo": (28.5421, -81.3774),
        "Centro Comercial": (28.5295, -81.3850),
        "Hospital": (28.5480, -81.3920),
        "Parque": (28.5290, -81.3750),
        "Restaurante": (28.5350, -81.3780),
        "Gasolinera": (28.5400, -81.3900),
    }

    for nombre, (lat, lon) in ubicaciones.items():
        mapa.agregar_ubicacion(nombre, lat, lon)

    carreteras = [
        ("Casa", "Gasolinera", 2.5),
        ("Gasolinera", "Hospital", 3.2),
        ("Gasolinera", "Trabajo", 5.1),
        ("Casa", "Centro Comercial", 4.0),
        ("Centro Comercial", "Parque", 2.8),
        ("Parque", "Restaurante", 3.5),
        ("Restaurante", "Trabajo", 1.9),
        ("Casa", "Restaurante", 3.2),
        ("Hospital", "Trabajo", 2.1),
        ("Parque", "Trabajo", 4.2),
    ]

    for desde, hacia, distancia in carreteras:
        mapa.agregar_carretera(desde, hacia, distancia)

    origen = "Casa"
    destino = "Trabajo"

    distancia_total, ruta = mapa.dijkstra(origen, destino)

    print("Origen:", origen)
    print("Destino:", destino)
    print("Distancia total:", f"{distancia_total:.1f} km")
    print("Ruta:", " -> ".join(ruta))


if __name__ == "__main__":
    main()