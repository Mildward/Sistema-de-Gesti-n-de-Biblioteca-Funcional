import tkinter as tk
from tkinter import ttk
from vistas.componentes import (COLORES, BotonPrimario, BotonPeligro,
                                BotonExito, TablaBase, Mensaje)
from modulos import cuentas
from modulos import usuarios

class VentanaCuentas(tk.Frame):
    def __init__(self, parent, cuenta_activa):
        super().__init__(parent, bg=COLORES["fondo"])
        self.pack(fill="both", expand=True)
        self.cuenta_activa     = cuenta_activa
        self.cuenta_seleccionada = None
        self._construir_ui()
        self._cargar_tabla()

    # ── UI ────────────────────────────────────────────────
    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Gestión de Cuentas",
            font   = ("Segoe UI", 18, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(anchor="w", pady=(0, 16))

        frame_acciones = tk.Frame(self, bg=COLORES["fondo"])
        frame_acciones.pack(fill="x", pady=(0, 12))

        BotonExito(frame_acciones,    "Nueva cuenta",      self._abrir_formulario).pack(side="left", padx=(0, 8))
        BotonPrimario(frame_acciones, "Cambiar rol",       self._cambiar_rol).pack(side="left", padx=(0, 8))
        BotonPrimario(frame_acciones, "Cambiar contraseña",self._cambiar_password).pack(side="left", padx=(0, 8))
        BotonPeligro(frame_acciones,  "Desactivar",        self._desactivar).pack(side="left")

        columnas = ["ID", "Username", "Rol", "Usuario vinculado", "Último login", "Activo"]
        self.tabla = TablaBase(self, columnas)
        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar)

        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

    # ── TABLA ─────────────────────────────────────────────
    def _cargar_tabla(self):
        try:
            datos  = cuentas.obtener_todas()
            campos = ["id_cuenta", "username", "rol", "nombres",
                      "ultimo_login", "activo"]
            self.tabla.cargar(datos, campos)
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _seleccionar(self, event):
        seleccion = self.tabla.selection()
        if seleccion:
            valores = self.tabla.item(seleccion[0])["values"]
            self.cuenta_seleccionada = valores[0]

    # ── ACCIONES ──────────────────────────────────────────
    def _abrir_formulario(self):
        FormularioCuenta(self, self._cargar_tabla)

    def _cambiar_rol(self):
        if not self.cuenta_seleccionada:
            Mensaje.error("Atención", "Selecciona una cuenta.")
            return
        if self.cuenta_seleccionada == self.cuenta_activa["id_cuenta"]:
            Mensaje.error("Atención", "No puedes cambiar tu propio rol.")
            return
        FormularioCambioRol(self, self.cuenta_seleccionada, self._cargar_tabla)

    def _cambiar_password(self):
        if not self.cuenta_seleccionada:
            Mensaje.error("Atención", "Selecciona una cuenta.")
            return
        FormularioCambioPassword(self, self.cuenta_seleccionada)

    def _desactivar(self):
        if not self.cuenta_seleccionada:
            Mensaje.error("Atención", "Selecciona una cuenta.")
            return
        if self.cuenta_seleccionada == self.cuenta_activa["id_cuenta"]:
            Mensaje.error("Atención", "No puedes desactivar tu propia cuenta.")
            return
        if Mensaje.confirmar("Desactivar", "¿Deseas desactivar esta cuenta?"):
            try:
                cuentas.desactivar(self.cuenta_seleccionada)
                Mensaje.exito("Éxito", "Cuenta desactivada.")
                self._cargar_tabla()
            except Exception as e:
                Mensaje.error("Error", str(e))


# ── FORMULARIO NUEVA CUENTA ───────────────────────────────
class FormularioCuenta(tk.Toplevel):
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.title("Nueva cuenta")
        self.geometry("420x480")
        self.resizable(False, False)
        self.configure(bg=COLORES["fondo"])
        self.grab_set()
        self._construir_ui()

    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Nueva cuenta de acceso",
            font   = ("Segoe UI", 14, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(pady=(20, 16))

        frame = tk.Frame(self, bg=COLORES["fondo"])
        frame.pack(padx=32, fill="x")

        campos = [("username", "Username"), ("password", "Contraseña")]
        self.entries = {}

        for campo, etiqueta in campos:
            tk.Label(frame, text=etiqueta, font=("Segoe UI", 10),
                     bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w").pack(fill="x", pady=(8, 2))
            entry = tk.Entry(frame, font=("Segoe UI", 11), relief="flat",
                             bg=COLORES["blanco"], fg=COLORES["texto"],
                             show="●" if campo == "password" else "")
            entry.pack(fill="x", ipady=6)
            self.entries[campo] = entry

        tk.Label(frame, text="Rol", font=("Segoe UI", 10),
                 bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w").pack(fill="x", pady=(8, 2))

        self.var_rol = tk.StringVar(value="bibliotecario")
        for rol in ("admin", "bibliotecario", "lector"):
            tk.Radiobutton(
                frame,
                text     = rol.capitalize(),
                variable = self.var_rol,
                value    = rol,
                bg       = COLORES["fondo"],
                fg       = COLORES["texto"],
                font     = ("Segoe UI", 10),
                cursor   = "hand2"
            ).pack(anchor="w")

        tk.Label(frame, text="ID usuario vinculado (solo lectores)",
                 font=("Segoe UI", 10), bg=COLORES["fondo"],
                 fg=COLORES["texto"], anchor="w").pack(fill="x", pady=(12, 2))
        self.entry_id_usuario = tk.Entry(frame, font=("Segoe UI", 11),
                                          relief="flat", bg=COLORES["blanco"],
                                          fg=COLORES["texto"])
        self.entry_id_usuario.pack(fill="x", ipady=6)

        BotonExito(self, "Crear cuenta", self._guardar).pack(pady=20)

    def _guardar(self):
        try:
            id_usuario = self.entry_id_usuario.get().strip()
            id_usuario = int(id_usuario) if id_usuario else None
            cuentas.registrar(
                self.entries["username"].get().strip(),
                self.entries["password"].get().strip(),
                self.var_rol.get(),
                id_usuario
            )
            Mensaje.exito("Éxito", "Cuenta creada correctamente.")
            self.callback()
            self.destroy()
        except Exception as e:
            Mensaje.error("Error", str(e))


# ── CAMBIO DE ROL ─────────────────────────────────────────
class FormularioCambioRol(tk.Toplevel):
    def __init__(self, parent, id_cuenta, callback):
        super().__init__(parent)
        self.id_cuenta = id_cuenta
        self.callback  = callback
        self.title("Cambiar rol")
        self.geometry("320x260")
        self.resizable(False, False)
        self.configure(bg=COLORES["fondo"])
        self.grab_set()
        self._construir_ui()

    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Selecciona el nuevo rol",
            font   = ("Segoe UI", 13, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(pady=(24, 16))

        self.var_rol = tk.StringVar(value="bibliotecario")
        frame = tk.Frame(self, bg=COLORES["fondo"])
        frame.pack(padx=32)

        for rol in ("admin", "bibliotecario", "lector"):
            tk.Radiobutton(
                frame,
                text     = rol.capitalize(),
                variable = self.var_rol,
                value    = rol,
                bg       = COLORES["fondo"],
                fg       = COLORES["texto"],
                font     = ("Segoe UI", 11),
                cursor   = "hand2"
            ).pack(anchor="w", pady=4)

        BotonExito(self, "Guardar", self._guardar).pack(pady=20)

    def _guardar(self):
        try:
            cuentas.cambiar_rol(self.id_cuenta, self.var_rol.get())
            Mensaje.exito("Éxito", "Rol actualizado correctamente.")
            self.callback()
            self.destroy()
        except Exception as e:
            Mensaje.error("Error", str(e))


# ── CAMBIO DE CONTRASEÑA ──────────────────────────────────
class FormularioCambioPassword(tk.Toplevel):
    def __init__(self, parent, id_cuenta):
        super().__init__(parent)
        self.id_cuenta = id_cuenta
        self.title("Cambiar contraseña")
        self.geometry("360x300")
        self.resizable(False, False)
        self.configure(bg=COLORES["fondo"])
        self.grab_set()
        self._construir_ui()

    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Cambiar contraseña",
            font   = ("Segoe UI", 13, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(pady=(24, 16))

        frame = tk.Frame(self, bg=COLORES["fondo"])
        frame.pack(padx=32, fill="x")

        self.entries = {}
        campos = [
            ("actual",    "Contraseña actual"),
            ("nueva",     "Contraseña nueva"),
            ("confirmar", "Confirmar contraseña nueva"),
        ]

        for campo, etiqueta in campos:
            tk.Label(frame, text=etiqueta, font=("Segoe UI", 10),
                     bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w").pack(fill="x", pady=(8, 2))
            entry = tk.Entry(frame, font=("Segoe UI", 11), relief="flat",
                             bg=COLORES["blanco"], fg=COLORES["texto"], show="●")
            entry.pack(fill="x", ipady=6)
            self.entries[campo] = entry

        BotonExito(self, "Guardar", self._guardar).pack(pady=20)

    def _guardar(self):
        nueva     = self.entries["nueva"].get()
        confirmar = self.entries["confirmar"].get()

        if nueva != confirmar:
            Mensaje.error("Error", "Las contraseñas nuevas no coinciden.")
            return
        try:
            cuentas.cambiar_password(
                self.id_cuenta,
                self.entries["actual"].get(),
                nueva
            )
            Mensaje.exito("Éxito", "Contraseña actualizada correctamente.")
            self.destroy()
        except Exception as e:
            Mensaje.error("Error", str(e))