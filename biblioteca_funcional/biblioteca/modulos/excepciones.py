class BibliotecaError(Exception):
    """Error base del sistema"""
    pass

class LibroNoEncontradoError(BibliotecaError):
    def __init__(self, isbn=None):
        msg = f"Libro con ISBN {isbn} no encontrado." if isbn else "Libro no encontrado."
        super().__init__(msg)

class StockAgotadoError(BibliotecaError):
    def __init__(self, titulo=None):
        msg = f"Sin stock disponible para: {titulo}." if titulo else "Stock agotado."
        super().__init__(msg)

class UsuarioNoEncontradoError(BibliotecaError):
    def __init__(self, dni=None):
        msg = f"Usuario con DNI {dni} no encontrado." if dni else "Usuario no encontrado."
        super().__init__(msg)

class PrestamoActivoError(BibliotecaError):
    def __init__(self):
        super().__init__("El usuario ya tiene este libro en préstamo activo.")

class MultaPendienteError(BibliotecaError):
    def __init__(self):
        super().__init__("El usuario tiene multas pendientes de pago.")

class DatoInvalidoError(BibliotecaError):
    def __init__(self, campo=None):
        msg = f"Dato inválido en el campo: {campo}." if campo else "Dato inválido."
        super().__init__(msg)