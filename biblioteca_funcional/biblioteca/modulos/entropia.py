import math
from functools import reduce
from modulos.conexion import ejecutar_query

# ── UTILIDAD BASE ─────────────────────────────────────────
def calcular_entropia(probabilidades: list) -> float:
    """
    H(X) = -Σ p(x) * log2(p(x))
    Entropía de Shannon en bits.
    """
    return round(
        -reduce(
            lambda acc, p: acc + (p * math.log2(p) if p > 0 else 0),
            probabilidades,
            0.0
        ),
        4
    )

def frecuencias_a_probabilidades(frecuencias: list) -> list:
    total = sum(frecuencias)
    if total == 0:
        return []
    return list(map(lambda f: f / total, frecuencias))

# ── ENTROPÍA DE PRÉSTAMOS POR CATEGORÍA ───────────────────
def entropia_prestamos_categoria() -> dict:
    """
    Mide qué tan distribuidos están los préstamos entre categorías.
    Entropía alta = préstamos bien distribuidos entre categorías.
    Entropía baja = la mayoría de préstamos concentrados en una categoría.
    """
    query = """
        SELECT c.nombre, COUNT(p.id_prestamo) as total
        FROM categorias c
        LEFT JOIN libro_categoria lc ON c.id_categoria = lc.id_categoria
        LEFT JOIN libros          l  ON lc.id_libro    = l.id_libro
        LEFT JOIN prestamos       p  ON l.id_libro     = p.id_libro
        GROUP BY c.id_categoria, c.nombre
        HAVING total > 0
    """
    datos = ejecutar_query(query)
    if not datos:
        return {"entropia": 0.0, "detalle": [], "interpretacion": "Sin datos"}

    frecuencias    = list(map(lambda d: d["total"], datos))
    probabilidades = frecuencias_a_probabilidades(frecuencias)
    entropia       = calcular_entropia(probabilidades)
    entropia_max   = round(math.log2(len(datos)), 4) if len(datos) > 1 else 1

    return {
        "entropia"       : entropia,
        "entropia_max"   : entropia_max,
        "uniformidad"    : round(entropia / entropia_max * 100, 2) if entropia_max > 0 else 0,
        "detalle"        : datos,
        "interpretacion" : _interpretar(entropia, entropia_max)
    }

# ── ENTROPÍA DE ACTIVIDAD DE USUARIOS ────────────────────
def entropia_actividad_usuarios() -> dict:
    """
    Mide qué tan distribuida está la actividad entre usuarios.
    Entropía alta = muchos usuarios activos por igual.
    Entropía baja = pocos usuarios concentran todos los préstamos.
    """
    query = """
        SELECT u.nombres, COUNT(p.id_prestamo) as total
        FROM usuarios u
        LEFT JOIN prestamos p ON u.id_usuario = p.id_usuario
        WHERE u.activo = 1
        GROUP BY u.id_usuario
        HAVING total > 0
    """
    datos = ejecutar_query(query)
    if not datos:
        return {"entropia": 0.0, "detalle": [], "interpretacion": "Sin datos"}

    frecuencias    = list(map(lambda d: d["total"], datos))
    probabilidades = frecuencias_a_probabilidades(frecuencias)
    entropia       = calcular_entropia(probabilidades)
    entropia_max   = round(math.log2(len(datos)), 4) if len(datos) > 1 else 1

    return {
        "entropia"       : entropia,
        "entropia_max"   : entropia_max,
        "uniformidad"    : round(entropia / entropia_max * 100, 2) if entropia_max > 0 else 0,
        "detalle"        : datos,
        "interpretacion" : _interpretar(entropia, entropia_max)
    }

# ── ENTROPÍA DE ESTADOS DE PRÉSTAMOS ─────────────────────
def entropia_estados_prestamos() -> dict:
    """
    Mide la distribución entre estados: activo, devuelto, vencido.
    Entropía alta = estados bien balanceados.
    Entropía baja = un solo estado domina.
    """
    query = """
        SELECT estado, COUNT(*) as total
        FROM prestamos
        GROUP BY estado
    """
    datos = ejecutar_query(query)
    if not datos:
        return {"entropia": 0.0, "detalle": [], "interpretacion": "Sin datos"}

    frecuencias    = list(map(lambda d: d["total"], datos))
    probabilidades = frecuencias_a_probabilidades(frecuencias)
    entropia       = calcular_entropia(probabilidades)
    entropia_max   = round(math.log2(3), 4)

    return {
        "entropia"       : entropia,
        "entropia_max"   : entropia_max,
        "uniformidad"    : round(entropia / entropia_max * 100, 2),
        "detalle"        : datos,
        "interpretacion" : _interpretar(entropia, entropia_max)
    }

# ── REPORTE COMPLETO ──────────────────────────────────────
def reporte_entropia_completo() -> dict:
    return {
        "categorias" : entropia_prestamos_categoria(),
        "usuarios"   : entropia_actividad_usuarios(),
        "estados"    : entropia_estados_prestamos()
    }

# ── INTERPRETACIÓN ────────────────────────────────────────
def _interpretar(entropia: float, entropia_max: float) -> str:
    if entropia_max == 0:
        return "Sin datos suficientes"
    ratio = entropia / entropia_max
    if ratio >= 0.85:
        return "Distribución muy uniforme"
    elif ratio >= 0.60:
        return "Distribución moderada"
    elif ratio >= 0.35:
        return "Distribución concentrada"
    else:
        return "Distribución muy concentrada"