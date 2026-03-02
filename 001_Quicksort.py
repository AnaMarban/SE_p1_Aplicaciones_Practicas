"""Este código implementa el algoritmo de QuickSort para ordenar una lista de productos 
según distintos criterios como precio, rating o stock."""

from dataclasses import dataclass
from typing import List


@dataclass
class Producto:
    # Datos básicos del producto
    id: int
    nombre: str
    precio: float
    rating: float
    stock: int


def partition(productos: List[Producto], lo: int, hi: int, key: str) -> int:
    # Tomo el último como pivote (lo más sencillo)
    pivote = getattr(productos[hi], key)

    i = lo - 1  # índice para acomodar los menores

    for j in range(lo, hi):
        # Si es menor o igual al pivote lo paso a la izquierda
        if getattr(productos[j], key) <= pivote:
            i += 1
            productos[i], productos[j] = productos[j], productos[i]

    # Coloco el pivote en su lugar final
    productos[i + 1], productos[hi] = productos[hi], productos[i + 1]

    return i + 1


def quicksort(productos: List[Producto], lo: int, hi: int, key: str) -> None:
    # Caso base: si ya no hay nada que dividir, regreso
    if lo >= hi:
        return

    # Parto la lista
    p = partition(productos, lo, hi, key)

    # Ordeno lado izquierdo
    quicksort(productos, lo, p - 1, key)

    # Ordeno lado derecho
    quicksort(productos, p + 1, hi, key)


def ordenar_productos(productos: List[Producto], key: str = "precio", reverse: bool = False) -> List[Producto]:
    # Solo permito ciertas claves
    claves_validas = {"precio", "rating", "stock"}
    if key not in claves_validas:
        raise ValueError("Clave inválida")

    # Si está vacía o tiene uno, no hago nada
    if len(productos) <= 1:
        return productos

    # Llamo al quicksort principal
    quicksort(productos, 0, len(productos) - 1, key)

    # para la lista de mayor a menor
    if reverse:
        productos.reverse()

    return productos


def imprimir(productos: List[Producto]) -> None:
    for p in productos:
        print(f"{p.nombre:25} | Precio: ${p.precio:7.2f} | Rating: {p.rating} | Stock: {p.stock}")


def main():

    # Productos de prueba
    productos = [
        Producto(1, "Laptop HP", 599.99, 4.5, 15),
        Producto(2, "Mouse Logitech", 29.99, 4.8, 150),
        Producto(3, "Teclado Mecánico", 89.99, 4.7, 45),
        Producto(4, "Monitor 27\"", 349.99, 4.6, 8),
        Producto(5, "USB-C Cable", 9.99, 4.3, 500),
        Producto(6, "SSD 1TB", 119.99, 4.9, 32),
        Producto(7, "Auriculares Bluetooth", 79.99, 4.4, 78),
    ]

    print("Original:")
    imprimir(productos)

    copia1 = list(productos)
    ordenar_productos(copia1, key="precio")
    print("\nPor precio (menor a mayor):")
    imprimir(copia1)

    copia2 = list(productos)
    ordenar_productos(copia2, key="precio", reverse=True)
    print("\nPor precio (mayor a menor):")
    imprimir(copia2)

    copia3 = list(productos)
    ordenar_productos(copia3, key="rating", reverse=True)
    print("\nPor rating (mejor primero):")
    imprimir(copia3)

    copia4 = list(productos)
    ordenar_productos(copia4, key="stock", reverse=True)
    print("\nPor stock (más inventario primero):")
    imprimir(copia4)


if __name__ == "__main__":
    main()