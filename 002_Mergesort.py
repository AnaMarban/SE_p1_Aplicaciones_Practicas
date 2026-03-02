"""Es un programa que implementa MergeSort para ordenar registros de un servidor (logs) 
según distintos criterios como fecha, severidad o tiempo de respuesta"""


from typing import List
from dataclasses import dataclass
from datetime import datetime, timedelta
import random


@dataclass
class LogEvent:
    # Estructura básica de un evento del servidor
    timestamp: str
    severidad: str
    usuario: str
    accion: str
    tiempo_ms: int


def _merge(left: List[LogEvent], right: List[LogEvent], key: str) -> List[LogEvent]:
    # Combina dos listas previamente ordenadas según la clave indicada
    i = 0
    j = 0
    resultado: List[LogEvent] = []

    severidad_orden = {"CRITICAL": 4, "ERROR": 3, "WARNING": 2, "INFO": 1}

    while i < len(left) and j < len(right):
        a = left[i]
        b = right[j]

        if key == "timestamp":
            if a.timestamp <= b.timestamp:
                resultado.append(a)
                i += 1
            else:
                resultado.append(b)
                j += 1

        elif key == "severidad":
            if severidad_orden[a.severidad] >= severidad_orden[b.severidad]:
                resultado.append(a)
                i += 1
            else:
                resultado.append(b)
                j += 1

        elif key == "tiempo_ms":
            if a.tiempo_ms >= b.tiempo_ms:
                resultado.append(a)
                i += 1
            else:
                resultado.append(b)
                j += 1
        else:
            raise ValueError("Clave inválida")

    # Agrega los elementos restantes
    resultado.extend(left[i:])
    resultado.extend(right[j:])
    return resultado


def merge_sort_logs(logs: List[LogEvent], key: str = "timestamp") -> List[LogEvent]:
    # Ordena la lista usando el esquema divide y vencerás
    claves_validas = {"timestamp", "severidad", "tiempo_ms"}
    if key not in claves_validas:
        raise ValueError("Clave inválida")

    if len(logs) <= 1:
        return list(logs)

    mid = len(logs) // 2

    left = merge_sort_logs(logs[:mid], key)
    right = merge_sort_logs(logs[mid:], key)

    return _merge(left, right, key)


def generar_logs_ejemplo() -> List[LogEvent]:
    # Genera datos simulados para probar el algoritmo
    severidades = ["INFO", "WARNING", "ERROR", "CRITICAL"]
    usuarios = ["usuario_123", "usuario_456", "admin", "bot_crawler", "usuario_789"]
    acciones = [
        "GET /api/products",
        "POST /login",
        "DELETE /cache",
        "GET /home",
        "PUT /user/profile",
        "GET /checkout",
        "ERROR database timeout",
    ]

    base_time = datetime(2026, 3, 1, 14, 0, 0)
    logs: List[LogEvent] = []

    for i in range(20):
        offset = random.randint(-500, 500)
        ts = base_time + timedelta(seconds=i * 5 + offset)

        logs.append(
            LogEvent(
                timestamp=ts.strftime("%Y-%m-%d %H:%M:%S"),
                severidad=random.choice(severidades),
                usuario=random.choice(usuarios),
                accion=random.choice(acciones),
                tiempo_ms=random.randint(10, 5000),
            )
        )

    return logs


def imprimir_encabezado(titulo: str, columnas: str) -> None:
    print("\n" + "=" * 100)
    print(titulo)
    print("=" * 100)
    print(columnas)
    print("-" * 100)


def main() -> None:
    logs = generar_logs_ejemplo()

    print("=" * 100)
    print("SERVIDOR WEB - PROCESAMIENTO DE LOGS")
    print("=" * 100)

    imprimir_encabezado(
        "Logs originales",
        f"{'Timestamp':19} | {'Severidad':8} | {'Usuario':15} | {'Tiempo':6} | {'Acción':30}"
    )

    for log in logs[:10]:
        print(f"{log.timestamp:19} | {log.severidad:8} | {log.usuario:15} | {log.tiempo_ms:6}ms | {log.accion:30}")

    logs_por_tiempo = merge_sort_logs(logs, key="timestamp")
    imprimir_encabezado(
        "Ordenados por timestamp",
        f"{'Timestamp':19} | {'Severidad':8} | {'Usuario':15} | {'Tiempo':6} | {'Acción':30}"
    )

    for log in logs_por_tiempo:
        print(f"{log.timestamp:19} | {log.severidad:8} | {log.usuario:15} | {log.tiempo_ms:6}ms | {log.accion:30}")

    logs_por_severidad = merge_sort_logs(logs, key="severidad")
    imprimir_encabezado(
        "Ordenados por severidad",
        f"{'Severidad':8} | {'Timestamp':19} | {'Usuario':15} | {'Tiempo':6} | {'Acción':30}"
    )

    for log in logs_por_severidad:
        print(f"{log.severidad:8} | {log.timestamp:19} | {log.usuario:15} | {log.tiempo_ms:6}ms | {log.accion:30}")

    logs_por_tiempo_resp = merge_sort_logs(logs, key="tiempo_ms")
    imprimir_encabezado(
        "Ordenados por tiempo de respuesta",
        f"{'Tiempo':6} | {'Timestamp':19} | {'Severidad':8} | {'Usuario':15} | {'Acción':30}"
    )

    for log in logs_por_tiempo_resp:
        print(f"{log.tiempo_ms:6}ms | {log.timestamp:19} | {log.severidad:8} | {log.usuario:15} | {log.accion:30}")


if __name__ == "__main__":
    main()