import customtkinter as ctk
from tkinter import messagebox


class MenuView(ctk.CTkFrame):

    def __init__(self, master, controller):
        super().__init__(master, fg_color="#F3F0EB")

        self.controller = controller
        self.botones_menu = {}

        self.crear_interfaz()

    def crear_interfaz(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ---------- BARRA LATERAL ----------
        self.sidebar = ctk.CTkFrame(
            self,
            width=235,
            corner_radius=0,
            fg_color="#242321"
        )
        self.sidebar.grid(row=0, column=0, sticky="nsw")
        self.sidebar.grid_propagate(False)

        # Identidad
        identidad = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )
        identidad.pack(fill="x", padx=20, pady=(28, 30))

        ctk.CTkLabel(
            identidad,
            text="☕",
            font=("Arial", 30)
        ).pack(anchor="w")

        ctk.CTkLabel(
            identidad,
            text="CAFETERÍA KAIRO´S",
            font=("Arial", 17, "bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w", pady=(8, 0))

        ctk.CTkLabel(
            identidad,
            text="Sistema de gestión",
            font=("Arial", 12),
            text_color="#E9A03A"
        ).pack(anchor="w")

        # Navegación
        self.crear_seccion("GENERAL")

        self.crear_boton("⌂", "Inicio", "mostrar_menu")
        self.crear_boton("▣", "Punto de venta", None)
        self.crear_boton("▤", "Ventas", None)

        self.crear_seccion("INVENTARIO")

        self.crear_boton("▦", "Inventario", "mostrar_productos")
        self.crear_boton("♨", "Recetas", "mostrar_recetas")
        self.crear_boton("⇄", "Movimientos", "mostrar_movimientos")
        self.crear_boton("⚠", "Productos críticos", "mostrar_productos_criticos")
        self.crear_boton("▧", "Categorías", "mostrar_categorias")
        self.crear_boton("⚖", "Unidades", "mostrar_unidades")

        self.crear_seccion("ADMINISTRACIÓN")

        self.crear_boton("▥", "Reportes", None)
        self.crear_boton("⚙", "Configuración", None)

        # Pie de barra lateral
        # Pie de barra lateral
        pie_sidebar = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )
        pie_sidebar.pack(side="bottom", fill="x", padx=15, pady=20)

        ctk.CTkLabel(
            pie_sidebar,
            text="Desarrollado por",
            font=("Arial", 10),
            text_color="#8F8981"
        ).pack(anchor="w")

        ctk.CTkLabel(
            pie_sidebar,
            text="Aletheia Análisis",
            font=("Arial", 13, "bold"),
            text_color="#E9A03A"
        ).pack(anchor="w", pady=(2, 4))

        ctk.CTkLabel(
            pie_sidebar,
            text="WhatsApp: 6645148726",
            font=("Arial", 10),
            text_color="#BDB7AF"
        ).pack(anchor="w", pady=(0, 12))

        ctk.CTkButton(
            pie_sidebar,
            text="Cerrar aplicación",
            height=40,
            fg_color="#383633",
            hover_color="#514D48",
            text_color="#FFFFFF",
            command=self.controller.salir
        ).pack(fill="x")

        # ---------- ÁREA PRINCIPAL ----------
        self.area_principal = ctk.CTkFrame(
            self,
            fg_color="#F3F0EB",
            corner_radius=0
        )
        self.area_principal.grid(
            row=0,
            column=1,
            sticky="nsew"
        )
        self.area_principal.grid_columnconfigure(0, weight=1)
        self.area_principal.grid_rowconfigure(1, weight=1)

        # Encabezado
        encabezado = ctk.CTkFrame(
            self.area_principal,
            height=75,
            fg_color="#FFFFFF",
            corner_radius=0
        )
        encabezado.grid(
            row=0,
            column=0,
            sticky="ew"
        )
        encabezado.grid_columnconfigure(0, weight=1)
        encabezado.grid_propagate(False)

        self.titulo = ctk.CTkLabel(
            encabezado,
            text="Inicio",
            font=("Arial", 22, "bold"),
            text_color="#292724"
        )
        self.titulo.grid(
            row=0,
            column=0,
            sticky="w",
            padx=30
        )

        ctk.CTkLabel(
            encabezado,
            text="Cafetería Kairo´s",
            font=("Arial", 13),
            text_color="#77716A"
        ).grid(
            row=0,
            column=1,
            padx=30
        )

        # Contenedor de vistas
        self.contenedor_vistas = ctk.CTkFrame(
            self.area_principal,
            fg_color="transparent"
        )
        self.contenedor_vistas.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=30,
            pady=25
        )
        self.contenedor_vistas.grid_columnconfigure(0, weight=1)
        self.contenedor_vistas.grid_rowconfigure(0, weight=1)

    def crear_seccion(self, texto):
        ctk.CTkLabel(
            self.sidebar,
            text=texto,
            font=("Arial", 10, "bold"),
            text_color="#8F8981"
        ).pack(anchor="w", padx=22, pady=(12, 7))

    def crear_boton(self, icono, nombre, accion):
        boton = ctk.CTkButton(
            self.sidebar,
            text=f"{icono}    {nombre}",
            height=40,
            corner_radius=8,
            anchor="w",
            font=("Arial", 13),
            fg_color="transparent",
            hover_color="#383633",
            text_color="#E8E4DE",
            command=lambda n=nombre, a=accion:
                self.abrir_modulo(n, a)
        )

        boton.pack(fill="x", padx=12, pady=2)
        self.botones_menu[nombre] = boton

    def abrir_modulo(self, nombre, accion):
        if accion is None:
            messagebox.showinfo(
                "Módulo pendiente",
                f"El módulo «{nombre}» todavía no está implementado."
            )
            return

        metodo = getattr(self.controller, accion, None)

        if callable(metodo):
            metodo()
        else:
            messagebox.showwarning(
                "Función no disponible",
                f"No se encontró la función para abrir «{nombre}»."
            )

    def actualizar_titulo(self, titulo):
        self.titulo.configure(text=titulo)

    def seleccionar_menu(self, nombre):
        for nombre_boton, boton in self.botones_menu.items():
            if nombre_boton == nombre:
                boton.configure(
                    fg_color="#A66D43",
                    hover_color="#B77D52",
                    text_color="#FFFFFF"
                )
            else:
                boton.configure(
                    fg_color="transparent",
                    hover_color="#383633",
                    text_color="#E8E4DE"
                )
