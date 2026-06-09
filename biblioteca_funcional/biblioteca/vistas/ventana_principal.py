import tkinter as tk
from vistas.componentes import COLORES, TarjetaStat, Mensaje
from modulos import reportes

class VentanaPrincipal:
    def __init__(self, root, cuenta):
        self.root   = root
        self.cuenta = cuenta
        self.rol    = cuenta["rol"]
        self.root.configure(bg=COLORES["fondo"])
        self._construir_layout()
        self._construir_sidebar()
        self._construir_area_principal()
        self._mostrar_dashboard()

    # ── PERMISOS ──────────────────────────────────────────
    def _puede(self, permiso: str) -> bool:
        permisos = {
            "admin": [
                "ver_dashboard", "ver_libros", "ver_usuarios",
                "ver_prestamos", "ver_multas", "ver_reportes",
                "ver_cuentas"
            ],
            "bibliotecario": [
                "ver_dashboard", "ver_libros",
                "ver_prestamos", "ver_multas"
            ],
            "lector": [
                "ver_catalogo", "ver_mis_prestamos"
            ]
        }
        return permiso in permisos.get(self.rol, [])

    # ── LAYOUT ────────────────────────────────────────────
    def _construir_layout(self):
        self.frame_sidebar = tk.Frame(
            self.root,
            bg    = COLORES["primario"],
            width = 220
        )
        self.frame_sidebar.pack(side="left", fill="y")
        self.frame_sidebar.pack_propagate(False)

        self.frame_principal = tk.Frame(
            self.root,
            bg = COLORES["fondo"]
        )
        self.frame_principal.pack(side="left", fill="both", expand=True)

    # ── SIDEBAR ───────────────────────────────────────────
    def _construir_sidebar(self):
        # Encabezado con usuario
        tk.Label(
            self.frame_sidebar,
            text   = "📚 Biblioteca",
            font   = ("Segoe UI", 15, "bold"),
            bg     = COLORES["primario"],
            fg     = COLORES["blanco"],
            pady   = 16
        ).pack(fill="x")

        tk.Label(
            self.frame_sidebar,
            text   = f"👤 {self.cuenta['username']}",
            font   = ("Segoe UI", 10),
            bg     = COLORES["primario"],
            fg     = COLORES["gris_claro"]
        ).pack(fill="x", padx=16)

        tk.Label(
            self.frame_sidebar,
            text   = self.rol.upper(),
            font   = ("Segoe UI", 8, "bold"),
            bg     = COLORES["secundario"],
            fg     = COLORES["blanco"],
            pady   = 2
        ).pack(fill="x", padx=16, pady=(4, 12))

        tk.Frame(
            self.frame_sidebar,
            bg     = COLORES["gris_claro"],
            height = 1
        ).pack(fill="x", padx=16, pady=4)

        # Opciones según rol
        opciones = []

        if self._puede("ver_dashboard"):
            opciones.append(("Dashboard",     self._mostrar_dashboard))
        if self._puede("ver_libros"):
            opciones.append(("Libros",         self._abrir_libros))
        if self._puede("ver_usuarios"):
            opciones.append(("Usuarios",       self._abrir_usuarios))
        if self._puede("ver_prestamos"):
            opciones.append(("Préstamos",      self._abrir_prestamos))
        if self._puede("ver_multas"):
            opciones.append(("Multas",         self._abrir_multas))
        if self._puede("ver_reportes"):
            opciones.append(("Reportes",       self._abrir_reportes))
        if self._puede("ver_cuentas"):
            opciones.append(("Cuentas",        self._abrir_cuentas))
        if self._puede("ver_catalogo"):
            opciones.append(("Catálogo",       self._abrir_catalogo))
        if self._puede("ver_mis_prestamos"):
            opciones.append(("Mis préstamos",  self._abrir_mis_prestamos))

        for texto, comando in opciones:
            btn = tk.Button(
                self.frame_sidebar,
                text    = texto,
                command = comando,
                bg      = COLORES["primario"],
                fg      = COLORES["blanco"],
                font    = ("Segoe UI", 11),
                relief  = "flat",
                anchor  = "w",
                padx    = 24,
                pady    = 12,
                cursor  = "hand2"
            )
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=COLORES["secundario"]))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=COLORES["primario"]))

        tk.Frame(
            self.frame_sidebar,
            bg     = COLORES["gris_claro"],
            height = 1
        ).pack(fill="x", padx=16, pady=4)

        tk.Button(
            self.frame_sidebar,
            text    = "Cerrar sesión",
            command = self._cerrar_sesion,
            bg      = COLORES["peligro"],
            fg      = COLORES["blanco"],
            font    = ("Segoe UI", 11),
            relief  = "flat",
            padx    = 24,
            pady    = 12,
            cursor  = "hand2"
        ).pack(fill="x", side="bottom", pady=16)

    # ── ÁREA PRINCIPAL ────────────────────────────────────
    def _construir_area_principal(self):
        self.frame_contenido = tk.Frame(
            self.frame_principal,
            bg = COLORES["fondo"]
        )
        self.frame_contenido.pack(fill="both", expand=True, padx=24, pady=24)

    def _limpiar_contenido(self):
        for widget in self.frame_contenido.winfo_children():
            widget.destroy()

    # ── DASHBOARD ─────────────────────────────────────────
    def _mostrar_dashboard(self):
        self._limpiar_contenido()

        tk.Label(
            self.frame_contenido,
            text   = f"Bienvenido, {self.cuenta['username']}",
            font   = ("Segoe UI", 20, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            self.frame_contenido,
            text   = f"Rol: {self.rol.capitalize()}",
            font   = ("Segoe UI", 10),
            bg     = COLORES["fondo"],
            fg     = COLORES["gris_claro"]
        ).pack(anchor="w", pady=(0, 20))

        try:
            datos = reportes.resumen_dashboard()
        except Exception as e:
            Mensaje.error("Error", str(e))
            return

        frame_tarjetas = tk.Frame(self.frame_contenido, bg=COLORES["fondo"])
        frame_tarjetas.pack(fill="x")

        tarjetas = [
            ("Total libros",       datos["total_libros"],       COLORES["secundario"]),
            ("Total usuarios",     datos["total_usuarios"],     COLORES["exito"]),
            ("Préstamos activos",  datos["prestamos_activos"],  COLORES["advertencia"]),
            ("Préstamos vencidos", datos["prestamos_vencidos"], COLORES["peligro"]),
        ]

        for titulo, valor, color in tarjetas:
            TarjetaStat(
                frame_tarjetas,
                titulo = titulo,
                valor  = valor,
                color  = color
            ).pack(side="left", expand=True, fill="x", padx=8, pady=8)

        tk.Label(
            self.frame_contenido,
            text   = f"Multas pendientes: S/. {datos['multas_pendientes']}",
            font   = ("Segoe UI", 13),
            bg     = COLORES["fondo"],
            fg     = COLORES["peligro"]
        ).pack(anchor="w", pady=(20, 0))

    # ── NAVEGACIÓN ────────────────────────────────────────
    def _abrir_libros(self):
        from vistas.ventana_libros import VentanaLibros
        self._limpiar_contenido()
        VentanaLibros(self.frame_contenido)

    def _abrir_usuarios(self):
        from vistas.ventana_usuarios import VentanaUsuarios
        self._limpiar_contenido()
        VentanaUsuarios(self.frame_contenido)

    def _abrir_prestamos(self):
        from vistas.ventana_prestamos import VentanaPrestamos
        self._limpiar_contenido()
        VentanaPrestamos(self.frame_contenido)

    def _abrir_multas(self):
        from vistas.ventana_multas import VentanaMultas
        self._limpiar_contenido()
        VentanaMultas(self.frame_contenido)

    def _abrir_reportes(self):
        from vistas.ventana_reportes import VentanaReportes
        self._limpiar_contenido()
        VentanaReportes(self.frame_contenido)

    def _abrir_cuentas(self):
        from vistas.ventana_cuentas import VentanaCuentas
        self._limpiar_contenido()
        VentanaCuentas(self.frame_contenido, self.cuenta)

    def _abrir_catalogo(self):
        from vistas.ventana_catalogo import VentanaCatalogo
        self._limpiar_contenido()
        VentanaCatalogo(self.frame_contenido)

    def _abrir_mis_prestamos(self):
        from vistas.ventana_mis_prestamos import VentanaMisPrestamos
        self._limpiar_contenido()
        VentanaMisPrestamos(self.frame_contenido, self.cuenta)

    # ── CERRAR SESIÓN ─────────────────────────────────────
    def _cerrar_sesion(self):
        if Mensaje.confirmar("Cerrar sesión", "¿Deseas cerrar la sesión actual?"):
            self.root.withdraw()
            for widget in self.root.winfo_children():
                widget.destroy()
            from vistas.ventana_login import VentanaLogin

            def al_iniciar_sesion(cuenta):
                self.root.deiconify()
                self.root.title(f"Sistema de Biblioteca — {cuenta['username']} ({cuenta['rol']})")
                VentanaPrincipal(self.root, cuenta)

            VentanaLogin(self.root, al_iniciar_sesion)