from functools import reduce

# ── FILTROS ──────────────────────────────────────────────
def filtrar_disponibles(libros: list) -> list:
    return list(filter(lambda l: l["stock_disp"] > 0, libros))

def filtrar_por_categoria(libros: list, id_categoria: int) -> list:
    return list(filter(lambda l: id_categoria in l.get("categorias", []), libros))

def filtrar_activos(registros: list) -> list:
    return list(filter(lambda r: r["activo"] == 1, registros))

def filtrar_prestamos_vencidos(prestamos: list) -> list:
    return list(filter(lambda p: p["estado"] == "vencido", prestamos))

def filtrar_multas_pendientes(multas: list) -> list:
    return list(filter(lambda m: m["pagada"] == 0, multas))

def filtrar_por_texto(registros: list, campo: str, texto: str) -> list:
    texto_lower = texto.lower()
    return list(filter(lambda r: texto_lower in str(r.get(campo, "")).lower(), registros))

# ── TRANSFORMACIONES ──────────────────────────────────────
def extraer_titulos(libros: list) -> list:
    return list(map(lambda l: l["titulo"], libros))

def extraer_nombres_usuarios(usuarios: list) -> list:
    return list(map(lambda u: f"{u['nombres']} {u['apellidos']}", usuarios))

def calcular_multas(prestamos: list, monto_por_dia: float = 0.50) -> list:
    from datetime import date
    def agregar_monto(p):
        if p["estado"] == "vencido":
            dias = (date.today() - p["fecha_limite"]).days
            return {**p, "monto_multa": round(dias * monto_por_dia, 2)}
        return {**p, "monto_multa": 0.0}
    return list(map(agregar_monto, prestamos))

# ── REDUCCIONES ───────────────────────────────────────────
def total_multas_pendientes(multas: list) -> float:
    return round(reduce(lambda acc, m: acc + m["monto"], multas, 0.0), 2)

def contar_prestamos_activos(prestamos: list) -> int:
    return reduce(lambda acc, p: acc + (1 if p["estado"] == "activo" else 0), prestamos, 0)

def total_libros_disponibles(libros: list) -> int:
    return reduce(lambda acc, l: acc + l["stock_disp"], libros, 0)