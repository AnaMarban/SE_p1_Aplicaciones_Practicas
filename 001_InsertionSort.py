from __future__ import annotations
import json, os
from dataclasses import dataclass
from typing import Dict, List, Tuple

import tkinter as tk
from tkinter import ttk, messagebox

JSON_FILE = "agenda.json"

DAYS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
TIME_OPTIONS = [f"{h:02d}:00" for h in range(5, 24)] + ["00:00"]

DEFAULT_PLACES = ["Casa", "CETI", "Gym", "Trabajo", "Super"]

# Clave "A|B" con A y B en orden alfabético
DEFAULT_EDGES = {
    "Casa|CETI": {"no": 25, "yes": 45},
    "CETI|Super": {"no": 10, "yes": 15},
    "Casa|Super": {"no": 30, "yes": 50},
    "Casa|Trabajo": {"no": 30, "yes": 45},
    "CETI|Trabajo": {"no": 35, "yes": 50},
    "Super|Trabajo": {"no": 18, "yes": 35},

    # Gym (ajusta tiempos si quieres)
    "Casa|Gym": {"no": 12, "yes": 20},
    "CETI|Gym": {"no": 18, "yes": 30},
    "Trabajo|Gym": {"no": 15, "yes": 25},
    "Gym|Super": {"no": 10, "yes": 18},
}

@dataclass
class Activity:
    day: str
    time: str
    place: str

def day_index(d: str) -> int:
    return DAYS.index(d)

def time_to_minutes(t: str) -> int:
    hh, mm = t.split(":")
    return int(hh) * 60 + int(mm)

def activity_key(a: Activity) -> Tuple[int, int]:
    return (day_index(a.day), time_to_minutes(a.time))

def merge_defaults(data: Dict) -> Dict:
    data.setdefault("places", [])
    data.setdefault("edges", {})
    data.setdefault("activities", [])

    # Asegurar lugares base
    for p in DEFAULT_PLACES:
        if p not in data["places"]:
            data["places"].append(p)

    # Asegurar edges base (sin borrar los que ya existan)
    for k, v in DEFAULT_EDGES.items():
        if k not in data["edges"]:
            data["edges"][k] = v

    # Limpieza por compatibilidad (si antes tenía "activity")
    cleaned = []
    for item in data.get("activities", []):
        if isinstance(item, dict):
            cleaned.append({
                "day": item.get("day", ""),
                "time": item.get("time", ""),
                "place": item.get("place", ""),
            })
    data["activities"] = cleaned
    return data

def load_data() -> Dict:
    if not os.path.exists(JSON_FILE):
        return merge_defaults({"places": [], "edges": {}, "activities": []})

    with open(JSON_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    return merge_defaults(data)

def save_data(data: Dict) -> None:
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def insertion_insert(sorted_list: List[Activity], new_item: Activity) -> None:
    i = len(sorted_list) - 1
    sorted_list.append(new_item)
    while i >= 0 and activity_key(sorted_list[i]) > activity_key(new_item):
        sorted_list[i + 1] = sorted_list[i]
        i -= 1
    sorted_list[i + 1] = new_item

class RegisterApp(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=12)
        self.data = load_data()
        self.places = self.data["places"]
        self._build_ui()

    def _build_ui(self):
        ttk.Label(self, text="Registro semanal (Insertion Sort)", font=("Segoe UI", 12, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 10)
        )

        self.day_var = tk.StringVar(value=DAYS[0])
        self.time_var = tk.StringVar(value="07:00")
        self.place_var = tk.StringVar(value=self.places[0] if self.places else "Casa")

        ttk.Label(self, text="Día").grid(row=1, column=0, sticky="w")
        ttk.Combobox(self, textvariable=self.day_var, values=DAYS, state="readonly", width=18).grid(
            row=1, column=1, sticky="we", padx=6, pady=3
        )

        ttk.Label(self, text="Hora").grid(row=2, column=0, sticky="w")
        ttk.Combobox(self, textvariable=self.time_var, values=TIME_OPTIONS, state="readonly", width=18).grid(
            row=2, column=1, sticky="we", padx=6, pady=3
        )

        ttk.Label(self, text="Lugar").grid(row=3, column=0, sticky="w")
        self.place_cb = ttk.Combobox(self, textvariable=self.place_var, values=self.places, state="readonly", width=18)
        self.place_cb.grid(row=3, column=1, sticky="we", padx=6, pady=3)

        ttk.Button(self, text="Agregar (Insertion Sort)", command=self.add_activity).grid(
            row=5, column=0, columnspan=2, sticky="we", pady=(10, 4)
        )
        ttk.Button(self, text="Guardar y salir", command=self.save_and_exit).grid(
            row=6, column=0, columnspan=2, sticky="we"
        )

        self.status = tk.StringVar(value=f"Archivo: {JSON_FILE}")
        ttk.Label(self, textvariable=self.status, foreground="#444").grid(
            row=7, column=0, columnspan=2, sticky="w", pady=(10, 0)
        )

        self.columnconfigure(1, weight=1)

    def add_activity(self):
        place = self.place_var.get()

        new_a = Activity(
            day=self.day_var.get(),
            time=self.time_var.get(),
            place=place,
        )

        current = [Activity(**x) for x in self.data["activities"]]
        insertion_insert(current, new_a)

        self.data["activities"] = [a.__dict__ for a in current]
        self.status.set(f"Agregada con Insertion Sort. Total: {len(current)}")

    def save_and_exit(self):
        save_data(self.data)
        messagebox.showinfo("Listo", f"Guardado en {JSON_FILE}")
        self.winfo_toplevel().destroy()

def main():
    root = tk.Tk()
    root.title("Registro semanal")
    root.geometry("420x280")
    RegisterApp(root).pack(fill="both", expand=True)
    root.mainloop()

if __name__ == "__main__":
    main()