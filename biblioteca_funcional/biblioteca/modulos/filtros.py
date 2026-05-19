"""
Modulo: filtros.py
Descripcion: Funciones puras de filtrado y composicion.
Aplica el paradigma funcional: composicion de funciones, funciones de orden superior,
sin efectos secundarios.
"""

from typing import Callable, Tuple, List
from functools import reduce
from modulos.libro import Libro


# Tipo alias para claridad
ColeccionLibros = Tuple[Libro, ...]
PredicadoLibro = Callable[[Libro], bool]


# Funciones puras de predicado (devuelven True/False para cada libro)

def por_titulo(termino: str) -> PredicadoLibro:
    termino_lower = termino.lower().strip()
    return lambda libro: termino_lower in libro.titulo.lower()


def por_autor(termino: str) -> PredicadoLibro:
    termino_lower = termino.lower().strip()
    return lambda libro: termino_lower in libro.autor.lower()


def por_genero(genero: str) -> PredicadoLibro:
    genero_lower = genero.lower().strip()
    return lambda libro: libro.genero.lower() == genero_lower


def por_anio(anio: int) -> PredicadoLibro:
    return lambda libro: libro.anio == anio


def por_anio_rango(desde: int, hasta: int) -> PredicadoLibro:
    return lambda libro: desde <= libro.anio <= hasta


def por_disponible() -> PredicadoLibro:
    return lambda libro: libro.disponible is True


def por_no_disponible() -> PredicadoLibro:
    return lambda libro: libro.disponible is False


def por_busqueda_general(termino: str) -> PredicadoLibro:
    t = termino.lower().strip()
    return lambda libro: (
        t in libro.titulo.lower() or
        t in libro.autor.lower() or
        t in libro.genero.lower() or
        t in str(libro.anio)
    )


# Funcion de orden superior: compone multiples predicados con AND logico
def componer_filtros(*predicados: PredicadoLibro) -> PredicadoLibro:
    if not predicados:
        return lambda _: True
    return lambda libro: all(p(libro) for p in predicados)


# Funcion pura: aplica un predicado a la coleccion
def aplicar_filtro(coleccion: ColeccionLibros,
                   predicado: PredicadoLibro) -> ColeccionLibros:
    return tuple(filter(predicado, coleccion))


# Funcion pura: aplica multiples filtros encadenados
def aplicar_filtros(coleccion: ColeccionLibros,
                    *predicados: PredicadoLibro) -> ColeccionLibros:
    predicado_compuesto = componer_filtros(*predicados)
    return aplicar_filtro(coleccion, predicado_compuesto)


# Funciones de ordenamiento (puras, devuelven nueva tupla)

def ordenar_por(coleccion: ColeccionLibros, campo: str,
                ascendente: bool = True) -> ColeccionLibros:
    campos_validos = {"titulo", "autor", "anio", "genero"}
    if campo not in campos_validos:
        return coleccion
    return tuple(sorted(coleccion, key=lambda l: getattr(l, campo),
                         reverse=not ascendente))


# Funcion pura: paginacion
def paginar(coleccion: ColeccionLibros, por_pagina: int,
            pagina: int) -> ColeccionLibros:
    inicio = (pagina - 1) * por_pagina
    fin = inicio + por_pagina
    return coleccion[inicio:fin]


# Funcion de reduccion: obtiene valores unicos de un campo
def valores_unicos(coleccion: ColeccionLibros, campo: str) -> Tuple[str, ...]:
    return tuple(sorted(set(
        str(getattr(l, campo)) for l in coleccion
    )))


# Funcion de reduccion: cuenta por categoria
def contar_por_campo(coleccion: ColeccionLibros, campo: str) -> dict:
    return reduce(
        lambda acc, libro: {
            **acc,
            str(getattr(libro, campo)): acc.get(str(getattr(libro, campo)), 0) + 1
        },
        coleccion,
        {}
    )


# Estadisticas usando reduce (sin loops imperativos)
def estadisticas(coleccion: ColeccionLibros) -> dict:
    if not coleccion:
        return {"total": 0, "disponibles": 0, "no_disponibles": 0,
                "anio_min": 0, "anio_max": 0, "generos": 0}

    disponibles = len(tuple(filter(por_disponible(), coleccion)))

    return {
        "total": len(coleccion),
        "disponibles": disponibles,
        "no_disponibles": len(coleccion) - disponibles,
        "anio_min": min(l.anio for l in coleccion),
        "anio_max": max(l.anio for l in coleccion),
        "generos": len(set(l.genero for l in coleccion))
    }
