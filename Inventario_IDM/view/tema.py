import tkinter as tk
from tkinter import ttk


# ---------- PALETA ----------

FONDO = "#EDE3D5"
PANEL = "#F7F2EA"
PANEL_SECUNDARIO = "#D8C5AD"

NEGRO = "#242321"
NEGRO_HOVER = "#383633"

VINO = "#762F3B"
VINO_HOVER = "#5E2530"

TEXTO = "#292724"
TEXTO_SECUNDARIO = "#77716A"

BLANCO = "#FFFFFF"
BORDE = "#D5C8B8"


# ---------- CONFIGURACIÓN DE TABLAS ----------

def configurar_tabla():
    estilo = ttk.Style()

    estilo.theme_use("clam")

    estilo.configure(
        "Cafe.Treeview",
        background=BLANCO,
        foreground=TEXTO,
        fieldbackground=BLANCO,
        rowheight=32,
        borderwidth=0,
        font=("Arial", 11)
    )

    estilo.configure(
        "Cafe.Treeview.Heading",
        background=NEGRO,
        foreground=BLANCO,
        font=("Arial", 11, "bold"),
        relief="flat",
        padding=(8, 10)
    )

    estilo.map(
        "Cafe.Treeview",
        background=[("selected", "#B58A68")],
        foreground=[("selected", BLANCO)]
    )

    estilo.map(
        "Cafe.Treeview.Heading",
        background=[("active", NEGRO_HOVER)]
    )


# ---------- CONFIGURACIÓN DE BOTONES ----------

def boton_normal(parent, **kwargs):
    configuracion = {
        "fg_color": NEGRO,
        "hover_color": NEGRO_HOVER,
        "text_color": BLANCO,
        "corner_radius": 8
    }

    configuracion.update(kwargs)

    return configuracion


def boton_destructivo(parent, **kwargs):
    configuracion = {
        "fg_color": VINO,
        "hover_color": VINO_HOVER,
        "text_color": BLANCO,
        "corner_radius": 8
    }

    configuracion.update(kwargs)

    return configuracion
