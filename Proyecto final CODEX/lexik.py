#!/usr/bin/env python3
"""
LexiK — lanzador de la aplicación.

Ejecuta la interfaz sin duplicar el código del analizador.
Comando alternativo (legacy): python analizador_sintactico_codex_final.py
"""
import tkinter as tk

from analizador_sintactico_codex_final import CodexEditor

if __name__ == "__main__":
    root = tk.Tk()
    app = CodexEditor(root)
    root.mainloop()
