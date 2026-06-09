import tkinter as tk
from tkinter import ttk
from vistas.componentes import (COLORES, TablaBase, Mensaje)
from modulos import prestamos
from modulos import multas

class VentanaMisPrestamos(tk.Frame):
    def __init__(self, parent, cuenta):
        super().__init__(parent, bg=COLORES["fondo"])
        self.pack(fill="both", expand=True)
        self.cuenta     = cuenta
        self.id_usuario = cuenta.get("id_usuario")
        self._construir_ui()
        self._cargar_datos()

    # ── UI ────────────────────────────────────────────────
    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Mis Préstamos",
            font   = ("Segoe UI", 18, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(anchor="w", pady=(0, 4))

        nombre = self.cuenta.get("nombres") or self.cuenta.get("username")
        tk.Label(
            self,
            text   = f"Historial de préstamos de {nombre}",
            font   = ("Segoe UI", 10),
            bg     = COLORES["fondo"],
            fg     = COLORES["gris_claro"]
        ).pack(anchor="w", pady=(0, 16))

        # Tarjetas resumen
        self.frame_resumen = tk.Frame(self, bg=COLORES["fondo"])
        self.frame_resumen.pack(fill="x", pady=(0, 16))

        # Tabla préstamos
        tk.Label(
            self,
            text   = "Préstamos",
            font   = ("Segoe UI", 13, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(anchor="w", pady=(0, 8))

        columnas = ["Título", "Fecha préstamo", "Fecha límite", "Devolución", "Estado"]
        self.tabla_prestamos = TablaBase(self, columnas)
        self.tabla_prestamos.pack(fill="both", expand=True)
        self.tabla_prestamos.tag_configure("vencido",  background="#FADBD8")
        self.tabla_prestamos.tag_configure("devuelto", background="#D5F5E3")
        self.tabla_prestamos.tag_configure("activo",   background="#D6EAF8")

        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tabla_prestamos.yview)
        self.tabla_prestamos.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

        # Tabla multas
        tk.Label(
            self,
            text   = "Mis multas",
            font   = ("Segoe UI", 13, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(anchor="w", pady=(16, 8))

        columnas_multas = ["Título", "Monto", "Fecha generada", "Pagada"]
        self.tabla_multas = TablaBase(self, columnas_multas)
        self.tabla_multas.pack(fill="x")
        self.tabla_multas.tag_configure("pendiente", background="#FADBD8")
        self.tabla_multas.tag_configure("pagada",    background="#D5F5E3")

    # ── DATOS ─────────────────────────────────────────────
    def _cargar_datos(self):
        if not self.id_usuario:
            Mensaje.error(
                "Sin usuario vinculado",
                "Esta cuenta no tiene un usuario de biblioteca vinculado.\n"
                "Contacta al administrador."
            )
            return

        self._cargar_prestamos()
        self._cargar_multas()
        self._cargar_resumen()

    def _cargar_prestamos(self):
        try:
            datos  = prestamos.obtener_por_usuario(self.id_usuario)
            campos = ["titulo", "fecha_prestamo", "fecha_limite", "fecha_devol", "estado"]
            self.tabla_prestamos.delete(*self.tabla_prestamos.get_children())
            for fila in datos:
                valores = [fila.get(c, "") for c in campos]
                estado  = fila.get("estado", "")
                tag     = estado if estado in ("vencido", "devuelto", "activo") else "par"
                self.tabla_prestamos.insert("", "end", values=valores, tags=(tag,))
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _cargar_multas(self):
        try:
            datos  = multas.obtener_por_usuario(self.id_usuario)
            campos = ["titulo", "monto", "fecha_gen", "pagada"]
            self.tabla_multas.delete(*self.tabla_multas.get_children())
            for fila in datos:
                valores = [fila.get(c, "") for c in campos]
                tag     = "pagada" if fila.get("pagada") == 1 else "pendiente"
                self.tabla_multas.insert("", "end", values=valores, tags=(tag,))
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _cargar_resumen(self):
        try:
            total_multa = multas.total_pendiente_usuario(self.id_usuario)
            datos_res   = [
                ("Multa pendiente",  f"S/. {total_multa}", COLORES["peligro"]),
            ]
            for titulo, valor, color in datos_res:
                frame = tk.Frame(
                    self.frame_resumen,
                    bg     = color,
                    padx   = 20,
                    pady   = 10
                )
                frame.pack(side="left", padx=(0, 12))
                tk.Label(frame, text=valor, font=("Segoe UI", 20, "bold"),
                         bg=color, fg=COLORES["blanco"]).pack()
                tk.Label(frame, text=titulo, font=("Segoe UI", 9),
                         bg=color, fg=COLORES["blanco"]).pack()
        except Exception as e:
            Mensaje.error("Error", str(e))