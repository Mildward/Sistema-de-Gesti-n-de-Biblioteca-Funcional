"""
Modulo: libro.py
Descripcion: Define la estructura de datos inmutable Libro usando programacion funcional.
No hay clases con estado mutable. Se usan namedtuples y funciones puras.
"""

from collections import namedtuple
from typing import Optional
import uuid

# Estructura de datos inmutable
Libro = namedtuple("Libro", [
    "id",
    "titulo",
    "autor",
    "anio",
    "genero",
    "isbn",
    "disponible"
])


# Funcion pura: crea un nuevo libro (no muta nada)
def crear_libro(titulo: str, autor: str, anio: int, genero: str,
                isbn: str = "", disponible: bool = True) -> Libro:
    return Libro(
        id=str(uuid.uuid4())[:8],
        titulo=titulo.strip(),
        autor=autor.strip(),
        anio=int(anio),
        genero=genero.strip(),
        isbn=isbn.strip(),
        disponible=disponible
    )


# Funcion pura: devuelve nuevo libro con campo actualizado (no muta el original)
def actualizar_libro(libro: Libro, **campos) -> Libro:
    return libro._replace(**campos)


# Funcion pura: convierte libro a diccionario
def libro_a_dict(libro: Libro) -> dict:
    return {
        "id": libro.id,
        "titulo": libro.titulo,
        "autor": libro.autor,
        "anio": libro.anio,
        "genero": libro.genero,
        "isbn": libro.isbn,
        "disponible": libro.disponible
    }


# Funcion pura: reconstruye libro desde diccionario
def dict_a_libro(datos: dict) -> Libro:
    return Libro(
        id=datos.get("id", str(uuid.uuid4())[:8]),
        titulo=datos.get("titulo", ""),
        autor=datos.get("autor", ""),
        anio=int(datos.get("anio", 0)),
        genero=datos.get("genero", ""),
        isbn=datos.get("isbn", ""),
        disponible=datos.get("disponible", True)
    )


# Funcion pura: valida que el libro tiene datos minimos
def libro_valido(libro: Libro) -> bool:
    return bool(libro.titulo and libro.autor and libro.anio > 0)


# Funcion pura: representacion legible
def libro_a_str(libro: Libro) -> str:
    estado = "Disponible" if libro.disponible else "No disponible"
    return f"{libro.titulo} - {libro.autor} ({libro.anio}) [{libro.genero}] {estado}"
