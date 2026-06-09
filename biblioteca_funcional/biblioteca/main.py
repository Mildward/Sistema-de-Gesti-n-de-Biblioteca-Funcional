import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import tkinter as tk
from modulos import prestamos
from vistas.ventana_login import VentanaLogin
from vistas.ventana_principal import VentanaPrincipal

def inicializar_sistema():
    try:
        vencidos = prestamos.actualizar_vencidos()
        if vencidos > 0:
            print(f"[Sistema] {vencidos} préstamo(s) marcado(s) como vencido(s).")
    except Exception as e:
        print(f"[Sistema] Error al inicializar: {e}")

def main():
    inicializar_sistema()

    root = tk.Tk()
    root.withdraw()

    def al_iniciar_sesion(cuenta):
        root.deiconify()
        root.title(f"Sistema de Biblioteca — {cuenta['username']} ({cuenta['rol']})")
        root.geometry("1200x700")
        root.minsize(1000, 600)
        try:
            root.iconbitmap("assets/logo.ico")
        except:
            pass
        VentanaPrincipal(root, cuenta)

    VentanaLogin(root, al_iniciar_sesion)
    root.mainloop()

if __name__ == "__main__":
    main()