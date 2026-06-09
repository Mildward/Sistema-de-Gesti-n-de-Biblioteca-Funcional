from datetime import date, timedelta
from modulos.conexion import ejecutar_query
from modulos.excepciones import PrestamoActivoError, MultaPendienteError
from modulos import libros
from modulos import usuarios

# ── CONFIGURACIÓN ─────────────────────────────────────────
DIAS_PRESTAMO = 14
MONTO_POR_DIA = 0.50

# ── CONSULTAS ─────────────────────────────────────────────
def obtener_todos() -> list:
    query = """
        SELECT p.*, u.nombres, u.apellidos, u.dni,
               l.titulo, l.isbn
        FROM prestamos p
        JOIN usuarios u ON p.id_usuario = u.id_usuario
        JOIN libros   l ON p.id_libro   = l.id_libro
        ORDER BY p.fecha_prestamo DESC
    """
    return ejecutar_query(query)

def obtener_por_id(id_prestamo: int) -> dict:
    query = """
        SELECT p.*, u.nombres, u.apellidos, u.dni,
               l.titulo, l.isbn
        FROM prestamos p
        JOIN usuarios u ON p.id_usuario = u.id_usuario
        JOIN libros   l ON p.id_libro   = l.id_libro
        WHERE p.id_prestamo = %s
    """
    return ejecutar_query(query, (id_prestamo,), fetchone=True)

def obtener_activos() -> list:
    query = """
        SELECT p.*, u.nombres, u.apellidos, l.titulo
        FROM prestamos p
        JOIN usuarios u ON p.id_usuario = u.id_usuario
        JOIN libros   l ON p.id_libro   = l.id_libro
        WHERE p.estado = 'activo'
        ORDER BY p.fecha_limite ASC
    """
    return ejecutar_query(query)

def obtener_por_usuario(id_usuario: int) -> list:
    query = """
        SELECT p.*, l.titulo, l.isbn
        FROM prestamos p
        JOIN libros l ON p.id_libro = l.id_libro
        WHERE p.id_usuario = %s
        ORDER BY p.fecha_prestamo DESC
    """
    return ejecutar_query(query, (id_usuario,))

# ── LÓGICA PRINCIPAL ──────────────────────────────────────
def registrar(id_usuario: int, id_libro: int) -> bool:
    usuarios.obtener_por_id(id_usuario)
    libros.obtener_por_id(id_libro)

    if usuarios.tiene_multas_pendientes(id_usuario):
        raise MultaPendienteError()

    prestamo_activo = ejecutar_query("""
        SELECT id_prestamo FROM prestamos
        WHERE id_usuario = %s AND id_libro = %s AND estado = 'activo'
    """, (id_usuario, id_libro), fetchone=True)

    if prestamo_activo:
        raise PrestamoActivoError()

    libros.reducir_stock(id_libro)

    fecha_limite = date.today() + timedelta(days=DIAS_PRESTAMO)
    query = """
        INSERT INTO prestamos (id_usuario, id_libro, fecha_limite)
        VALUES (%s, %s, %s)
    """
    ejecutar_query(query, (id_usuario, id_libro, fecha_limite))
    return True

def devolver(id_prestamo: int) -> bool:
    prestamo = obtener_por_id(id_prestamo)

    if prestamo["estado"] == "devuelto":
        raise Exception("Este préstamo ya fue devuelto.")

    libros.aumentar_stock(prestamo["id_libro"])

    query = """
        UPDATE prestamos
        SET estado = 'devuelto', fecha_devol = NOW()
        WHERE id_prestamo = %s
    """
    ejecutar_query(query, (id_prestamo,))
    return True

def actualizar_vencidos() -> int:
    query = """
        UPDATE prestamos
        SET estado = 'vencido'
        WHERE estado = 'activo'
        AND fecha_limite < CURDATE()
    """
    ejecutar_query(query)

    vencidos = ejecutar_query("""
        SELECT id_prestamo, id_usuario FROM prestamos
        WHERE estado = 'vencido'
        AND id_prestamo NOT IN (SELECT id_prestamo FROM multas)
    """)

    for p in vencidos:
        dias  = (date.today() - p["fecha_limite"]).days if "fecha_limite" in p else 1
        monto = round(dias * MONTO_POR_DIA, 2)
        ejecutar_query("""
            INSERT INTO multas (id_prestamo, id_usuario, monto)
            VALUES (%s, %s, %s)
        """, (p["id_prestamo"], p["id_usuario"], monto))

    return len(vencidos)