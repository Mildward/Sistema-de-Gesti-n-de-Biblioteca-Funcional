import tkinter as tk
from tkinter import ttk

# ── COLORES DEL SISTEMA ───────────────────────────────────
COLORES = {
    "primario"   : "#2C3E50",
    "secundario" : "#3498DB",
    "exito"      : "#27AE60",
    "peligro"    : "#E74C3C",
    "advertencia": "#F39C12",
    "fondo"      : "#ECF0F1",
    "texto"      : "#2C3E50",
    "blanco"     : "#FFFFFF",
    "gris_claro" : "#BDC3C7"
}

# ── BOTONES ───────────────────────────────────────────────
class BotonPrimario(tk.Button):
    def __init__(self, parent, texto, comando, **kwargs):
        super().__init__(
            parent,
            text       = texto,
            command    = comando,
            bg         = COLORES["secundario"],
            fg         = COLORES["blanco"],
            font       = ("Segoe UI", 10, "bold"),
            relief     = "flat",
            padx       = 16,
            pady       = 8,
            cursor     = "hand2",
            **kwargs
        )
        self.bind("<Enter>", lambda e: self.config(bg="#2980B9"))
        self.bind("<Leave>", lambda e: self.config(bg=COLORES["secundario"]))

class BotonPeligro(tk.Button):
    def __init__(self, parent, texto, comando, **kwargs):
        super().__init__(
            parent,
            text       = texto,
            command    = comando,
            bg         = COLORES["peligro"],
            fg         = COLORES["blanco"],
            font       = ("Segoe UI", 10, "bold"),
            relief     = "flat",
            padx       = 16,
            pady       = 8,
            cursor     = "hand2",
            **kwargs
        )
        self.bind("<Enter>", lambda e: self.config(bg="#C0392B"))
        self.bind("<Leave>", lambda e: self.config(bg=COLORES["peligro"]))

class BotonExito(tk.Button):
    def __init__(self, parent, texto, comando, **kwargs):
        super().__init__(
            parent,
            text       = texto,
            command    = comando,
            bg         = COLORES["exito"],
            fg         = COLORES["blanco"],
            font       = ("Segoe UI", 10, "bold"),
            relief     = "flat",
            padx       = 16,
            pady       = 8,
            cursor     = "hand2",
            **kwargs
        )
        self.bind("<Enter>", lambda e: self.config(bg="#219A52"))
        self.bind("<Leave>", lambda e: self.config(bg=COLORES["exito"]))

# ── TABLA ─────────────────────────────────────────────────
class TablaBase(ttk.Treeview):
    def __init__(self, parent, columnas: list, **kwargs):
        super().__init__(parent, columns=columnas, show="headings", **kwargs)

        estilo = ttk.Style()
        estilo.configure("Treeview",
            background    = COLORES["blanco"],
            foreground    = COLORES["texto"],
            rowheight     = 28,
            fieldbackground= COLORES["blanco"],
            font          = ("Segoe UI", 10)
        )
        estilo.configure("Treeview.Heading",
            background    = COLORES["primario"],
            foreground    = COLORES["blanco"],
            font          = ("Segoe UI", 10, "bold"),
            relief        = "flat"
        )
        estilo.map("Treeview", background=[("selected", COLORES["secundario"])])

        for col in columnas:
            self.heading(col, text=col.replace("_", " ").title())
            self.column(col,  anchor="center", width=120)

        self.tag_configure("par",   background="#F8F9FA")
        self.tag_configure("impar", background=COLORES["blanco"])

    def cargar(self, datos: list, campos: list):
        self.delete(*self.get_children())
        for i, fila in enumerate(datos):
            valores = [fila.get(c, "") for c in campos]
            tag     = "par" if i % 2 == 0 else "impar"
            self.insert("", "end", values=valores, tags=(tag,))

# ── BUSCADOR ──────────────────────────────────────────────
class BarraBusqueda(tk.Frame):
    def __init__(self, parent, placeholder, comando, **kwargs):
        super().__init__(parent, bg=COLORES["fondo"], **kwargs)

        self.entry = tk.Entry(
            self,
            font        = ("Segoe UI", 11),
            relief      = "flat",
            bg          = COLORES["blanco"],
            fg          = COLORES["texto"],
            insertbackground = COLORES["texto"]
        )
        self.entry.insert(0, placeholder)
        self.entry.bind("<FocusIn>",  lambda e: self._limpiar(placeholder))
        self.entry.bind("<FocusOut>", lambda e: self._restaurar(placeholder))
        self.entry.bind("<Return>",   lambda e: comando(self.entry.get()))
        self.entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 8))

        BotonPrimario(self, "Buscar", lambda: comando(self.entry.get())).pack(side="left")

    def _limpiar(self, placeholder):
        if self.entry.get() == placeholder:
            self.entry.delete(0, "end")

    def _restaurar(self, placeholder):
        if not self.entry.get():
            self.entry.insert(0, placeholder)

    def obtener(self) -> str:
        return self.entry.get()

# ── TARJETA ESTADÍSTICA ───────────────────────────────────
class TarjetaStat(tk.Frame):
    def __init__(self, parent, titulo, valor, color, **kwargs):
        super().__init__(parent, bg=color, padx=20, pady=15, **kwargs)

        tk.Label(self,
            text   = str(valor),
            font   = ("Segoe UI", 28, "bold"),
            bg     = color,
            fg     = COLORES["blanco"]
        ).pack()

        tk.Label(self,
            text   = titulo,
            font   = ("Segoe UI", 10),
            bg     = color,
            fg     = COLORES["blanco"]
        ).pack()

# ── MENSAJE ───────────────────────────────────────────────
class Mensaje:
    @staticmethod
    def exito(titulo, mensaje):
        from tkinter import messagebox
        messagebox.showinfo(titulo, mensaje)

    @staticmethod
    def error(titulo, mensaje):
        from tkinter import messagebox
        messagebox.showerror(titulo, mensaje)

    @staticmethod
    def confirmar(titulo, mensaje) -> bool:
        from tkinter import messagebox
        return messagebox.askyesno(titulo, mensaje)