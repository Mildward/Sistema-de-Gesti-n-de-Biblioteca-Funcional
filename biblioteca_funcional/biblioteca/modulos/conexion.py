import mysql.connector
from mysql.connector import Error
from modulos.config import DB_CONFIG

def obtener_conexion():
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        return conexion
    except Error as e:
        raise Exception(f"Error al conectar con la base de datos: {e}")

def cerrar_conexion(conexion, cursor=None):
    try:
        if cursor:
            cursor.close()
        if conexion and conexion.is_connected():
            conexion.close()
    except Error as e:
        raise Exception(f"Error al cerrar la conexión: {e}")

def ejecutar_query(query, params=None, fetchone=False):
    conexion = None
    cursor   = None
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor(dictionary=True)
        cursor.execute(query, params or ())

        query_upper = query.strip().upper()

        if query_upper.startswith("SELECT"):
            if fetchone:
                resultado = cursor.fetchone()
            else:
                resultado = cursor.fetchall()
            return resultado
        else:
            conexion.commit()
            return []

    except Error as e:
        if conexion:
            conexion.rollback()
        raise Exception(f"Error en query: {e}")
    finally:
        cerrar_conexion(conexion, cursor)