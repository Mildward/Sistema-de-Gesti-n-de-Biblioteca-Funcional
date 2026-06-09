import tkinter as tk
from tkinter import ttk
from vistas.componentes import (COLORES, BarraBusqueda, TablaBase, Mensaje)
from modulos import libros
from modulos.filtros import filtrar_disponibles

class VentanaCatalogo(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORES["fondo"])
        self.pack(fill="both", expand=True)
        self._construir_ui()
        self._cargar_tabla()

    # ── UI ────────────────────────────────────────────────
    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Catálogo de Libros",
            font   = ("Segoe UI", 18, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            self,
            text   = "Consulta los libros disponibles en la biblioteca.",
            font   = ("Segoe UI", 10),
            bg     = COLORES["fondo"],
            fg     = COLORES["gris_claro"]
        ).pack(anchor="w", pady=(0, 16))

        frame_filtros = tk.Frame(self, bg=COLORES["fondo"])
        frame_filtros.pack(fill="x", pady=(0, 12))

        self.barra = BarraBusqueda(
            frame_filtros,
            "Buscar por título, autor o ISBN...",
            self._buscar
        )
        self.barra.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self.var_solo_disponibles = tk.BooleanVar(value=False)
        tk.Checkbutton(
            frame_filtros,
            text     = "Solo disponibles",
            variable = self.var_solo_disponibles,
            command  = self._cargar_tabla,
            bg       = COLORES["fondo"],
            fg       = COLORES["texto"],
            font     = ("Segoe UI", 10),
            cursor   = "hand2"
        ).pack(side="left")

        columnas = ["ISBN", "Título", "Autor", "Editorial", "Año", "Disponibles"]
        self.tabla = TablaBase(self, columnas)
        self.tabla.pack(fill="both", expand=True)

        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

        self.label_total = tk.Label(
            self,
            text   = "",
            font   = ("Segoe UI", 10),
            bg     = COLORES["fondo"],
            fg     = COLORES["gris_claro"]
        )
        self.label_total.pack(anchor="w", pady=(8, 0))

    # ── TABLA ─────────────────────────────────────────────
    def _cargar_tabla(self, datos=None):
        try:
            datos = datos or libros.obtener_todos()

            if self.var_solo_disponibles.get():
                datos = filtrar_disponibles(datos)

            campos = ["isbn", "titulo", "autor", "editorial", "anio_pub", "stock_disp"]
            self.tabla.delete(*self.tabla.get_children())

            for i, fila in enumerate(datos):
                valores = [fila.get(c, "") for c in campos]
                if fila.get("stock_disp", 0) == 0:
                    tag = "agotado"
                else:
                    tag = "par" if i % 2 == 0 else "impar"
                self.tabla.insert("", "end", values=valores, tags=(tag,))

            self.tabla.tag_configure("agotado", background="#FADBD8")
            self.label_total.config(text=f"{len(datos)} libro(s) encontrado(s).")

        except Exception as e:
            Mensaje.error("Error", str(e))

    def _buscar(self, texto):
        try:
            if texto and texto != "Buscar por título, autor o ISBN...":
                resultado = libros.buscar(texto)
            else:
                resultado = libros.obtener_todos()
            self._cargar_tabla(resultado)
        except Exception as e:
            Mensaje.error("Error", str(e))