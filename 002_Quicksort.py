from __future__ import annotations
import json, os
from typing import Any, Callable, Dict, List, Tuple

JSON_FILE = "agenda.json"
DAYS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

def day_index(d: str) -> int:
    return DAYS.index(d)

def time_to_minutes(t: str) -> int:
    hh, mm = t.split(":")
    return int(hh) * 60 + int(mm)

def key_fn(item: Dict[str, str]) -> Tuple[int, int]:
    return (day_index(item["day"]), time_to_minutes(item["time"]))

def load_data() -> Dict:
    if not os.path.exists(JSON_FILE):
        raise FileNotFoundError("No existe agenda.json. Ejecuta 001_InsertionSort.py primero.")
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("activities", [])
    return data

def save_data(data: Dict) -> None:
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def partition(arr: List[Any], lo: int, hi: int, keyf: Callable[[Any], Any]) -> int:
    pivot = keyf(arr[hi])
    i = lo - 1
    for j in range(lo, hi):
        if keyf(arr[j]) <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[hi] = arr[hi], arr[i + 1]
    return i + 1

def quicksort(arr: List[Any], lo: int, hi: int, keyf: Callable[[Any], Any]) -> None:
    if lo >= hi:
        return
    p = partition(arr, lo, hi, keyf)
    quicksort(arr, lo, p - 1, keyf)
    quicksort(arr, p + 1, hi, keyf)

def main():
    data = load_data()
    acts: List[Dict[str, str]] = data.get("activities", [])

    if len(acts) <= 1:
        print("No hay suficientes registros para ordenar.")
        return

    quicksort(acts, 0, len(acts) - 1, key_fn)
    data["activities"] = acts
    save_data(data)

    for a in acts:
        print(f"{a['day']:10} {a['time']:5} | {a['place']}")

if __name__ == "__main__":
    main()