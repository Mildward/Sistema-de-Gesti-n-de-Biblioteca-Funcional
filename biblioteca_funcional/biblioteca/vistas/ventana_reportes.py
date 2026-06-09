import tkinter as tk
from tkinter import ttk
from vistas.componentes import (COLORES, BotonPrimario, BotonExito,
                                TablaBase, Mensaje)
from modulos import reportes

class VentanaReportes(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORES["fondo"])
        self.pack(fill="both", expand=True)
        self._construir_ui()
        self._mostrar_libros_mas_prestados()

    # ── UI ────────────────────────────────────────────────
    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Reportes y Estadísticas",
            font   = ("Segoe UI", 18, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(anchor="w", pady=(0, 16))

        frame_botones = tk.Frame(self, bg=COLORES["fondo"])
        frame_botones.pack(fill="x", pady=(0, 16))

        BotonPrimario(frame_botones, "Libros más prestados",
                      self._mostrar_libros_mas_prestados).pack(side="left", padx=(0, 8))
        BotonPrimario(frame_botones, "Usuarios activos",
                      self._mostrar_usuarios_activos).pack(side="left", padx=(0, 8))
        BotonPrimario(frame_botones, "Libros por categoría",
                      self._mostrar_por_categoria).pack(side="left", padx=(0, 8))
        BotonPrimario(frame_botones, "Préstamos por mes",
                      self._mostrar_por_mes).pack(side="left", padx=(0, 8))
        BotonExito(frame_botones,    "Exportar CSV",
                      self._exportar).pack(side="right")
        BotonPrimario(frame_botones, "Análisis de entropía",
              self._mostrar_entropia).pack(side="left", padx=(0, 8))

        self.label_titulo = tk.Label(
            self,
            text   = "",
            font   = ("Segoe UI", 13, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        )
        self.label_titulo.pack(anchor="w", pady=(0, 8))

        self.frame_tabla = tk.Frame(self, bg=COLORES["fondo"])
        self.frame_tabla.pack(fill="both", expand=True)

        self.datos_actuales = []
        self.nombre_reporte = ""

    # ── REPORTES ──────────────────────────────────────────
    def _limpiar_tabla(self):
        for widget in self.frame_tabla.winfo_children():
            widget.destroy()

    def _mostrar_libros_mas_prestados(self):
        try:
            self._limpiar_tabla()
            self.datos_actuales = reportes.libros_mas_prestados(10)
            self.nombre_reporte = "libros_mas_prestados"
            self.label_titulo.config(text="Top 10 — Libros más prestados")

            columnas = ["Título", "Autor", "Total préstamos"]
            tabla    = TablaBase(self.frame_tabla, columnas)
            tabla.pack(fill="both", expand=True)
            campos = ["titulo", "autor", "total_prestamos"]
            tabla.cargar(self.datos_actuales, campos)
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _mostrar_usuarios_activos(self):
        try:
            self._limpiar_tabla()
            self.datos_actuales = reportes.usuarios_con_mas_prestamos(10)
            self.nombre_reporte = "usuarios_mas_activos"
            self.label_titulo.config(text="Top 10 — Usuarios con más préstamos")

            columnas = ["Nombres", "Apellidos", "DNI", "Total préstamos"]
            tabla    = TablaBase(self.frame_tabla, columnas)
            tabla.pack(fill="both", expand=True)
            campos = ["nombres", "apellidos", "dni", "total_prestamos"]
            tabla.cargar(self.datos_actuales, campos)
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _mostrar_por_categoria(self):
        try:
            self._limpiar_tabla()
            self.datos_actuales = reportes.libros_por_categoria()
            self.nombre_reporte = "libros_por_categoria"
            self.label_titulo.config(text="Libros por categoría")

            columnas = ["Categoría", "Total libros"]
            tabla    = TablaBase(self.frame_tabla, columnas)
            tabla.pack(fill="both", expand=True)
            campos = ["nombre", "total"]
            tabla.cargar(self.datos_actuales, campos)
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _mostrar_por_mes(self):
        try:
            self._limpiar_tabla()
            self.datos_actuales = reportes.prestamos_por_mes()
            self.nombre_reporte = "prestamos_por_mes"
            self.label_titulo.config(text="Préstamos registrados por mes")

            columnas = ["Mes", "Total préstamos"]
            tabla    = TablaBase(self.frame_tabla, columnas)
            tabla.pack(fill="both", expand=True)
            campos = ["mes", "total"]
            tabla.cargar(self.datos_actuales, campos)
        except Exception as e:
            Mensaje.error("Error", str(e))
    
    def _mostrar_entropia(self):
        try:
           self._limpiar_tabla()

           from modulos.entropia import reporte_entropia_completo
           reporte = reporte_entropia_completo()

           self.label_titulo.config(text="Análisis de entropía de Shannon")

           for clave, titulo in [
            ("categorias", "Entropía por categoría"),
            ("usuarios", "Entropía por actividad de usuarios"),
            ("estados", "Entropía por estados de préstamos")
           ]:
              datos = reporte[clave]

              tk.Label(
                self.frame_tabla,
                text=titulo,
                font=("Segoe UI", 12, "bold"),
                bg=COLORES["fondo"],
                fg=COLORES["texto"]
              ).pack(anchor="w", pady=(12, 2))

              tk.Label(
                self.frame_tabla,
                text=(
                    f"H = {datos['entropia']} bits   |   "
                    f"H_max = {datos['entropia_max']} bits   |   "
                    f"Uniformidad = {datos['uniformidad']}%   |   "
                    f"{datos['interpretacion']}"
                ),
                font=("Segoe UI", 10),
                bg=COLORES["fondo"],
                fg=COLORES["secundario"]
              ).pack(anchor="w", pady=(0, 6))
        except Exception as e:
         Mensaje.error("Error", str(e))


    # ── EXPORTAR ──────────────────────────────────────────
    def _exportar(self):
        if not self.datos_actuales:
            Mensaje.error("Atención", "Carga un reporte antes de exportar.")
            return
        try:
            archivo = reportes.exportar_csv(self.datos_actuales, self.nombre_reporte)
            Mensaje.exito("Exportado", f"Archivo guardado en:\n{archivo}")
        except Exception as e:
            Mensaje.error("Error", str(e))