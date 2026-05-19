"""
Modulo: biblioteca.py
Descripcion: Nucleo funcional del sistema. Gestiona el estado de la coleccion
mediante funciones puras. El estado es una tupla inmutable de libros.
Cada operacion devuelve una nueva tupla sin mutar la anterior.
"""

from typing import Tuple, Optional, Callable
from functools import reduce
from modulos.libro import Libro, crear_libro, actualizar_libro, libro_valido
from modulos.filtros import (
    aplicar_filtro, por_busqueda_general, por_disponible,
    estadisticas, ordenar_por, valores_unicos
)
from modulos.persistencia import cargar_coleccion, guardar_coleccion

ColeccionLibros = Tuple[Libro, ...]


# Funcion pura: agrega un libro a la coleccion (devuelve nueva tupla)
def agregar_libro(coleccion: ColeccionLibros, libro: Libro) -> ColeccionLibros:
    if not libro_valido(libro):
        return coleccion
    return coleccion + (libro,)


# Funcion pura: elimina libro por id (devuelve nueva tupla)
def eliminar_libro(coleccion: ColeccionLibros, libro_id: str) -> ColeccionLibros:
    return tuple(l for l in coleccion if l.id != libro_id)


# Funcion pura: actualiza libro por id (devuelve nueva tupla)
def modificar_libro(coleccion: ColeccionLibros, libro_id: str,
                    **campos) -> ColeccionLibros:
    return tuple(
        actualizar_libro(l, **campos) if l.id == libro_id else l
        for l in coleccion
    )


# Funcion pura: busca libros por termino general
def buscar(coleccion: ColeccionLibros, termino: str) -> ColeccionLibros:
    if not termino.strip():
        return coleccion
    return aplicar_filtro(coleccion, por_busqueda_general(termino))


# Funcion pura: obtiene un libro por id
def obtener_por_id(coleccion: ColeccionLibros,
                   libro_id: str) -> Optional[Libro]:
    return next((l for l in coleccion if l.id == libro_id), None)


# Funcion pura: aplica una funcion a cada libro (map funcional)
def mapear(coleccion: ColeccionLibros,
           fn: Callable[[Libro], Libro]) -> ColeccionLibros:
    return tuple(map(fn, coleccion))


# Funcion pura: reduce la coleccion a un valor acumulado
def reducir(coleccion: ColeccionLibros,
            fn: Callable, valor_inicial):
    return reduce(fn, coleccion, valor_inicial)


# Funcion pura: filtra la coleccion con una funcion predicado
def filtrar(coleccion: ColeccionLibros,
            predicado: Callable[[Libro], bool]) -> ColeccionLibros:
    return tuple(filter(predicado, coleccion))


# Funcion IO: carga el estado inicial desde el archivo
def inicializar() -> ColeccionLibros:
    return cargar_coleccion()


# Funcion IO: persiste el estado actual
def persistir(coleccion: ColeccionLibros) -> bool:
    return guardar_coleccion(coleccion)


# Datos de ejemplo para poblar la biblioteca inicialmente
LIBROS_DEMO = [
    ("Cien anos de soledad", "Gabriel Garcia Marquez", 1967, "Novela"),
    ("El Senor de los Anillos", "J.R.R. Tolkien", 1954, "Fantasia"),
    ("1984", "George Orwell", 1949, "Distopia"),
    ("Don Quijote de la Mancha", "Miguel de Cervantes", 1605, "Clasico"),
    ("Sapiens", "Yuval Noah Harari", 2011, "Historia"),
    ("El Principito", "Antoine de Saint-Exupery", 1943, "Novela"),
    ("Crimen y Castigo", "Fiodor Dostoievski", 1866, "Clasico"),
    ("Dune", "Frank Herbert", 1965, "Ciencia Ficcion"),
    ("Fahrenheit 451", "Ray Bradbury", 1953, "Distopia"),
    ("El codigo Da Vinci", "Dan Brown", 2003, "Thriller"),
    ("Fundacion", "Isaac Asimov", 1951, "Ciencia Ficcion"),
    ("La metamorfosis", "Franz Kafka", 1915, "Clasico"),
]


def crear_datos_demo() -> ColeccionLibros:
    libros = [
        crear_libro(titulo, autor, anio, genero,
                    disponible=(i % 4 != 0))
        for i, (titulo, autor, anio, genero) in enumerate(LIBROS_DEMO)
    ]
    return tuple(libros)
