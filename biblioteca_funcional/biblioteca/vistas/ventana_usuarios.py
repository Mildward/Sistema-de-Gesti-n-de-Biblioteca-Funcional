import tkinter as tk
from tkinter import ttk
from vistas.componentes import (COLORES, BotonPrimario, BotonPeligro,
                                BotonExito, TablaBase, BarraBusqueda, Mensaje)
from modulos import usuarios

class VentanaUsuarios(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORES["fondo"])
        self.pack(fill="both", expand=True)
        self.usuario_seleccionado = None
        self._construir_ui()
        self._cargar_tabla()

    # ── UI ────────────────────────────────────────────────
    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Gestión de Usuarios",
            font   = ("Segoe UI", 18, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(anchor="w", pady=(0, 16))

        frame_acciones = tk.Frame(self, bg=COLORES["fondo"])
        frame_acciones.pack(fill="x", pady=(0, 12))

        BotonExito(frame_acciones,    "Nuevo usuario", self._abrir_formulario).pack(side="left", padx=(0, 8))
        BotonPrimario(frame_acciones, "Editar",        self._editar).pack(side="left", padx=(0, 8))
        BotonPeligro(frame_acciones,  "Eliminar",      self._eliminar).pack(side="left", padx=(0, 8))
        BotonPrimario(frame_acciones, "Ver préstamos", self._ver_prestamos).pack(side="right")

        self.barra = BarraBusqueda(self, "Buscar por nombre, apellido o DNI...", self._buscar)
        self.barra.pack(fill="x", pady=(0, 12))

        columnas = ["ID", "DNI", "Nombres", "Apellidos", "Correo", "Teléfono", "Fecha registro"]
        self.tabla = TablaBase(self, columnas)
        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar)

        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

    # ── TABLA ─────────────────────────────────────────────
    def _cargar_tabla(self, datos=None):
        try:
            datos  = datos or usuarios.obtener_todos()
            campos = ["id_usuario", "dni", "nombres", "apellidos",
                      "correo", "telefono", "fecha_reg"]
            self.tabla.cargar(datos, campos)
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _buscar(self, texto):
        try:
            if texto and texto != "Buscar por nombre, apellido o DNI...":
                resultado = usuarios.buscar(texto)
            else:
                resultado = usuarios.obtener_todos()
            self._cargar_tabla(resultado)
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _seleccionar(self, event):
        seleccion = self.tabla.selection()
        if seleccion:
            valores = self.tabla.item(seleccion[0])["values"]
            self.usuario_seleccionado = valores[0]

    # ── CRUD ──────────────────────────────────────────────
    def _abrir_formulario(self, id_usuario=None):
        FormularioUsuario(self, id_usuario, self._cargar_tabla)

    def _editar(self):
        if not self.usuario_seleccionado:
            Mensaje.error("Atención", "Selecciona un usuario de la tabla.")
            return
        self._abrir_formulario(self.usuario_seleccionado)

    def _eliminar(self):
        if not self.usuario_seleccionado:
            Mensaje.error("Atención", "Selecciona un usuario de la tabla.")
            return
        if Mensaje.confirmar("Eliminar", "¿Deseas eliminar este usuario?"):
            try:
                usuarios.eliminar(self.usuario_seleccionado)
                Mensaje.exito("Éxito", "Usuario eliminado correctamente.")
                self.usuario_seleccionado = None
                self._cargar_tabla()
            except Exception as e:
                Mensaje.error("Error", str(e))

    def _ver_prestamos(self):
        if not self.usuario_seleccionado:
            Mensaje.error("Atención", "Selecciona un usuario de la tabla.")
            return
        PrestamosPorUsuario(self, self.usuario_seleccionado)


# ── FORMULARIO ────────────────────────────────────────────
class FormularioUsuario(tk.Toplevel):
    def __init__(self, parent, id_usuario, callback):
        super().__init__(parent)
        self.id_usuario = id_usuario
        self.callback   = callback
        self.title("Nuevo usuario" if not id_usuario else "Editar usuario")
        self.geometry("480x540")
        self.resizable(False, False)
        self.configure(bg=COLORES["fondo"])
        self.grab_set()
        self.campos = {}
        self._construir_formulario()
        if id_usuario:
            self._cargar_datos()

    def _construir_formulario(self):
        tk.Label(
            self,
            text   = "Nuevo usuario" if not self.id_usuario else "Editar usuario",
            font   = ("Segoe UI", 15, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(pady=(20, 16))

        frame = tk.Frame(self, bg=COLORES["fondo"])
        frame.pack(padx=32, fill="x")

        definiciones = [
            ("dni",       "DNI"),
            ("nombres",   "Nombres"),
            ("apellidos", "Apellidos"),
            ("correo",    "Correo electrónico"),
            ("telefono",  "Teléfono"),
            ("direccion", "Dirección"),
            ("fecha_nac", "Fecha de nacimiento (YYYY-MM-DD)"),
        ]

        for campo, etiqueta in definiciones:
            tk.Label(
                frame,
                text   = etiqueta,
                font   = ("Segoe UI", 10),
                bg     = COLORES["fondo"],
                fg     = COLORES["texto"],
                anchor = "w"
            ).pack(fill="x", pady=(8, 2))

            entry = tk.Entry(
                frame,
                font   = ("Segoe UI", 11),
                relief = "flat",
                bg     = COLORES["blanco"],
                fg     = COLORES["texto"]
            )
            entry.pack(fill="x", ipady=6)
            self.campos[campo] = entry

        if self.id_usuario:
            self.campos["dni"].config(state="disabled")

        BotonExito(self, "Guardar", self._guardar).pack(pady=20)

    def _cargar_datos(self):
        try:
            usuario = usuarios.obtener_por_id(self.id_usuario)
            self.campos["dni"].config(state="normal")
            self.campos["dni"].insert(0, usuario["dni"])
            self.campos["dni"].config(state="disabled")
            self.campos["nombres"].insert(0,   usuario["nombres"])
            self.campos["apellidos"].insert(0, usuario["apellidos"])
            self.campos["correo"].insert(0,    usuario.get("correo",    ""))
            self.campos["telefono"].insert(0,  usuario.get("telefono",  ""))
            self.campos["direccion"].insert(0, usuario.get("direccion", ""))
            self.campos["fecha_nac"].insert(0, usuario.get("fecha_nac", ""))
        except Exception as e:
            Mensaje.error("Error", str(e))
            self.destroy()

    def _guardar(self):
        try:
            if self.id_usuario:
                usuarios.actualizar(
                    self.id_usuario,
                    self.campos["nombres"].get(),
                    self.campos["apellidos"].get(),
                    self.campos["correo"].get()    or None,
                    self.campos["telefono"].get()  or None,
                    self.campos["direccion"].get() or None,
                )
            else:
                usuarios.registrar(
                    self.campos["dni"].get(),
                    self.campos["nombres"].get(),
                    self.campos["apellidos"].get(),
                    self.campos["correo"].get()    or None,
                    self.campos["telefono"].get()  or None,
                    self.campos["direccion"].get() or None,
                    self.campos["fecha_nac"].get() or None,
                )
            Mensaje.exito("Éxito", "Usuario guardado correctamente.")
            self.callback()
            self.destroy()
        except Exception as e:
            Mensaje.error("Error", str(e))


# ── PRÉSTAMOS POR USUARIO ─────────────────────────────────
class PrestamosPorUsuario(tk.Toplevel):
    def __init__(self, parent, id_usuario):
        super().__init__(parent)
        self.id_usuario = id_usuario
        self.title("Historial de préstamos")
        self.geometry("700x400")
        self.configure(bg=COLORES["fondo"])
        self.grab_set()
        self._construir_ui()

    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Historial de préstamos",
            font   = ("Segoe UI", 14, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(pady=(16, 12))

        columnas = ["ID", "Título", "Fecha préstamo", "Fecha límite", "Fecha devolución", "Estado"]
        tabla    = TablaBase(self, columnas)
        tabla.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        try:
            import modulos.prestamos as p
            datos  = p.obtener_por_usuario(self.id_usuario)
            campos = ["id_prestamo", "titulo", "fecha_prestamo",
                      "fecha_limite", "fecha_devol", "estado"]
            tabla.cargar(datos, campos)
        except Exception as e:
            Mensaje.error("Error", str(e))