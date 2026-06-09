from datetime import date
from modulos.conexion import ejecutar_query
from modulos.excepciones import BibliotecaError

# ── CONSULTAS ─────────────────────────────────────────────
def obtener_todas() -> list:
    query = """
        SELECT m.*, u.nombres, u.apellidos, u.dni,
               l.titulo, p.fecha_prestamo, p.fecha_limite
        FROM multas m
        JOIN usuarios  u ON m.id_usuario  = u.id_usuario
        JOIN prestamos p ON m.id_prestamo = p.id_prestamo
        JOIN libros    l ON p.id_libro    = l.id_libro
        ORDER BY m.fecha_gen DESC
    """
    return ejecutar_query(query)

def obtener_pendientes() -> list:
    query = """
        SELECT m.*, u.nombres, u.apellidos, u.dni,
               l.titulo
        FROM multas m
        JOIN usuarios  u ON m.id_usuario  = u.id_usuario
        JOIN prestamos p ON m.id_prestamo = p.id_prestamo
        JOIN libros    l ON p.id_libro    = l.id_libro
        WHERE m.pagada = 0
        ORDER BY m.fecha_gen ASC
    """
    return ejecutar_query(query)

def obtener_por_usuario(id_usuario: int) -> list:
    query = """
        SELECT m.*, l.titulo, p.fecha_limite
        FROM multas m
        JOIN prestamos p ON m.id_prestamo = p.id_prestamo
        JOIN libros    l ON p.id_libro    = l.id_libro
        WHERE m.id_usuario = %s
        ORDER BY m.fecha_gen DESC
    """
    return ejecutar_query(query, (id_usuario,))

def obtener_por_id(id_multa: int) -> dict:
    query  = "SELECT * FROM multas WHERE id_multa = %s"
    result = ejecutar_query(query, (id_multa,), fetchone=True)
    if not result:
        raise BibliotecaError(f"Multa {id_multa} no encontrada.")
    return result

# ── LÓGICA ────────────────────────────────────────────────
def registrar_pago(id_multa: int, observaciones: str = None) -> bool:
    multa = obtener_por_id(id_multa)

    if multa["pagada"] == 1:
        raise BibliotecaError("Esta multa ya fue pagada.")

    query = """
        UPDATE multas
        SET pagada = 1, fecha_pago = NOW(), observaciones = %s
        WHERE id_multa = %s
    """
    ejecutar_query(query, (observaciones, id_multa))
    return True

def total_pendiente_usuario(id_usuario: int) -> float:
    query  = """
        SELECT COALESCE(SUM(monto), 0) as total
        FROM multas
        WHERE id_usuario = %s AND pagada = 0
    """
    result = ejecutar_query(query, (id_usuario,), fetchone=True)
    return round(float(result["total"]), 2)

def resumen_general() -> dict:
    query = """
        SELECT
            COUNT(*)                          as total_multas,
            SUM(pagada = 0)                   as pendientes,
            SUM(pagada = 1)                   as pagadas,
            COALESCE(SUM(monto), 0)           as monto_total,
            COALESCE(SUM(monto * pagada), 0)  as monto_cobrado
        FROM multas
    """
    result = ejecutar_query(query, fetchone=True)
    return {
        "total_multas"  : result["total_multas"],
        "pendientes"    : result["pendientes"],
        "pagadas"       : result["pagadas"],
        "monto_total"   : round(float(result["monto_total"]),   2),
        "monto_cobrado" : round(float(result["monto_cobrado"]), 2)
    }