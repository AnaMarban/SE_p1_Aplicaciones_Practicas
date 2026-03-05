from __future__ import annotations
import json
import os
from dataclasses import dataclass
from typing import Dict, List, Tuple

import tkinter as tk
from tkinter import ttk, messagebox

JSON_FILE = "agenda.json"

DAYS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
TIME_OPTIONS = [f"{h:02d}:00" for h in range(5, 24)] + ["00:00"]

PLACES = ["Casa", "CETI", "Gym", "Trabajo", "Super"]

# Tiempos base (sin tráfico / con tráfico). Claves en formato "A|B" (orden alfabético).
DEFAULT_EDGES = {
    "Casa|CETI": {"no": 25, "yes": 45},
    "CETI|Super": {"no": 10, "yes": 15},
    "Casa|Super": {"no": 30, "yes": 50},
    "Casa|Trabajo": {"no": 30, "yes": 45},
    "CETI|Trabajo": {"no": 35, "yes": 50},
    "Super|Trabajo": {"no": 18, "yes": 35},

    "Casa|Gym": {"no": 12, "yes": 20},
    "CETI|Gym": {"no": 18, "yes": 30},
    "Trabajo|Gym": {"no": 15, "yes": 25},
    "Super|Gym": {"no": 10, "yes": 18},
}

@dataclass
class Activity:
    day: str
    time: str
    place: str
    activity: str

def day_index(d: str) -> int:
    return DAYS.index(d)

def time_to_minutes(t: str) -> int:
    hh, mm = t.split(":")
    return int(hh) * 60 + int(mm)

def activity_key(a: Activity) -> Tuple[int, int]:
    return (day_index(a.day), time_to_minutes(a.time))

def load_data() -> Dict:
    if not os.path.exists(JSON_FILE):
        return {"places": PLACES[:], "edges": dict(DEFAULT_EDGES), "activities": []}
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Asegura que existan llaves mínimas
    data.setdefault("places", PLACES[:])
    data.setdefault("edges", dict(DEFAULT_EDGES))
    data.setdefault("activities", [])
    return data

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
    def __init__(self, master: tk.Tk):
        super().__init__(master, padding=12)
        self.data = load_data()
        self.places = self.data["places"]

        self._build_ui()

    def _build_ui(self) -> None:
        ttk.Label(self, text="Registro semanal", font=("Segoe UI", 12, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 10)
        )

        self.day_var = tk.StringVar(value=DAYS[0])
        self.time_var = tk.StringVar(value="07:00")
        self.place_var = tk.StringVar(value=self.places[0] if self.places else "Casa")
        self.act_var = tk.StringVar(value="")

        ttk.Label(self, text="Día").grid(row=1, column=0, sticky="w")
        ttk.Combobox(self, textvariable=self.day_var, values=DAYS, state="readonly", width=20).grid(
            row=1, column=1, sticky="we", padx=6, pady=3
        )

        ttk.Label(self, text="Hora").grid(row=2, column=0, sticky="w")
        ttk.Combobox(self, textvariable=self.time_var, values=TIME_OPTIONS, state="readonly", width=20).grid(
            row=2, column=1, sticky="we", padx=6, pady=3
        )

        ttk.Label(self, text="Lugar").grid(row=3, column=0, sticky="w")
        ttk.Combobox(self, textvariable=self.place_var, values=self.places, state="readonly", width=20).grid(
            row=3, column=1, sticky="we", padx=6, pady=3
        )

        ttk.Label(self, text="Actividad").grid(row=4, column=0, sticky="w")
        ttk.Entry(self, textvariable=self.act_var, width=22).grid(
            row=4, column=1, sticky="we", padx=6, pady=3
        )

        ttk.Button(self, text="Agregar", command=self.add_activity).grid(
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

    def add_activity(self) -> None:
        act = self.act_var.get().strip()
        if not act:
            messagebox.showerror("Error", "La actividad es obligatoria.")
            return

        new_a = Activity(
            day=self.day_var.get(),
            time=self.time_var.get(),
            place=self.place_var.get(),
            activity=act,
        )

        current = [Activity(**x) for x in self.data["activities"]]
        insertion_insert(current, new_a)

        self.data["activities"] = [a.__dict__ for a in current]
        self.act_var.set("")
        self.status.set(f"Agregada. Total: {len(current)}")

    def save_and_exit(self) -> None:
        save_data(self.data)
        messagebox.showinfo("Listo", f"Guardado en {JSON_FILE}")
        self.winfo_toplevel().destroy()

def main() -> None:
    root = tk.Tk()
    root.title("001 - Insertion Sort")
    root.geometry("460x300")
    RegisterApp(root).pack(fill="both", expand=True)
    root.mainloop()

if __name__ == "__main__":
    main()