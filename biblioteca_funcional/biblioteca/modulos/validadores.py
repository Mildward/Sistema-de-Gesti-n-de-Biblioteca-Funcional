import re
from datetime import date
from modulos.excepciones import DatoInvalidoError

def validar_isbn(isbn: str) -> str:
    isbn_limpio = isbn.replace("-", "").replace(" ", "")
    if len(isbn_limpio) not in (10, 13):
        raise DatoInvalidoError("isbn")
    return isbn_limpio

def validar_dni(dni: str) -> str:
    dni_limpio = dni.strip()
    if len(dni_limpio) < 8:
        raise DatoInvalidoError("dni")
    if not dni_limpio.isdigit():
        raise DatoInvalidoError("dni")
    return dni_limpio

def validar_correo(correo: str) -> str:
    patron = r'^[\w\.-]+@[\w\.-]+\.\w{2,}$'
    if not re.match(patron, correo.strip()):
        raise DatoInvalidoError("correo")
    return correo.strip().lower()

def validar_anio(anio: int) -> int:
    anio_actual = date.today().year
    if not (1400 < anio <= anio_actual):
        raise DatoInvalidoError("anio_pub")
    return anio

def validar_stock(stock_total: int, stock_disp: int) -> tuple:
    if stock_total <= 0:
        raise DatoInvalidoError("stock_total")
    if stock_disp < 0 or stock_disp > stock_total:
        raise DatoInvalidoError("stock_disp")
    return stock_total, stock_disp

def validar_texto(valor: str, campo: str, max_len: int = 200) -> str:
    texto = valor.strip()
    if not texto:
        raise DatoInvalidoError(campo)
    if len(texto) > max_len:
        raise DatoInvalidoError(campo)
    return texto