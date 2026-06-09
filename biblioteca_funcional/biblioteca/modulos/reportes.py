from datetime import date
from modulos.conexion import ejecutar_query
from modulos.filtros import (filtrar_prestamos_vencidos, filtrar_multas_pendientes,
                     total_multas_pendientes, contar_prestamos_activos,
                     total_libros_disponibles)

# ── ESTADÍSTICAS GENERALES ────────────────────────────────
def resumen_dashboard() -> dict:
    total_libros = ejecutar_query(
        "SELECT COUNT(*) as total FROM libros WHERE activo = 1",
        fetchone=True
    )
    total_usuarios = ejecutar_query(
        "SELECT COUNT(*) as total FROM usuarios WHERE activo = 1",
        fetchone=True
    )
    prestamos_activos = ejecutar_query(
        "SELECT COUNT(*) as total FROM prestamos WHERE estado = 'activo'",
        fetchone=True
    )
    prestamos_vencidos = ejecutar_query(
        "SELECT COUNT(*) as total FROM prestamos WHERE estado = 'vencido'",
        fetchone=True
    )
    multas_pendientes = ejecutar_query(
        "SELECT COALESCE(SUM(monto), 0) as total FROM multas WHERE pagada = 0",
        fetchone=True
    )

    return {
        "total_libros"      : total_libros["total"],
        "total_usuarios"    : total_usuarios["total"],
        "prestamos_activos" : prestamos_activos["total"],
        "prestamos_vencidos": prestamos_vencidos["total"],
        "multas_pendientes" : round(float(multas_pendientes["total"]), 2)
    }

# ── REPORTES POR CATEGORÍA ────────────────────────────────
def libros_por_categoria() -> list:
    query = """
        SELECT c.nombre, COUNT(lc.id_libro) as total
        FROM categorias c
        LEFT JOIN libro_categoria lc ON c.id_categoria = lc.id_categoria
        GROUP BY c.id_categoria, c.nombre
        ORDER BY total DESC
    """
    return ejecutar_query(query)

def usuarios_con_mas_prestamos(limite: int = 5) -> list:
    query = """
        SELECT u.nombres, u.apellidos, u.dni,
               COUNT(p.id_prestamo) as total_prestamos
        FROM usuarios u
        LEFT JOIN prestamos p ON u.id_usuario = p.id_usuario
        WHERE u.activo = 1
        GROUP BY u.id_usuario
        ORDER BY total_prestamos DESC
        LIMIT %s
    """
    return ejecutar_query(query, (limite,))

def libros_mas_prestados(limite: int = 5) -> list:
    query = """
        SELECT l.titulo, l.autor,
               COUNT(p.id_prestamo) as total_prestamos
        FROM libros l
        LEFT JOIN prestamos p ON l.id_libro = p.id_libro
        WHERE l.activo = 1
        GROUP BY l.id_libro
        ORDER BY total_prestamos DESC
        LIMIT %s
    """
    return ejecutar_query(query, (limite,))

def prestamos_por_mes() -> list:
    query = """
        SELECT DATE_FORMAT(fecha_prestamo, '%Y-%m') as mes,
               COUNT(*) as total
        FROM prestamos
        GROUP BY mes
        ORDER BY mes DESC
        LIMIT 12
    """
    return ejecutar_query(query)

# ── EXPORTAR CSV ──────────────────────────────────────────
def exportar_csv(datos: list, nombre_archivo: str) -> str:
    import csv, os
    from datetime import datetime

    carpeta = "exports"
    os.makedirs(carpeta, exist_ok=True)

    timestamp    = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre       = f"{carpeta}/{nombre_archivo}_{timestamp}.csv"

    if not datos:
        raise Exception("No hay datos para exportar.")

    with open(nombre, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=datos[0].keys())
        writer.writeheader()
        writer.writerows(datos)

    return nombre