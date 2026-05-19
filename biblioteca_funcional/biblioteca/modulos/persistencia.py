"""
Modulo: persistencia.py
Descripcion: Funciones de entrada/salida para persistencia de datos en JSON.
Las funciones de IO son el unico lugar con efectos secundarios aceptados.
Todo lo demas en el sistema es puro.
"""

import json
import os
import csv
from typing import Tuple, List
from modulos.libro import Libro, libro_a_dict, dict_a_libro

RUTA_DEFAULT = os.path.join(os.path.dirname(__file__), "..", "datos", "biblioteca.json")


# Funcion IO: lee coleccion desde archivo JSON
def cargar_coleccion(ruta: str = RUTA_DEFAULT) -> Tuple[Libro, ...]:
    if not os.path.exists(ruta):
        return tuple()
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            datos = json.load(f)
        return tuple(dict_a_libro(d) for d in datos)
    except (json.JSONDecodeError, KeyError, TypeError):
        return tuple()


# Funcion IO: guarda coleccion en archivo JSON
def guardar_coleccion(coleccion: Tuple[Libro, ...],
                      ruta: str = RUTA_DEFAULT) -> bool:
    try:
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump([libro_a_dict(l) for l in coleccion], f,
                      ensure_ascii=False, indent=2)
        return True
    except (OSError, IOError):
        return False


# Funcion IO: exporta a JSON en ruta especificada
def exportar_json(coleccion: Tuple[Libro, ...], ruta: str) -> bool:
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump([libro_a_dict(l) for l in coleccion], f,
                      ensure_ascii=False, indent=2)
        return True
    except (OSError, IOError):
        return False


# Funcion IO: exporta a CSV
def exportar_csv(coleccion: Tuple[Libro, ...], ruta: str) -> bool:
    if not coleccion:
        return False
    try:
        campos = ["id", "titulo", "autor", "anio", "genero", "isbn", "disponible"]
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            escritor = csv.DictWriter(f, fieldnames=campos)
            escritor.writeheader()
            for libro in coleccion:
                escritor.writerow(libro_a_dict(libro))
        return True
    except (OSError, IOError):
        return False


# Funcion pura: genera texto de reporte
def generar_reporte_texto(coleccion: Tuple[Libro, ...], estadisticas: dict) -> str:
    lineas = [
        "REPORTE DE LA BIBLIOTECA",
        "=" * 40,
        f"Total de libros: {estadisticas.get('total', 0)}",
        f"Disponibles: {estadisticas.get('disponibles', 0)}",
        f"No disponibles: {estadisticas.get('no_disponibles', 0)}",
        f"Generos distintos: {estadisticas.get('generos', 0)}",
        f"Anio mas antiguo: {estadisticas.get('anio_min', 0)}",
        f"Anio mas reciente: {estadisticas.get('anio_max', 0)}",
        "",
        "LISTADO COMPLETO",
        "-" * 40,
    ]
    for i, libro in enumerate(coleccion, 1):
        estado = "SI" if libro.disponible else "NO"
        lineas.append(
            f"{i:3}. {libro.titulo[:30]:<30} | {libro.autor[:20]:<20} | "
            f"{libro.anio} | {libro.genero[:12]:<12} | Disp: {estado}"
        )
    return "\n".join(lineas)
