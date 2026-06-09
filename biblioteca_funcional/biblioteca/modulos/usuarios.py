from modulos.conexion import ejecutar_query
from modulos.validadores import validar_dni, validar_correo, validar_texto
from modulos.excepciones import UsuarioNoEncontradoError, MultaPendienteError

# ── CONSULTAS ─────────────────────────────────────────────
def obtener_todos() -> list:
    query = "SELECT * FROM usuarios WHERE activo = 1"
    return ejecutar_query(query)

def obtener_por_id(id_usuario: int) -> dict:
    query  = "SELECT * FROM usuarios WHERE id_usuario = %s AND activo = 1"
    result = ejecutar_query(query, (id_usuario,), fetchone=True)
    if not result:
        raise UsuarioNoEncontradoError()
    return result

def obtener_por_dni(dni: str) -> dict:
    dni    = validar_dni(dni)
    query  = "SELECT * FROM usuarios WHERE dni = %s AND activo = 1"
    result = ejecutar_query(query, (dni,), fetchone=True)
    if not result:
        raise UsuarioNoEncontradoError(dni)
    return result

def buscar(texto: str) -> list:
    query = """
        SELECT * FROM usuarios
        WHERE activo = 1
        AND (nombres LIKE %s OR apellidos LIKE %s OR dni LIKE %s)
    """
    patron = f"%{texto}%"
    return ejecutar_query(query, (patron, patron, patron))

def tiene_multas_pendientes(id_usuario: int) -> bool:
    query  = """
        SELECT COUNT(*) as total FROM multas
        WHERE id_usuario = %s AND pagada = 0
    """
    result = ejecutar_query(query, (id_usuario,), fetchone=True)
    return result["total"] > 0

# ── CRUD ──────────────────────────────────────────────────
def registrar(dni, nombres, apellidos, correo, telefono, direccion, fecha_nac) -> bool:
    dni      = validar_dni(dni)
    nombres  = validar_texto(nombres,   "nombres",   100)
    apellidos= validar_texto(apellidos, "apellidos", 100)
    if correo:
        correo = validar_correo(correo)

    query = """
        INSERT INTO usuarios (dni, nombres, apellidos, correo, telefono, direccion, fecha_nac)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    ejecutar_query(query, (dni, nombres, apellidos, correo, telefono, direccion, fecha_nac))
    return True

def actualizar(id_usuario, nombres, apellidos, correo, telefono, direccion) -> bool:
    obtener_por_id(id_usuario)
    nombres   = validar_texto(nombres,   "nombres",   100)
    apellidos = validar_texto(apellidos, "apellidos", 100)
    if correo:
        correo = validar_correo(correo)

    query = """
        UPDATE usuarios
        SET nombres = %s, apellidos = %s, correo = %s,
            telefono = %s, direccion = %s
        WHERE id_usuario = %s
    """
    ejecutar_query(query, (nombres, apellidos, correo, telefono, direccion, id_usuario))
    return True

def eliminar(id_usuario: int) -> bool:
    obtener_por_id(id_usuario)
    if tiene_multas_pendientes(id_usuario):
        raise MultaPendienteError()
    query = "UPDATE usuarios SET activo = 0 WHERE id_usuario = %s"
    ejecutar_query(query, (id_usuario,))
    return True