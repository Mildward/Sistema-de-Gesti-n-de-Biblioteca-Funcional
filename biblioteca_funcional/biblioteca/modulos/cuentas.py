import hashlib
from modulos.conexion import ejecutar_query
from modulos.excepciones import BibliotecaError

# ── UTILIDAD ──────────────────────────────────────────────
def encriptar_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

# ── AUTENTICACIÓN ─────────────────────────────────────────
def login(username: str, password: str) -> dict:
    if not username or not password:
        raise BibliotecaError("Usuario y contraseña son obligatorios.")

    password_hash = encriptar_password(password)

    query = """
        SELECT c.*, u.nombres, u.apellidos
        FROM cuentas c
        LEFT JOIN usuarios u ON c.id_usuario = u.id_usuario
        WHERE c.username = %s
        AND   c.password = %s
        AND   c.activo   = 1
    """
    resultado = ejecutar_query(query, (username, password_hash), fetchone=True)

    if not resultado:
        raise BibliotecaError("Usuario o contraseña incorrectos.")

    ejecutar_query(
        "UPDATE cuentas SET ultimo_login = NOW() WHERE id_cuenta = %s",
        (resultado["id_cuenta"],)
    )

    return resultado

# ── CONSULTAS ─────────────────────────────────────────────
def obtener_todas() -> list:
    query = """
        SELECT c.id_cuenta, c.username, c.rol, c.activo,
               c.fecha_reg, c.ultimo_login,
               u.nombres, u.apellidos
        FROM cuentas c
        LEFT JOIN usuarios u ON c.id_usuario = u.id_usuario
        ORDER BY c.rol, c.username
    """
    return ejecutar_query(query)

def obtener_por_id(id_cuenta: int) -> dict:
    query  = "SELECT * FROM cuentas WHERE id_cuenta = %s"
    result = ejecutar_query(query, (id_cuenta,), fetchone=True)
    if not result:
        raise BibliotecaError(f"Cuenta {id_cuenta} no encontrada.")
    return result

# ── CRUD ──────────────────────────────────────────────────
def registrar(username: str, password: str, rol: str, id_usuario=None) -> bool:
    if not username or not password:
        raise BibliotecaError("Username y contraseña son obligatorios.")
    if rol not in ("admin", "bibliotecario", "lector"):
        raise BibliotecaError("Rol no válido.")

    existente = ejecutar_query(
        "SELECT id_cuenta FROM cuentas WHERE username = %s",
        (username,), fetchone=True
    )
    if existente:
        raise BibliotecaError(f"El username '{username}' ya está en uso.")

    password_hash = encriptar_password(password)
    query = """
        INSERT INTO cuentas (username, password, rol, id_usuario)
        VALUES (%s, %s, %s, %s)
    """
    ejecutar_query(query, (username, password_hash, rol, id_usuario))
    return True

def cambiar_password(id_cuenta: int, password_actual: str, password_nueva: str) -> bool:
    cuenta = obtener_por_id(id_cuenta)
    if cuenta["password"] != encriptar_password(password_actual):
        raise BibliotecaError("La contraseña actual es incorrecta.")
    if len(password_nueva) < 6:
        raise BibliotecaError("La contraseña nueva debe tener al menos 6 caracteres.")

    ejecutar_query(
        "UPDATE cuentas SET password = %s WHERE id_cuenta = %s",
        (encriptar_password(password_nueva), id_cuenta)
    )
    return True

def cambiar_rol(id_cuenta: int, nuevo_rol: str) -> bool:
    if nuevo_rol not in ("admin", "bibliotecario", "lector"):
        raise BibliotecaError("Rol no válido.")
    ejecutar_query(
        "UPDATE cuentas SET rol = %s WHERE id_cuenta = %s",
        (nuevo_rol, id_cuenta)
    )
    return True

def desactivar(id_cuenta: int) -> bool:
    ejecutar_query(
        "UPDATE cuentas SET activo = 0 WHERE id_cuenta = %s",
        (id_cuenta,)
    )
    return True