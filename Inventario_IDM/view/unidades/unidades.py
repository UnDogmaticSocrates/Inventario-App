
import customtkinter as ctk
from tkinter import messagebox

from view.tema import (
    FONDO,
    PANEL,
    PANEL_SECUNDARIO,
    NEGRO,
    NEGRO_HOVER,
    VINO,
    VINO_HOVER,
    TEXTO,
    TEXTO_SECUNDARIO,
    BLANCO,
    BORDE
)


class UnidadesView(ctk.CTkFrame):

    def __init__(
        self,
        master,
        unidades_controller,
        navegacion_controller
    ):
        super().__init__(master, fg_color=FONDO)

        self.unidades_controller = unidades_controller
        self.navegacion_controller = navegacion_controller

        self.crear_interfaz()
        self.mostrar_unidades()

    def crear_interfaz(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Encabezado
        encabezado = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        encabezado.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=30,
            pady=(25, 15)
        )

        ctk.CTkLabel(
            encabezado,
            text="Configurar unidades",
            font=("Arial", 26, "bold"),
            text_color=TEXTO
        ).pack(anchor="w")

        # Panel principal
        contenido = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        contenido.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=30,
            pady=10
        )

        contenido.grid_columnconfigure(0, weight=1)
        contenido.grid_rowconfigure(1, weight=1)

        # Formulario para agregar unidades
        formulario = ctk.CTkFrame(
            contenido,
            fg_color=PANEL,
            corner_radius=12
        )
        formulario.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 15)
        )

        ctk.CTkLabel(
            formulario,
            text="Agregar nueva unidad",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).pack(
            anchor="w",
            padx=20,
            pady=(15, 10)
        )

        entrada_frame = ctk.CTkFrame(
            formulario,
            fg_color="transparent"
        )
        entrada_frame.pack(
            fill="x",
            padx=20,
            pady=(0, 15)
        )

        self.nombre_entry = ctk.CTkEntry(
            entrada_frame,
            placeholder_text="Nombre de la unidad",
            height=38,
            fg_color=BLANCO,
            border_color=BORDE,
            text_color=TEXTO
        )
        self.nombre_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        self.nombre_entry.bind(
            "<Return>",
            lambda evento: self.agregar_unidad()
        )

        self.agregar_button = ctk.CTkButton(
            entrada_frame,
            text="Agregar unidad",
            width=140,
            height=38,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=self.agregar_unidad
        )
        self.agregar_button.pack(side="right")

        # Lista de unidades
        lista_panel = ctk.CTkFrame(
            contenido,
            fg_color=PANEL,
            corner_radius=12
        )
        lista_panel.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        lista_panel.grid_columnconfigure(0, weight=1)
        lista_panel.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            lista_panel,
            text="Unidades registradas",
            font=("Arial", 16, "bold"),
            text_color=TEXTO
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=20,
            pady=(15, 10)
        )

        self.lista_unidades = ctk.CTkScrollableFrame(
            lista_panel,
            fg_color="transparent",
            scrollbar_button_color=PANEL_SECUNDARIO,
            scrollbar_button_hover_color=NEGRO_HOVER
        )
        self.lista_unidades.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=15,
            pady=(0, 15)
        )

        # Pie
        pie = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        pie.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=30,
            pady=(5, 20)
        )

        ctk.CTkButton(
            pie,
            text="Regresar al menú",
            width=140,
            height=36,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=self.navegacion_controller.mostrar_menu
        ).pack(side="right")

    # --------------------------------------------------
    # AGREGAR UNIDAD
    # --------------------------------------------------

    def agregar_unidad(self):

        nombre = self.nombre_entry.get().strip()

        if not nombre:
            self.mostrar_mensaje(
                "Campo obligatorio",
                "Escribe el nombre de la unidad."
            )
            return

        try:
            resultado = self.unidades_controller.crear_unidad(nombre)

            estado = resultado["estado"]

            if estado == "creada":

                self.nombre_entry.delete(0, "end")
                self.mostrar_unidades()

                self.mostrar_mensaje(
                    "Unidad agregada",
                    f"La unidad '{nombre}' ha sido agregada correctamente."
                )

            elif estado == "existe":

                self.mostrar_mensaje(
                    "Unidad duplicada",
                    f"Ya existe una unidad con el nombre '{nombre}'."
                )

            elif estado == "desactivada":

                id_unidad = resultado["id"]

                self.confirmar_reactivacion(
                    id_unidad,
                    nombre
                )

        except Exception as error:
            self.mostrar_mensaje(
                "Error",
                f"No fue posible agregar la unidad.\n\n{error}"
            )

    # --------------------------------------------------
    # MOSTRAR UNIDADES
    # --------------------------------------------------

    def mostrar_unidades(self):

        for widget in self.lista_unidades.winfo_children():
            widget.destroy()

        try:
            unidades = self.unidades_controller.obtener_unidades()

            if not unidades:
                ctk.CTkLabel(
                    self.lista_unidades,
                    text="No hay unidades registradas.",
                    text_color=TEXTO_SECUNDARIO
                ).pack(pady=25)

                return

            for numero_visual, unidad in enumerate(unidades, start=1):

                id_unidad = unidad[0]
                nombre = unidad[1]

                fila = ctk.CTkFrame(
                    self.lista_unidades,
                    fg_color=BLANCO,
                    corner_radius=8,
                    border_width=1,
                    border_color=BORDE
                )
                fila.pack(
                    fill="x",
                    pady=4,
                    padx=3
                )

                ctk.CTkLabel(
                    fila,
                    text=f"{numero_visual}.  {nombre}",
                    font=("Arial", 13),
                    text_color=TEXTO
                ).pack(
                    side="left",
                    padx=15,
                    pady=12
                )

                ctk.CTkButton(
                    fila,
                    text="Editar",
                    width=85,
                    height=30,
                    fg_color=NEGRO,
                    hover_color=NEGRO_HOVER,
                    text_color=BLANCO,
                    command=lambda id=id_unidad: self.editar_unidad(id)
                ).pack(
                    side="right",
                    padx=(5, 10),
                    pady=8
                )

                ctk.CTkButton(
                    fila,
                    text="Desactivar",
                    width=95,
                    height=30,
                    fg_color=VINO,
                    hover_color=VINO_HOVER,
                    text_color=BLANCO,
                    command=lambda id=id_unidad: self.desactivar_unidad(id)
                ).pack(
                    side="right",
                    padx=5,
                    pady=8
                )

        except Exception as error:
            self.mostrar_mensaje(
                "Error",
                f"No fue posible cargar las unidades.\n\n{error}"
            )

    # --------------------------------------------------
    # EDITAR UNIDAD
    # --------------------------------------------------

    def editar_unidad(self, id_unidad):

        self.mostrar_unidades()

        unidades = self.unidades_controller.obtener_unidades()

        for unidad in unidades:

            if unidad[0] == id_unidad:

                # Buscar la fila correspondiente
                for fila in self.lista_unidades.winfo_children():

                    widgets = fila.winfo_children()

                    if not widgets:
                        continue

                    # Identificar la fila por el nombre actual
                    if (
                        isinstance(widgets[0], ctk.CTkLabel)
                        and unidad[1] in widgets[0].cget("text")
                    ):
                        for widget in fila.winfo_children():
                            widget.destroy()

                        entrada = ctk.CTkEntry(
                            fila,
                            height=35,
                            fg_color=BLANCO,
                            border_color=BORDE,
                            text_color=TEXTO
                        )
                        entrada.insert(0, unidad[1])
                        entrada.pack(
                            side="left",
                            fill="x",
                            expand=True,
                            padx=10,
                            pady=8
                        )

                        ctk.CTkButton(
                            fila,
                            text="Guardar",
                            width=90,
                            height=30,
                            fg_color=NEGRO,
                            hover_color=NEGRO_HOVER,
                            text_color=BLANCO,
                            command=lambda: self.guardar_edicion(
                                id_unidad,
                                entrada
                            )
                        ).pack(
                            side="right",
                            padx=10,
                            pady=8
                        )

                        entrada.focus()
                        return

    def guardar_edicion(self, id_unidad, entrada):

        nombre = entrada.get().strip()

        if not nombre:
            self.mostrar_mensaje(
                "Campo obligatorio",
                "El nombre de la unidad es obligatorio."
            )
            return

        try:
            resultado = self.unidades_controller.actualizar_unidad(
                id_unidad,
                nombre
            )

            if resultado:

                self.mostrar_unidades()

                self.mostrar_mensaje(
                    "Unidad actualizada",
                    "La unidad se actualizó correctamente."
                )

            else:
                self.mostrar_mensaje(
                    "Unidad duplicada",
                    "Ya existe una unidad con ese nombre."
                )

        except Exception as error:
            self.mostrar_mensaje(
                "Error",
                f"No fue posible actualizar la unidad.\n\n{error}"
            )

    # --------------------------------------------------
    # DESACTIVAR UNIDAD
    # --------------------------------------------------

    def desactivar_unidad(self, id_unidad):

        confirmar = messagebox.askyesno(
            "Confirmar desactivación",
            "¿Deseas desactivar esta unidad?",
            parent=self
        )

        if not confirmar:
            return

        try:
            resultado = self.unidades_controller.desactivar_unidad(
                id_unidad
            )

            if resultado:

                self.mostrar_unidades()

                self.mostrar_mensaje(
                    "Unidad desactivada",
                    "La unidad se desactivó correctamente."
                )

            else:
                self.mostrar_mensaje(
                    "Error",
                    "No fue posible desactivar la unidad."
                )

        except Exception as error:
            self.mostrar_mensaje(
                "Error",
                f"No fue posible desactivar la unidad.\n\n{error}"
            )

    # --------------------------------------------------
    # REACTIVAR UNIDAD
    # --------------------------------------------------

    def confirmar_reactivacion(self, id_unidad, nombre):

        ventana = ctk.CTkToplevel(self)
        ventana.title("Reactivar unidad")
        ventana.geometry("400x200")
        ventana.resizable(False, False)
        ventana.configure(fg_color=FONDO)

        ventana.transient(self.winfo_toplevel())
        ventana.grab_set()

        panel = ctk.CTkFrame(
            ventana,
            fg_color=PANEL,
            corner_radius=12
        )
        panel.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            panel,
            text="Unidad desactivada",
            font=("Arial", 18, "bold"),
            text_color=TEXTO
        ).pack(pady=(15, 8))

        ctk.CTkLabel(
            panel,
            text=(
                f"La unidad '{nombre}' está desactivada.\n"
                "¿Deseas reactivarla?"
            ),
            text_color=TEXTO_SECUNDARIO,
            wraplength=340
        ).pack(pady=8)

        botones = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )
        botones.pack(pady=12)

        def reactivar():

            try:
                resultado = self.unidades_controller.activar_unidad(
                    id_unidad
                )

                if resultado:
                    self.nombre_entry.delete(0, "end")
                    self.mostrar_unidades()

                    ventana.destroy()

                    self.mostrar_mensaje(
                        "Unidad reactivada",
                        "La unidad se reactivó correctamente."
                    )

                else:
                    self.mostrar_mensaje(
                        "Error",
                        "No fue posible reactivar la unidad."
                    )

            except Exception as error:
                self.mostrar_mensaje(
                    "Error",
                    f"No fue posible reactivar la unidad.\n\n{error}"
                )

        ctk.CTkButton(
            botones,
            text="Sí, reactivar",
            width=130,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=reactivar
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            botones,
            text="Cancelar",
            width=100,
            fg_color=VINO,
            hover_color=VINO_HOVER,
            text_color=BLANCO,
            command=ventana.destroy
        ).pack(side="left", padx=5)

    # --------------------------------------------------
    # MENSAJES
    # --------------------------------------------------

    def mostrar_mensaje(self, titulo, mensaje):

        ventana = ctk.CTkToplevel(self)

        ventana.title(titulo)
        ventana.geometry("380x190")
        ventana.resizable(False, False)
        ventana.configure(fg_color=FONDO)

        ventana.transient(self.winfo_toplevel())
        ventana.grab_set()

        panel = ctk.CTkFrame(
            ventana,
            fg_color=PANEL,
            corner_radius=12
        )
        panel.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            panel,
            text=titulo,
            font=("Arial", 18, "bold"),
            text_color=TEXTO
        ).pack(pady=(15, 8))

        ctk.CTkLabel(
            panel,
            text=mensaje,
            text_color=TEXTO_SECUNDARIO,
            wraplength=320
        ).pack(
            padx=15,
            pady=8
        )

        ctk.CTkButton(
            panel,
            text="Aceptar",
            width=120,
            fg_color=NEGRO,
            hover_color=NEGRO_HOVER,
            text_color=BLANCO,
            command=ventana.destroy
        ).pack(pady=10)
