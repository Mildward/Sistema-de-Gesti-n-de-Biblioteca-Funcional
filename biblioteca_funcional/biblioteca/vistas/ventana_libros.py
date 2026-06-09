import tkinter as tk
from tkinter import ttk, simpledialog
from vistas.componentes import (COLORES, BotonPrimario, BotonPeligro,
                                BotonExito, TablaBase, BarraBusqueda, Mensaje)
from modulos import libros

class VentanaLibros(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORES["fondo"])
        self.pack(fill="both", expand=True)
        self.libro_seleccionado = None
        self._construir_ui()
        self._cargar_tabla()

    # ── UI ────────────────────────────────────────────────
    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Gestión de Libros",
            font   = ("Segoe UI", 18, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(anchor="w", pady=(0, 16))

        frame_acciones = tk.Frame(self, bg=COLORES["fondo"])
        frame_acciones.pack(fill="x", pady=(0, 12))

        BotonExito(frame_acciones,    "Nuevo libro",  self._abrir_formulario).pack(side="left", padx=(0, 8))
        BotonPrimario(frame_acciones, "Editar",       self._editar).pack(side="left", padx=(0, 8))
        BotonPeligro(frame_acciones,  "Eliminar",     self._eliminar).pack(side="left")

        self.barra = BarraBusqueda(self, "Buscar por título, autor o ISBN...", self._buscar)
        self.barra.pack(fill="x", pady=(0, 12))

        columnas = ["ID", "ISBN", "Título", "Autor", "Editorial", "Año", "Stock total", "Disponible"]
        self.tabla = TablaBase(self, columnas)
        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar)

        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

    # ── TABLA ─────────────────────────────────────────────
    def _cargar_tabla(self, datos=None):
        try:
            datos = datos or libros.obtener_todos()
            campos = ["id_libro", "isbn", "titulo", "autor",
                      "editorial", "anio_pub", "stock_total", "stock_disp"]
            self.tabla.cargar(datos, campos)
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

    def _seleccionar(self, event):
        seleccion = self.tabla.selection()
        if seleccion:
            valores = self.tabla.item(seleccion[0])["values"]
            self.libro_seleccionado = valores[0]

    # ── CRUD ──────────────────────────────────────────────
    def _abrir_formulario(self, id_libro=None):
        FormularioLibro(self, id_libro, self._cargar_tabla)

    def _editar(self):
        if not self.libro_seleccionado:
            Mensaje.error("Atención", "Selecciona un libro de la tabla.")
            return
        self._abrir_formulario(self.libro_seleccionado)

    def _eliminar(self):
        if not self.libro_seleccionado:
            Mensaje.error("Atención", "Selecciona un libro de la tabla.")
            return
        if Mensaje.confirmar("Eliminar", "¿Deseas eliminar este libro?"):
            try:
                libros.eliminar(self.libro_seleccionado)
                Mensaje.exito("Éxito", "Libro eliminado correctamente.")
                self.libro_seleccionado = None
                self._cargar_tabla()
            except Exception as e:
                Mensaje.error("Error", str(e))


# ── FORMULARIO ────────────────────────────────────────────
class FormularioLibro(tk.Toplevel):
    def __init__(self, parent, id_libro, callback):
        super().__init__(parent)
        self.id_libro = id_libro
        self.callback = callback
        self.title("Nuevo libro" if not id_libro else "Editar libro")
        self.geometry("480x500")
        self.resizable(False, False)
        self.configure(bg=COLORES["fondo"])
        self.grab_set()
        self.campos = {}
        self._construir_formulario()
        if id_libro:
            self._cargar_datos()

    def _construir_formulario(self):
        tk.Label(
            self,
            text   = "Nuevo libro" if not self.id_libro else "Editar libro",
            font   = ("Segoe UI", 15, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(pady=(20, 16))

        frame = tk.Frame(self, bg=COLORES["fondo"])
        frame.pack(padx=32, fill="x")

        definiciones = [
            ("isbn",       "ISBN"),
            ("titulo",     "Título"),
            ("autor",      "Autor"),
            ("editorial",  "Editorial"),
            ("anio_pub",   "Año de publicación"),
            ("num_paginas","Número de páginas"),
            ("stock",      "Stock"),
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

        if self.id_libro:
            self.campos["isbn"].config(state="disabled")
            self.campos["stock"].config(state="disabled")

        BotonExito(self, "Guardar", self._guardar).pack(pady=20)

    def _cargar_datos(self):
        try:
            libro = libros.obtener_por_id(self.id_libro)
            self.campos["isbn"].config(state="normal")
            self.campos["isbn"].insert(0, libro["isbn"])
            self.campos["isbn"].config(state="disabled")
            self.campos["titulo"].insert(0,      libro["titulo"])
            self.campos["autor"].insert(0,       libro["autor"])
            self.campos["editorial"].insert(0,   libro.get("editorial", ""))
            self.campos["anio_pub"].insert(0,    libro.get("anio_pub", ""))
            self.campos["num_paginas"].insert(0, libro.get("num_paginas", ""))
        except Exception as e:
            Mensaje.error("Error", str(e))
            self.destroy()

    def _guardar(self):
        try:
            if self.id_libro:
                libros.actualizar(
                    self.id_libro,
                    self.campos["titulo"].get(),
                    self.campos["autor"].get(),
                    self.campos["editorial"].get(),
                    int(self.campos["anio_pub"].get()),
                    int(self.campos["num_paginas"].get())
                )
            else:
                libros.registrar(
                    self.campos["isbn"].get(),
                    self.campos["titulo"].get(),
                    self.campos["autor"].get(),
                    self.campos["editorial"].get(),
                    int(self.campos["anio_pub"].get()),
                    int(self.campos["num_paginas"].get()),
                    int(self.campos["stock"].get())
                )
            Mensaje.exito("Éxito", "Libro guardado correctamente.")
            self.callback()
            self.destroy()
        except Exception as e:
            Mensaje.error("Error", str(e))