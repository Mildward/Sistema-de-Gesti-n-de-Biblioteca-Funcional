import tkinter as tk
from tkinter import ttk
from vistas.componentes import (COLORES, BotonPrimario, BotonPeligro,
                                BotonExito, TablaBase, BarraBusqueda, Mensaje)
from modulos import multas

class VentanaMultas(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORES["fondo"])
        self.pack(fill="both", expand=True)
        self.multa_seleccionada = None
        self._construir_ui()
        self._cargar_tabla()

    # ── UI ────────────────────────────────────────────────
    def _construir_ui(self):
        tk.Label(
            self,
            text   = "Gestión de Multas",
            font   = ("Segoe UI", 18, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(anchor="w", pady=(0, 16))

        frame_acciones = tk.Frame(self, bg=COLORES["fondo"])
        frame_acciones.pack(fill="x", pady=(0, 12))

        BotonExito(frame_acciones,    "Registrar pago",   self._registrar_pago).pack(side="left", padx=(0, 8))
        BotonPrimario(frame_acciones, "Solo pendientes",  self._filtrar_pendientes).pack(side="left", padx=(0, 8))
        BotonPeligro(frame_acciones,  "Todas",            self._cargar_tabla).pack(side="left")

        self.barra = BarraBusqueda(self, "Buscar por nombre o DNI...", self._buscar)
        self.barra.pack(fill="x", pady=(0, 12))

        columnas = ["ID", "Usuario", "DNI", "Título", "Monto", "Fecha generada", "Fecha pago", "Pagada"]
        self.tabla = TablaBase(self, columnas)
        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar)
        self.tabla.tag_configure("pendiente", background="#FADBD8")
        self.tabla.tag_configure("pagada",    background="#D5F5E3")

        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

        self.label_resumen = tk.Label(
            self,
            text   = "",
            font   = ("Segoe UI", 11),
            bg     = COLORES["fondo"],
            fg     = COLORES["peligro"]
        )
        self.label_resumen.pack(anchor="w", pady=(8, 0))

    # ── TABLA ─────────────────────────────────────────────
    def _cargar_tabla(self, datos=None):
        try:
            datos  = datos or multas.obtener_todas()
            campos = ["id_multa", "nombres", "dni", "titulo",
                      "monto", "fecha_gen", "fecha_pago", "pagada"]
            self.tabla.delete(*self.tabla.get_children())
            for fila in datos:
                valores = [fila.get(c, "") for c in campos]
                tag     = "pagada" if fila.get("pagada") == 1 else "pendiente"
                self.tabla.insert("", "end", values=valores, tags=(tag,))
            self._actualizar_resumen()
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _filtrar_pendientes(self):
        try:
            datos = multas.obtener_pendientes()
            self._cargar_tabla(datos)
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _buscar(self, texto):
        try:
            if texto and texto != "Buscar por nombre o DNI...":
                todos     = multas.obtener_todas()
                from modulos.filtros import filtrar_por_texto
                resultado = filtrar_por_texto(todos, "nombres", texto) + \
                            filtrar_por_texto(todos, "dni",     texto)
                self._cargar_tabla(resultado)
            else:
                self._cargar_tabla()
        except Exception as e:
            Mensaje.error("Error", str(e))

    def _seleccionar(self, event):
        seleccion = self.tabla.selection()
        if seleccion:
            valores = self.tabla.item(seleccion[0])["values"]
            self.multa_seleccionada = valores[0]

    def _actualizar_resumen(self):
        try:
            resumen = multas.resumen_general()
            self.label_resumen.config(
                text = f"Pendientes: {resumen['pendientes']}  |  "
                       f"Total por cobrar: S/. {resumen['monto_total']}  |  "
                       f"Total cobrado: S/. {resumen['monto_cobrado']}"
            )
        except Exception as e:
            self.label_resumen.config(text="Error al cargar resumen.")

    # ── ACCIONES ──────────────────────────────────────────
    def _registrar_pago(self):
        if not self.multa_seleccionada:
            Mensaje.error("Atención", "Selecciona una multa de la tabla.")
            return

        FormularioPago(self, self.multa_seleccionada, self._cargar_tabla)


# ── FORMULARIO PAGO ───────────────────────────────────────
class FormularioPago(tk.Toplevel):
    def __init__(self, parent, id_multa, callback):
        super().__init__(parent)
        self.id_multa = id_multa
        self.callback = callback
        self.title("Registrar pago")
        self.geometry("400x280")
        self.resizable(False, False)
        self.configure(bg=COLORES["fondo"])
        self.grab_set()
        self._construir_formulario()

    def _construir_formulario(self):
        tk.Label(
            self,
            text   = "Registrar pago de multa",
            font   = ("Segoe UI", 14, "bold"),
            bg     = COLORES["fondo"],
            fg     = COLORES["texto"]
        ).pack(pady=(20, 16))

        frame = tk.Frame(self, bg=COLORES["fondo"])
        frame.pack(padx=32, fill="x")

        try:
            multa = multas.obtener_por_id(self.id_multa)
            tk.Label(
                frame,
                text   = f"Monto a cobrar: S/. {multa['monto']}",
                font   = ("Segoe UI", 13, "bold"),
                bg     = COLORES["fondo"],
                fg     = COLORES["peligro"]
            ).pack(anchor="w", pady=(0, 16))
        except Exception as e:
            Mensaje.error("Error", str(e))
            self.destroy()
            return

        tk.Label(frame, text="Observaciones (opcional)", font=("Segoe UI", 10),
                 bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w").pack(fill="x", pady=(0, 4))

        self.entry_obs = tk.Entry(
            frame,
            font   = ("Segoe UI", 11),
            relief = "flat",
            bg     = COLORES["blanco"],
            fg     = COLORES["texto"]
        )
        self.entry_obs.pack(fill="x", ipady=6)

        BotonExito(self, "Confirmar pago", self._guardar).pack(pady=20)

    def _guardar(self):
        try:
            obs = self.entry_obs.get() or None
            multas.registrar_pago(self.id_multa, obs)
            Mensaje.exito("Éxito", "Pago registrado correctamente.")
            self.callback()
            self.destroy()
        except Exception as e:
            Mensaje.error("Error", str(e))