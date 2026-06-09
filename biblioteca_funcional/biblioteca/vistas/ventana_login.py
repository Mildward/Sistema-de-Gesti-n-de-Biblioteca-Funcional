import tkinter as tk
from vistas.componentes import COLORES, BotonPrimario, Mensaje
from modulos import cuentas

class VentanaLogin(tk.Toplevel):
    def __init__(self, root, callback):
        super().__init__(root)
        self.root     = root
        self.callback = callback
        self.title("Sistema de Biblioteca — Login")
        self.geometry("420x500")
        self.resizable(False, False)
        self.configure(bg=COLORES["fondo"])
        self.protocol("WM_DELETE_WINDOW", self._cerrar)
        self.grab_set()
        self._construir_ui()
        self.entry_username.focus()

    # ── UI ────────────────────────────────────────────────
    def _construir_ui(self):
        # Encabezado
        frame_header = tk.Frame(self, bg=COLORES["primario"], height=140)
        frame_header.pack(fill="x")
        frame_header.pack_propagate(False)

        tk.Label(
            frame_header,
            text   = "📚",
            font   = ("Segoe UI", 36),
            bg     = COLORES["primario"],
            fg     = COLORES["blanco"]
        ).pack(pady=(24, 4))

        tk.Label(
            frame_header,
            text   = "Sistema de Biblioteca",
            font   = ("Segoe UI", 14, "bold"),
            bg     = COLORES["primario"],
            fg     = COLORES["blanco"]
        ).pack()

        # Formulario
        frame_form = tk.Frame(self, bg=COLORES["fondo"])
        frame_form.pack(padx=48, pady=32, fill="x")

        tk.Label(
            frame_form,
            text   = "Usuario",
            font   = ("Segoe UI", 10),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"],
            anchor = "w"
        ).pack(fill="x", pady=(0, 4))

        self.entry_username = tk.Entry(
            frame_form,
            font   = ("Segoe UI", 12),
            relief = "flat",
            bg     = COLORES["blanco"],
            fg     = COLORES["texto"]
        )
        self.entry_username.pack(fill="x", ipady=8, pady=(0, 16))

        tk.Label(
            frame_form,
            text   = "Contraseña",
            font   = ("Segoe UI", 10),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"],
            anchor = "w"
        ).pack(fill="x", pady=(0, 4))

        self.entry_password = tk.Entry(
            frame_form,
            font   = ("Segoe UI", 12),
            relief = "flat",
            bg     = COLORES["blanco"],
            fg     = COLORES["texto"],
            show   = "●"
        )
        self.entry_password.pack(fill="x", ipady=8, pady=(0, 8))
        self.entry_password.bind("<Return>", lambda e: self._iniciar_sesion())

        self.label_error = tk.Label(
            frame_form,
            text   = "",
            font   = ("Segoe UI", 9),
            bg     = COLORES["fondo"],
            fg     = COLORES["peligro"]
        )
        self.label_error.pack(anchor="w", pady=(0, 16))

        BotonPrimario(
            frame_form,
            "Iniciar sesión",
            self._iniciar_sesion
        ).pack(fill="x", ipady=4)

        # Footer
        tk.Label(
            self,
            text   = "Universidad — Proyecto Final",
            font   = ("Segoe UI", 8),
            bg     = COLORES["fondo"],
            fg     = COLORES["gris_claro"]
        ).pack(side="bottom", pady=12)

    # ── LÓGICA ────────────────────────────────────────────
    def _iniciar_sesion(self):
        username = self.entry_username.get().strip()
        password = self.entry_password.get().strip()

        if not username or not password:
            self.label_error.config(text="Completa todos los campos.")
            return

        try:
            cuenta = cuentas.login(username, password)
            self.destroy()
            self.callback(cuenta)
        except Exception as e:
            self.label_error.config(text=str(e))
            self.entry_password.delete(0, "end")
            self.entry_password.focus()

    def _cerrar(self):
        self.root.destroy()