from modulos.conexion import ejecutar_query
from modulos.validadores import validar_isbn, validar_texto, validar_anio, validar_stock
from modulos.excepciones import LibroNoEncontradoError, StockAgotadoError

# ── CONSULTAS ─────────────────────────────────────────────
def obtener_todos() -> list:
    query = "SELECT * FROM libros WHERE activo = 1"
    return ejecutar_query(query)

def obtener_por_id(id_libro: int) -> dict:
    query  = "SELECT * FROM libros WHERE id_libro = %s AND activo = 1"
    result = ejecutar_query(query, (id_libro,), fetchone=True)
    if not result:
        raise LibroNoEncontradoError()
    return result

def obtener_por_isbn(isbn: str) -> dict:
    isbn   = validar_isbn(isbn)
    query  = "SELECT * FROM libros WHERE isbn = %s AND activo = 1"
    result = ejecutar_query(query, (isbn,), fetchone=True)
    if not result:
        raise LibroNoEncontradoError(isbn)
    return result

def buscar(texto: str) -> list:
    query = """
        SELECT * FROM libros
        WHERE activo = 1
        AND (titulo LIKE %s OR autor LIKE %s OR isbn LIKE %s)
    """
    patron = f"%{texto}%"
    return ejecutar_query(query, (patron, patron, patron))

# ── CRUD ──────────────────────────────────────────────────
def registrar(isbn, titulo, autor, editorial, anio_pub, num_paginas, stock) -> bool:
    isbn    = validar_isbn(isbn)
    titulo  = validar_texto(titulo,    "titulo",    200)
    autor   = validar_texto(autor,     "autor",     150)
    anio    = validar_anio(anio_pub)
    validar_stock(stock, stock)

    query = """
        INSERT INTO libros (isbn, titulo, autor, editorial, anio_pub, num_paginas, stock_total, stock_disp)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    ejecutar_query(query, (isbn, titulo, autor, editorial, anio, num_paginas, stock, stock))
    return True

def actualizar(id_libro, titulo, autor, editorial, anio_pub, num_paginas) -> bool:
    obtener_por_id(id_libro)
    titulo = validar_texto(titulo, "titulo", 200)
    autor  = validar_texto(autor,  "autor",  150)
    anio   = validar_anio(anio_pub)

    query = """
        UPDATE libros
        SET titulo = %s, autor = %s, editorial = %s,
            anio_pub = %s, num_paginas = %s
        WHERE id_libro = %s
    """
    ejecutar_query(query, (titulo, autor, editorial, anio, num_paginas, id_libro))
    return True

def eliminar(id_libro: int) -> bool:
    obtener_por_id(id_libro)
    query = "UPDATE libros SET activo = 0 WHERE id_libro = %s"
    ejecutar_query(query, (id_libro,))
    return True

# ── STOCK ─────────────────────────────────────────────────
def reducir_stock(id_libro: int) -> bool:
    libro = obtener_por_id(id_libro)
    if libro["stock_disp"] <= 0:
        raise StockAgotadoError(libro["titulo"])
    query = "UPDATE libros SET stock_disp = stock_disp - 1 WHERE id_libro = %s"
    ejecutar_query(query, (id_libro,))
    return True

def aumentar_stock(id_libro: int) -> bool:
    obtener_por_id(id_libro)
    query = "UPDATE libros SET stock_disp = stock_disp + 1 WHERE id_libro = %s"
    ejecutar_query(query, (id_libro,))
    return True