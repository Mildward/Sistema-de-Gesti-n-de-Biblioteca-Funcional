import tkinter as tk
from tkinter import ttk
from vistas.componentes import (COLORES, BotonPrimario, BotonPeligro,
                                BotonExito, TablaBase, BarraBusqueda, Mensaje)
from modulos import prestamos
from modulos import libros
from modulos import usuarios

class VentanaPrestamos(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORES["fondo"])
        self.pack(fill="both", expand=True)
        self.prestamo_seleccionado = None
        self._construir_ui()
        self._cargar_tabla()

    # ── UI ────────────────────────────────────────────────
    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Gestión de Préstamos",
            font   = ("Segoe UI", 18, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(anchor="w", pady=(0, 16))

        frame_acciones = tk.Frame(self, bg=COLORES["fondo"])
        frame_acciones.pack(fill="x", pady=(0, 12))

        BotonExito(frame_acciones,    "Nuevo préstamo", self._abrir_formulario).pack(side="left", padx=(0, 8))
        BotonPrimario(frame_acciones, "Registrar devolución", self._devolver).pack(side="left", padx=(0, 8))
        BotonPrimario(frame_acciones, "Solo activos",   self._filtrar_activos).pack(side="left", padx=(0, 8))
        BotonPeligro(frame_acciones,  "Todos",          self._cargar_tabla).pack(side="left")

        self.barra = BarraBusqueda(self, "Buscar por título o usuario...", self._buscar)
        self.barra.pack(fill="x", pady=(0, 12))

        columnas = ["ID", "Usuario", "DNI", "Título", "Fecha préstamo", "Fecha límite", "Devolución", "Estado"]
        self.tabla = TablaBase(self, columnas)
        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar)
        self.tabla.tag_configure("vencido",  background="#FADBD8")
        self.tabla.tag_configure("devuelto", background="#D5F5E3")
        self.tabla.tag_configure("activo",   background="#D6EAF8")

        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

    # ── TABLA ─────────────────────────────────────────────
    def _cargar_tabla(self, datos=None):
        try:
            datos  = datos or prestamos.obtener_todos()
            campos = ["id_prestamo", "nombres", "dni", "titulo",
                      "fecha_prestamo", "fecha_limite", "fecha_devol", "estado"]
            self.tabla.delete(*self.tabla.get_children())
            for i, fila in enumerate(datos):
                valores = [fila.get(c, "") for c in campos]
                estado  = fila.get("estado", "")
                tag     = estado if estado in ("vencido", "devuelto", "activo") else "par"
                self.tabla.insert("", "end", values=valores, tags=(tag,))
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _filtrar_activos(self):
        try:
            datos = prestamos.obtener_activos()
            self._cargar_tabla(datos)
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _buscar(self, texto):
        try:
            if texto and texto != "Buscar por título o usuario...":
                todos     = prestamos.obtener_todos()
                from modulos.filtros import filtrar_por_texto
                resultado = filtrar_por_texto(todos, "titulo", texto) + \
                            filtrar_por_texto(todos, "nombres", texto)
                self._cargar_tabla(resultado)
            else:
                self._cargar_tabla()
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _seleccionar(self, event):
        seleccion = self.tabla.selection()
        if seleccion:
            valores = self.tabla.item(seleccion[0])["values"]
            self.prestamo_seleccionado = valores[0]

    # ── ACCIONES ──────────────────────────────────────────
    def _abrir_formulario(self):
        FormularioPrestamo(self, self._cargar_tabla)

    def _devolver(self):
        if not self.prestamo_seleccionado:
            Mensaje.error("Atención", "Selecciona un préstamo de la tabla.")
            return
        if Mensaje.confirmar("Devolución", "¿Confirmas la devolución de este libro?"):
            try:
                prestamos.devolver(self.prestamo_seleccionado)
                Mensaje.exito("Éxito", "Devolución registrada correctamente.")
                self.prestamo_seleccionado = None
                self._cargar_tabla()
            except Exception as e:
                Mensaje.error("Error", str(e))


# ── FORMULARIO ────────────────────────────────────────────
class FormularioPrestamo(tk.Toplevel):
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.title("Nuevo préstamo")
        self.geometry("480x420")
        self.resizable(False, False)
        self.configure(bg=COLORES["fondo"])
        self.grab_set()
        self._construir_formulario()

    def _construir_formulario(self):
        tk.Label(
            self,
            text   = "Registrar préstamo",
            font   = ("Segoe UI", 15, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(pady=(20, 16))

        frame = tk.Frame(self, bg=COLORES["fondo"])
        frame.pack(padx=32, fill="x")

        # Usuario
        tk.Label(frame, text="DNI del usuario", font=("Segoe UI", 10),
                 bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w").pack(fill="x", pady=(8, 2))
        self.entry_dni = tk.Entry(frame, font=("Segoe UI", 11),
                                  relief="flat", bg=COLORES["blanco"], fg=COLORES["texto"])
        self.entry_dni.pack(fill="x", ipady=6)

        self.label_usuario = tk.Label(frame, text="", font=("Segoe UI", 9),
                                       bg=COLORES["fondo"], fg=COLORES["exito"])
        self.label_usuario.pack(anchor="w")
        BotonPrimario(frame, "Buscar usuario", self._buscar_usuario).pack(anchor="w", pady=(4, 12))

        # Libro
        tk.Label(frame, text="ISBN del libro", font=("Segoe UI", 10),
                 bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w").pack(fill="x", pady=(8, 2))
        self.entry_isbn = tk.Entry(frame, font=("Segoe UI", 11),
                                   relief="flat", bg=COLORES["blanco"], fg=COLORES["texto"])
        self.entry_isbn.pack(fill="x", ipady=6)

        self.label_libro = tk.Label(frame, text="", font=("Segoe UI", 9),
                                     bg=COLORES["fondo"], fg=COLORES["exito"])
        self.label_libro.pack(anchor="w")
        BotonPrimario(frame, "Buscar libro", self._buscar_libro).pack(anchor="w", pady=(4, 12))

        self.id_usuario_encontrado = None
        self.id_libro_encontrado   = None

        BotonExito(self, "Confirmar préstamo", self._guardar).pack(pady=16)

    def _buscar_usuario(self):
        try:
            dni     = self.entry_dni.get().strip()
            usuario = usuarios.obtener_por_dni(dni)
            self.id_usuario_encontrado = usuario["id_usuario"]
            self.label_usuario.config(
                text = f"✓ {usuario['nombres']} {usuario['apellidos']}",
                fg   = COLORES["exito"]
            )
        except Exception as e:
            self.id_usuario_encontrado = None
            self.label_usuario.config(text=str(e), fg=COLORES["peligro"])

    def _buscar_libro(self):
        try:
            isbn  = self.entry_isbn.get().strip()
            libro = libros.obtener_por_isbn(isbn)
            self.id_libro_encontrado = libro["id_libro"]
            self.label_libro.config(
                text = f"✓ {libro['titulo']} — Stock: {libro['stock_disp']}",
                fg   = COLORES["exito"]
            )
        except Exception as e:
            self.id_libro_encontrado = None
            self.label_libro.config(text=str(e), fg=COLORES["peligro"])

    def _guardar(self):
        if not self.id_usuario_encontrado:
            Mensaje.error("Atención", "Busca y verifica el usuario primero.")
            return
        if not self.id_libro_encontrado:
            Mensaje.error("Atención", "Busca y verifica el libro primero.")
            return
        try:
            prestamos.registrar(self.id_usuario_encontrado, self.id_libro_encontrado)
            Mensaje.exito("Éxito", "Préstamo registrado correctamente.")
            self.callback()
            self.destroy()
        except Exception as e:
            Mensaje.error("Error", str(e))