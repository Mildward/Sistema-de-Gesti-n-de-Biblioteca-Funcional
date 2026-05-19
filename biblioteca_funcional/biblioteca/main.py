"""
Sistema de Gestion de Biblioteca
Interfaz grafica con tkinter - disenio minimalista
Implementacion bajo el paradigma de programacion funcional
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modulos.libro import crear_libro, libro_a_str
from modulos.biblioteca import (
    agregar_libro, eliminar_libro, modificar_libro,
    buscar, inicializar, persistir, crear_datos_demo, obtener_por_id
)
from modulos.filtros import (
    aplicar_filtro, aplicar_filtros, por_autor, por_genero,
    por_anio, por_disponible, por_no_disponible, ordenar_por,
    estadisticas, valores_unicos, contar_por_campo
)
from modulos.persistencia import exportar_json, exportar_csv, generar_reporte_texto


# Paleta de colores minimalista
COLORES = {
    "fondo": "#F7F6F3",
    "fondo_alt": "#FFFFFF",
    "superficie": "#EDEDEA",
    "borde": "#DDDBD6",
    "texto_principal": "#1A1A18",
    "texto_secundario": "#6B6B66",
    "texto_terciario": "#9B9B96",
    "acento": "#2D5A27",
    "acento_hover": "#3A7232",
    "acento_claro": "#E8F0E7",
    "peligro": "#8B2020",
    "peligro_claro": "#F5ECEC",
}

FUENTES = {
    "normal": ("Helvetica", 11),
    "pequena": ("Helvetica", 10),
    "grande": ("Helvetica", 13),
    "titulo": ("Helvetica", 16, "bold"),
    "subtitulo": ("Helvetica", 12, "bold"),
    "mono": ("Courier", 10),
}


class AplicacionBiblioteca:
    """Clase principal de la interfaz grafica."""

    def __init__(self, raiz: tk.Tk):
        self.raiz = raiz
        self.coleccion = tuple()
        self.coleccion_vista = tuple()
        self.libro_seleccionado_id = None

        self._configurar_ventana()
        self._configurar_estilos()
        self._construir_interfaz()
        self._cargar_datos_iniciales()

    def _configurar_ventana(self):
        self.raiz.title("Biblioteca")
        self.raiz.geometry("1100x700")
        self.raiz.minsize(900, 580)
        self.raiz.configure(bg=COLORES["fondo"])

    def _configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")

        estilo.configure("TFrame", background=COLORES["fondo"])
        estilo.configure("Alt.TFrame", background=COLORES["fondo_alt"])
        estilo.configure("Superficie.TFrame", background=COLORES["superficie"])

        estilo.configure("TLabel",
                         background=COLORES["fondo"],
                         foreground=COLORES["texto_principal"],
                         font=FUENTES["normal"])

        estilo.configure("Secundario.TLabel",
                         background=COLORES["fondo"],
                         foreground=COLORES["texto_secundario"],
                         font=FUENTES["pequena"])

        estilo.configure("Titulo.TLabel",
                         background=COLORES["fondo"],
                         foreground=COLORES["texto_principal"],
                         font=FUENTES["titulo"])

        estilo.configure("Subtitulo.TLabel",
                         background=COLORES["fondo"],
                         foreground=COLORES["texto_principal"],
                         font=FUENTES["subtitulo"])

        estilo.configure("TEntry",
                         fieldbackground=COLORES["fondo_alt"],
                         foreground=COLORES["texto_principal"],
                         borderwidth=1,
                         relief="flat",
                         font=FUENTES["normal"],
                         padding=6)
        estilo.map("TEntry",
                   fieldbackground=[("focus", COLORES["fondo_alt"])],
                   bordercolor=[("focus", COLORES["acento"])])

        estilo.configure("TCombobox",
                         fieldbackground=COLORES["fondo_alt"],
                         foreground=COLORES["texto_principal"],
                         font=FUENTES["normal"])

        estilo.configure("Acento.TButton",
                         background=COLORES["acento"],
                         foreground=COLORES["fondo_alt"],
                         font=FUENTES["normal"],
                         borderwidth=0,
                         focusthickness=0,
                         padding=(14, 7))
        estilo.map("Acento.TButton",
                   background=[("active", COLORES["acento_hover"]),
                                ("pressed", COLORES["acento"])])

        estilo.configure("Neutro.TButton",
                         background=COLORES["superficie"],
                         foreground=COLORES["texto_principal"],
                         font=FUENTES["normal"],
                         borderwidth=0,
                         padding=(12, 7))
        estilo.map("Neutro.TButton",
                   background=[("active", COLORES["borde"])])

        estilo.configure("Peligro.TButton",
                         background=COLORES["peligro"],
                         foreground=COLORES["fondo_alt"],
                         font=FUENTES["normal"],
                         borderwidth=0,
                         padding=(12, 7))
        estilo.map("Peligro.TButton",
                   background=[("active", "#A02525")])

        estilo.configure("Treeview",
                         background=COLORES["fondo_alt"],
                         foreground=COLORES["texto_principal"],
                         rowheight=30,
                         fieldbackground=COLORES["fondo_alt"],
                         borderwidth=0,
                         font=FUENTES["normal"])
        estilo.configure("Treeview.Heading",
                         background=COLORES["superficie"],
                         foreground=COLORES["texto_secundario"],
                         relief="flat",
                         font=FUENTES["pequena"])
        estilo.map("Treeview",
                   background=[("selected", COLORES["acento_claro"])],
                   foreground=[("selected", COLORES["texto_principal"])])

        estilo.configure("TNotebook", background=COLORES["fondo"], borderwidth=0)
        estilo.configure("TNotebook.Tab",
                         background=COLORES["superficie"],
                         foreground=COLORES["texto_secundario"],
                         padding=(14, 6),
                         font=FUENTES["normal"])
        estilo.map("TNotebook.Tab",
                   background=[("selected", COLORES["fondo_alt"])],
                   foreground=[("selected", COLORES["texto_principal"])])

        estilo.configure("Horizontal.TSeparator", background=COLORES["borde"])

    def _construir_interfaz(self):
        # Encabezado
        encabezado = tk.Frame(self.raiz, bg=COLORES["fondo_alt"],
                              height=60, relief="flat")
        encabezado.pack(fill="x")
        encabezado.pack_propagate(False)

        tk.Label(encabezado, text="Biblioteca",
                 font=FUENTES["titulo"],
                 bg=COLORES["fondo_alt"],
                 fg=COLORES["texto_principal"]).pack(side="left", padx=24, pady=16)

        tk.Frame(encabezado, height=1, bg=COLORES["borde"]).pack(side="bottom", fill="x")

        # Contenido principal
        contenido = tk.Frame(self.raiz, bg=COLORES["fondo"])
        contenido.pack(fill="both", expand=True)

        # Panel izquierdo: formulario + filtros
        self.panel_izquierdo = tk.Frame(contenido, bg=COLORES["fondo"],
                                        width=320)
        self.panel_izquierdo.pack(side="left", fill="y", padx=(16, 8), pady=16)
        self.panel_izquierdo.pack_propagate(False)

        # Panel derecho: tabla de libros
        panel_derecho = tk.Frame(contenido, bg=COLORES["fondo"])
        panel_derecho.pack(side="left", fill="both", expand=True,
                           padx=(8, 16), pady=16)

        self._construir_panel_izquierdo()
        self._construir_panel_derecho(panel_derecho)

        # Barra de estado
        self._construir_barra_estado()

    def _construir_panel_izquierdo(self):
        nb = ttk.Notebook(self.panel_izquierdo)
        nb.pack(fill="both", expand=True)

        # Pestana: Gestion de libros
        frame_libro = ttk.Frame(nb)
        nb.add(frame_libro, text="Libro")
        self._construir_form_libro(frame_libro)

        # Pestana: Filtros y busqueda
        frame_filtros = ttk.Frame(nb)
        nb.add(frame_filtros, text="Filtros")
        self._construir_panel_filtros(frame_filtros)

        # Pestana: Exportar
        frame_export = ttk.Frame(nb)
        nb.add(frame_export, text="Exportar")
        self._construir_panel_exportar(frame_export)

    def _construir_form_libro(self, padre):
        p = tk.Frame(padre, bg=COLORES["fondo"])
        p.pack(fill="both", expand=True, padx=12, pady=12)

        campos = [
            ("titulo_var", "Titulo"),
            ("autor_var", "Autor"),
            ("anio_var", "Anio"),
            ("genero_var", "Genero"),
            ("isbn_var", "ISBN"),
        ]

        self.entradas = {}
        for attr, etiqueta in campos:
            setattr(self, attr, tk.StringVar())
            marco = tk.Frame(p, bg=COLORES["fondo"])
            marco.pack(fill="x", pady=4)
            tk.Label(marco, text=etiqueta,
                     font=FUENTES["pequena"],
                     bg=COLORES["fondo"],
                     fg=COLORES["texto_secundario"]).pack(anchor="w")
            entrada = ttk.Entry(marco, textvariable=getattr(self, attr))
            entrada.pack(fill="x", ipady=3)
            self.entradas[attr] = entrada

        # Disponible
        self.disponible_var = tk.BooleanVar(value=True)
        marco_disp = tk.Frame(p, bg=COLORES["fondo"])
        marco_disp.pack(fill="x", pady=6)
        tk.Checkbutton(marco_disp, text="Disponible",
                       variable=self.disponible_var,
                       bg=COLORES["fondo"],
                       fg=COLORES["texto_principal"],
                       activebackground=COLORES["fondo"],
                       font=FUENTES["normal"]).pack(anchor="w")

        sep = tk.Frame(p, height=1, bg=COLORES["borde"])
        sep.pack(fill="x", pady=10)

        # Botones
        ttk.Button(p, text="Agregar libro",
                   style="Acento.TButton",
                   command=self._accion_agregar).pack(fill="x", pady=2)
        ttk.Button(p, text="Actualizar seleccionado",
                   style="Neutro.TButton",
                   command=self._accion_actualizar).pack(fill="x", pady=2)
        ttk.Button(p, text="Limpiar formulario",
                   style="Neutro.TButton",
                   command=self._limpiar_formulario).pack(fill="x", pady=2)
        ttk.Button(p, text="Eliminar seleccionado",
                   style="Peligro.TButton",
                   command=self._accion_eliminar).pack(fill="x", pady=(12, 2))

    def _construir_panel_filtros(self, padre):
        p = tk.Frame(padre, bg=COLORES["fondo"])
        p.pack(fill="both", expand=True, padx=12, pady=12)

        # Busqueda general
        tk.Label(p, text="Busqueda general",
                 font=FUENTES["pequena"],
                 bg=COLORES["fondo"],
                 fg=COLORES["texto_secundario"]).pack(anchor="w")
        self.busqueda_var = tk.StringVar()
        self.busqueda_var.trace("w", lambda *_: self._aplicar_filtros())
        ttk.Entry(p, textvariable=self.busqueda_var).pack(fill="x", ipady=3, pady=(2, 10))

        sep1 = tk.Frame(p, height=1, bg=COLORES["borde"])
        sep1.pack(fill="x", pady=6)

        # Filtro por genero
        tk.Label(p, text="Genero",
                 font=FUENTES["pequena"],
                 bg=COLORES["fondo"],
                 fg=COLORES["texto_secundario"]).pack(anchor="w")
        self.filtro_genero_var = tk.StringVar(value="Todos")
        self.combo_genero = ttk.Combobox(p,
                                          textvariable=self.filtro_genero_var,
                                          state="readonly")
        self.combo_genero.pack(fill="x", pady=(2, 8))
        self.combo_genero.bind("<<ComboboxSelected>>", lambda _: self._aplicar_filtros())

        # Filtro por disponibilidad
        tk.Label(p, text="Disponibilidad",
                 font=FUENTES["pequena"],
                 bg=COLORES["fondo"],
                 fg=COLORES["texto_secundario"]).pack(anchor="w")
        self.filtro_disp_var = tk.StringVar(value="Todos")
        combo_disp = ttk.Combobox(p,
                                   textvariable=self.filtro_disp_var,
                                   values=["Todos", "Disponibles", "No disponibles"],
                                   state="readonly")
        combo_disp.pack(fill="x", pady=(2, 10))
        combo_disp.bind("<<ComboboxSelected>>", lambda _: self._aplicar_filtros())

        sep2 = tk.Frame(p, height=1, bg=COLORES["borde"])
        sep2.pack(fill="x", pady=6)

        # Ordenamiento
        tk.Label(p, text="Ordenar por",
                 font=FUENTES["pequena"],
                 bg=COLORES["fondo"],
                 fg=COLORES["texto_secundario"]).pack(anchor="w")
        self.orden_var = tk.StringVar(value="titulo")
        combo_orden = ttk.Combobox(p,
                                    textvariable=self.orden_var,
                                    values=["titulo", "autor", "anio", "genero"],
                                    state="readonly")
        combo_orden.pack(fill="x", pady=(2, 6))
        combo_orden.bind("<<ComboboxSelected>>", lambda _: self._aplicar_filtros())

        self.ascendente_var = tk.BooleanVar(value=True)
        tk.Checkbutton(p, text="Ascendente",
                       variable=self.ascendente_var,
                       bg=COLORES["fondo"],
                       fg=COLORES["texto_principal"],
                       activebackground=COLORES["fondo"],
                       font=FUENTES["normal"],
                       command=self._aplicar_filtros).pack(anchor="w")

        sep3 = tk.Frame(p, height=1, bg=COLORES["borde"])
        sep3.pack(fill="x", pady=10)

        ttk.Button(p, text="Limpiar filtros",
                   style="Neutro.TButton",
                   command=self._limpiar_filtros).pack(fill="x")

    def _construir_panel_exportar(self, padre):
        p = tk.Frame(padre, bg=COLORES["fondo"])
        p.pack(fill="both", expand=True, padx=12, pady=12)

        tk.Label(p, text="Exportar coleccion",
                 font=FUENTES["subtitulo"],
                 bg=COLORES["fondo"],
                 fg=COLORES["texto_principal"]).pack(anchor="w", pady=(0, 12))

        ttk.Button(p, text="Exportar como JSON",
                   style="Neutro.TButton",
                   command=self._exportar_json).pack(fill="x", pady=3)

        ttk.Button(p, text="Exportar como CSV",
                   style="Neutro.TButton",
                   command=self._exportar_csv).pack(fill="x", pady=3)

        sep = tk.Frame(p, height=1, bg=COLORES["borde"])
        sep.pack(fill="x", pady=12)

        tk.Label(p, text="Estadisticas",
                 font=FUENTES["subtitulo"],
                 bg=COLORES["fondo"],
                 fg=COLORES["texto_principal"]).pack(anchor="w", pady=(0, 8))

        self.frame_stats = tk.Frame(p, bg=COLORES["superficie"])
        self.frame_stats.pack(fill="x")

        sep2 = tk.Frame(p, height=1, bg=COLORES["borde"])
        sep2.pack(fill="x", pady=12)

        ttk.Button(p, text="Ver reporte completo",
                   style="Acento.TButton",
                   command=self._mostrar_reporte).pack(fill="x")

    def _construir_panel_derecho(self, padre):
        # Barra de herramientas
        barra = tk.Frame(padre, bg=COLORES["fondo"])
        barra.pack(fill="x", pady=(0, 8))

        self.label_conteo = tk.Label(barra,
                                      text="0 libros",
                                      font=FUENTES["subtitulo"],
                                      bg=COLORES["fondo"],
                                      fg=COLORES["texto_principal"])
        self.label_conteo.pack(side="left")

        # Tabla de libros
        marco_tabla = tk.Frame(padre, bg=COLORES["fondo"])
        marco_tabla.pack(fill="both", expand=True)

        columnas = ("titulo", "autor", "anio", "genero", "disponible")
        self.tabla = ttk.Treeview(marco_tabla,
                                   columns=columnas,
                                   show="headings",
                                   selectmode="browse")

        encabezados = {
            "titulo": ("Titulo", 260),
            "autor": ("Autor", 180),
            "anio": ("Anio", 60),
            "genero": ("Genero", 110),
            "disponible": ("Disponible", 90),
        }
        for col, (texto, ancho) in encabezados.items():
            self.tabla.heading(col, text=texto,
                               command=lambda c=col: self._ordenar_columna(c))
            self.tabla.column(col, width=ancho, minwidth=50)

        scroll_v = ttk.Scrollbar(marco_tabla, orient="vertical",
                                  command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll_v.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        scroll_v.pack(side="right", fill="y")

        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)

        # Etiqueta sin resultados
        self.label_vacio = tk.Label(padre,
                                     text="No se encontraron libros",
                                     font=FUENTES["normal"],
                                     bg=COLORES["fondo"],
                                     fg=COLORES["texto_terciario"])

    def _construir_barra_estado(self):
        barra = tk.Frame(self.raiz, bg=COLORES["superficie"], height=30)
        barra.pack(fill="x", side="bottom")
        barra.pack_propagate(False)

        tk.Frame(barra, height=1, bg=COLORES["borde"]).pack(fill="x", side="top")

        self.label_estado = tk.Label(barra,
                                      text="Sistema listo",
                                      font=FUENTES["pequena"],
                                      bg=COLORES["superficie"],
                                      fg=COLORES["texto_secundario"])
        self.label_estado.pack(side="left", padx=16, pady=6)

    # Acciones de la interfaz

    def _cargar_datos_iniciales(self):
        coleccion = inicializar()
        if not coleccion:
            coleccion = crear_datos_demo()
            persistir(coleccion)
            self._set_estado("Se cargaron datos de ejemplo")
        else:
            self._set_estado(f"Se cargaron {len(coleccion)} libros")
        self.coleccion = coleccion
        self._refrescar_vista()

    def _accion_agregar(self):
        datos = self._leer_formulario()
        if not datos:
            return
        nuevo = crear_libro(**datos)
        self.coleccion = agregar_libro(self.coleccion, nuevo)
        persistir(self.coleccion)
        self._limpiar_formulario()
        self._refrescar_vista()
        self._set_estado(f"Libro agregado: {nuevo.titulo}")

    def _accion_actualizar(self):
        if not self.libro_seleccionado_id:
            messagebox.showinfo("Aviso", "Seleccione un libro de la tabla primero")
            return
        datos = self._leer_formulario()
        if not datos:
            return
        self.coleccion = modificar_libro(self.coleccion,
                                          self.libro_seleccionado_id,
                                          **datos)
        persistir(self.coleccion)
        self._refrescar_vista()
        self._set_estado("Libro actualizado")

    def _accion_eliminar(self):
        if not self.libro_seleccionado_id:
            messagebox.showinfo("Aviso", "Seleccione un libro de la tabla primero")
            return
        libro = obtener_por_id(self.coleccion, self.libro_seleccionado_id)
        if not libro:
            return
        confirmar = messagebox.askyesno("Confirmar",
                                         f"Eliminar '{libro.titulo}'?")
        if confirmar:
            self.coleccion = eliminar_libro(self.coleccion, self.libro_seleccionado_id)
            persistir(self.coleccion)
            self.libro_seleccionado_id = None
            self._limpiar_formulario()
            self._refrescar_vista()
            self._set_estado("Libro eliminado")

    def _aplicar_filtros(self):
        resultado = self.coleccion

        termino = self.busqueda_var.get().strip()
        if termino:
            resultado = buscar(resultado, termino)

        genero = self.filtro_genero_var.get()
        if genero and genero != "Todos":
            resultado = aplicar_filtro(resultado, por_genero(genero))

        disp = self.filtro_disp_var.get()
        if disp == "Disponibles":
            resultado = aplicar_filtro(resultado, por_disponible())
        elif disp == "No disponibles":
            resultado = aplicar_filtro(resultado, por_no_disponible())

        campo_orden = self.orden_var.get() or "titulo"
        ascendente = self.ascendente_var.get()
        resultado = ordenar_por(resultado, campo_orden, ascendente)

        self.coleccion_vista = resultado
        self._poblar_tabla(resultado)

    def _limpiar_filtros(self):
        self.busqueda_var.set("")
        self.filtro_genero_var.set("Todos")
        self.filtro_disp_var.set("Todos")
        self.orden_var.set("titulo")
        self.ascendente_var.set(True)
        self._refrescar_vista()

    def _refrescar_vista(self):
        self._actualizar_combos_genero()
        self._actualizar_stats()
        self._aplicar_filtros()

    def _poblar_tabla(self, coleccion):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        for libro in coleccion:
            disponible = "Si" if libro.disponible else "No"
            self.tabla.insert("", "end",
                               iid=libro.id,
                               values=(libro.titulo, libro.autor,
                                       libro.anio, libro.genero,
                                       disponible))

        total = len(coleccion)
        self.label_conteo.config(text=f"{total} libro{'s' if total != 1 else ''}")

        if total == 0:
            self.label_vacio.place(relx=0.5, rely=0.5, anchor="center")
        else:
            self.label_vacio.place_forget()

    def _al_seleccionar(self, evento):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        libro_id = seleccion[0]
        libro = obtener_por_id(self.coleccion, libro_id)
        if not libro:
            return
        self.libro_seleccionado_id = libro_id
        self.titulo_var.set(libro.titulo)
        self.autor_var.set(libro.autor)
        self.anio_var.set(str(libro.anio))
        self.genero_var.set(libro.genero)
        self.isbn_var.set(libro.isbn)
        self.disponible_var.set(libro.disponible)

    def _leer_formulario(self):
        titulo = self.titulo_var.get().strip()
        autor = self.autor_var.get().strip()
        anio_str = self.anio_var.get().strip()
        genero = self.genero_var.get().strip()

        if not titulo:
            messagebox.showwarning("Campo requerido", "El titulo es obligatorio")
            return None
        if not autor:
            messagebox.showwarning("Campo requerido", "El autor es obligatorio")
            return None
        if not anio_str or not anio_str.isdigit():
            messagebox.showwarning("Campo invalido",
                                    "El anio debe ser un numero valido")
            return None

        return {
            "titulo": titulo,
            "autor": autor,
            "anio": int(anio_str),
            "genero": genero,
            "isbn": self.isbn_var.get().strip(),
            "disponible": self.disponible_var.get()
        }

    def _limpiar_formulario(self):
        for var_name in ["titulo_var", "autor_var", "anio_var",
                          "genero_var", "isbn_var"]:
            getattr(self, var_name).set("")
        self.disponible_var.set(True)
        self.libro_seleccionado_id = None

    def _actualizar_combos_genero(self):
        generos = ["Todos"] + list(valores_unicos(self.coleccion, "genero"))
        actual = self.filtro_genero_var.get()
        self.combo_genero.configure(values=generos)
        if actual not in generos:
            self.filtro_genero_var.set("Todos")

    def _actualizar_stats(self):
        stats = estadisticas(self.coleccion)
        for widget in self.frame_stats.winfo_children():
            widget.destroy()

        datos_stats = [
            ("Total", str(stats.get("total", 0))),
            ("Disponibles", str(stats.get("disponibles", 0))),
            ("No disponibles", str(stats.get("no_disponibles", 0))),
            ("Generos", str(stats.get("generos", 0))),
        ]
        for etiqueta, valor in datos_stats:
            fila = tk.Frame(self.frame_stats, bg=COLORES["superficie"])
            fila.pack(fill="x", padx=10, pady=2)
            tk.Label(fila, text=etiqueta,
                     font=FUENTES["pequena"],
                     bg=COLORES["superficie"],
                     fg=COLORES["texto_secundario"]).pack(side="left")
            tk.Label(fila, text=valor,
                     font=FUENTES["pequena"],
                     bg=COLORES["superficie"],
                     fg=COLORES["texto_principal"]).pack(side="right")

    def _ordenar_columna(self, columna):
        self.orden_var.set(columna)
        self.ascendente_var.set(not self.ascendente_var.get())
        self._aplicar_filtros()

    def _exportar_json(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("Archivo JSON", "*.json")],
            title="Guardar como JSON"
        )
        if ruta:
            coleccion = self.coleccion_vista if self.coleccion_vista else self.coleccion
            exito = exportar_json(coleccion, ruta)
            if exito:
                self._set_estado(f"Exportado a {os.path.basename(ruta)}")
            else:
                messagebox.showerror("Error", "No se pudo exportar el archivo")

    def _exportar_csv(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv")],
            title="Guardar como CSV"
        )
        if ruta:
            coleccion = self.coleccion_vista if self.coleccion_vista else self.coleccion
            exito = exportar_csv(coleccion, ruta)
            if exito:
                self._set_estado(f"Exportado a {os.path.basename(ruta)}")
            else:
                messagebox.showerror("Error", "No se pudo exportar el archivo")

    def _mostrar_reporte(self):
        stats = estadisticas(self.coleccion)
        texto = generar_reporte_texto(self.coleccion, stats)

        ventana = tk.Toplevel(self.raiz)
        ventana.title("Reporte de la biblioteca")
        ventana.geometry("700x500")
        ventana.configure(bg=COLORES["fondo"])

        tk.Label(ventana, text="Reporte",
                 font=FUENTES["subtitulo"],
                 bg=COLORES["fondo"],
                 fg=COLORES["texto_principal"]).pack(anchor="w", padx=20, pady=(16, 8))

        marco_texto = tk.Frame(ventana, bg=COLORES["fondo"])
        marco_texto.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        scroll = ttk.Scrollbar(marco_texto)
        scroll.pack(side="right", fill="y")

        area = tk.Text(marco_texto,
                       font=FUENTES["mono"],
                       bg=COLORES["fondo_alt"],
                       fg=COLORES["texto_principal"],
                       relief="flat",
                       wrap="none",
                       yscrollcommand=scroll.set,
                       padx=12, pady=10)
        area.pack(side="left", fill="both", expand=True)
        scroll.config(command=area.yview)
        area.insert("1.0", texto)
        area.configure(state="disabled")

        def guardar():
            ruta = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Texto", "*.txt")],
                title="Guardar reporte"
            )
            if ruta:
                with open(ruta, "w", encoding="utf-8") as f:
                    f.write(texto)

        ttk.Button(ventana, text="Guardar reporte",
                   style="Neutro.TButton",
                   command=guardar).pack(padx=20, pady=(0, 16))

    def _set_estado(self, mensaje: str):
        self.label_estado.config(text=mensaje)
        self.raiz.after(5000, lambda: self.label_estado.config(text=""))


def main():
    raiz = tk.Tk()
    app = AplicacionBiblioteca(raiz)
    raiz.mainloop()


if __name__ == "__main__":
    main()
