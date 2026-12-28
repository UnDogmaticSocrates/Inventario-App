from view.productos.movimientos import MovimientosView
from view.menu import MenuView
from view.productos.catalogo import CatalogoProductosView
from view.productos.agregar import AgregarProductoView
from view.unidades.unidades import UnidadesView

from controles.control_productos import ProductosController
from controles.control_unidades import UnidadesController

from view.categorias.catalogo import CategoriasView
from controles.control_categorias import CategoriasController

from controles.control_productos_criticos import ProductosCriticosController
from view.productos.criticos import ProductosCriticosView

from controles.control_recetas import RecetasController
from view.recetas.catalogo import CatalogoRecetasView

import customtkinter as ctk


class NavegacionController:

    def __init__(self, root):
        self.root = root
        self.vista_actual = None

        # Controladores
        self.productos_controller = ProductosController()
        self.unidades_controller = UnidadesController()
        self.categorias_controller = CategoriasController()
        self.productos_criticos_controller = ProductosCriticosController()
        self.recetas_controller = RecetasController()

        # Crear estructura principal una sola vez
        self.menu_view = MenuView(self.root, self)
        self.menu_view.pack(fill="both", expand=True)

        self.contenedor_vistas = self.menu_view.contenedor_vistas

        self.mostrar_menu()

    # ---------- GESTIÓN DE VISTAS ----------

    def limpiar_vista(self):
        if self.vista_actual is not None:
            self.vista_actual.destroy()
            self.vista_actual = None

    def preparar_vista(self, titulo, opcion_menu):
        self.limpiar_vista()

        self.menu_view.actualizar_titulo(titulo)
        self.menu_view.seleccionar_menu(opcion_menu)

    def mostrar_vista(self, vista):
        self.vista_actual = vista
        self.vista_actual.pack(fill="both", expand=True)

    # ---------- INICIO ----------

    def mostrar_menu(self):
        self.preparar_vista("Inicio", "Inicio")

        inicio = ctk.CTkFrame(
            self.contenedor_vistas,
            fg_color="transparent"
        )

        ctk.CTkLabel(
            inicio,
            text="Bienvenido Aldair",
            font=("Arial", 28, "bold"),
            text_color="#292724"
        ).pack(anchor="w", pady=(15, 5))

        ctk.CTkLabel(
            inicio,
            text="Administra las operaciones de tu cafetería desde un solo lugar.",
            font=("Arial", 14),
            text_color="#77716A"
        ).pack(anchor="w", pady=(0, 30))

        tarjetas = ctk.CTkFrame(
            inicio,
            fg_color="transparent"
        )
        tarjetas.pack(fill="x")

        for columna in range(3):
            tarjetas.grid_columnconfigure((columna), weight=1)

        indicadores = [
            ("Ventas de hoy", "Próximamente"),
            ("Productos registrados", "Inventario"),
            ("Productos críticos", "Revisar stock")
        ]

        for columna, (titulo, valor) in enumerate(indicadores):
            tarjeta = ctk.CTkFrame(
                tarjetas,
                fg_color="#FFFFFF",
                corner_radius=12,
                border_width=1,
                border_color="#E5DED5"
            )
            tarjeta.grid(
                row=0,
                column=columna,
                sticky="ew",
                padx=7,
                pady=5
            )

            ctk.CTkLabel(
                tarjeta,
                text=titulo,
                font=("Arial", 13),
                text_color="#77716A"
            ).pack(anchor="w", padx=18, pady=(18, 8))

            ctk.CTkLabel(
                tarjeta,
                text=valor,
                font=("Arial", 19, "bold"),
                text_color="#292724"
            ).pack(anchor="w", padx=18, pady=(0, 18))

        self.mostrar_vista(inicio)

    # ---------- PRODUCTOS ----------

    def mostrar_productos(self):
        self.preparar_vista("Productos", "Productos")

        vista = CatalogoProductosView(
            self.contenedor_vistas,
            self.productos_controller,
            self.unidades_controller,
            self.categorias_controller,
            self
        )

        self.mostrar_vista(vista)

    def mostrar_agregar_producto(self, producto_id=None):
        self.preparar_vista("Agregar producto", "Productos")

        vista = AgregarProductoView(
            self.contenedor_vistas,
            self.productos_controller,
            self.unidades_controller,
            self.categorias_controller,
            self,
            producto_id=producto_id
        )

        self.mostrar_vista(vista)

    # ---------- MOVIMIENTOS ----------

    def mostrar_movimientos(self):
        self.preparar_vista("Movimientos", "Movimientos")

        vista = MovimientosView(
            self.contenedor_vistas,
            self.productos_controller,
            self
        )

        self.mostrar_vista(vista)

    # ---------- UNIDADES ----------

    def mostrar_unidades(self):
        self.preparar_vista("Unidades", "Unidades")

        vista = UnidadesView(
            self.contenedor_vistas,
            self.unidades_controller,
            self
        )

        self.mostrar_vista(vista)

    # ---------- CATEGORÍAS ----------

    def mostrar_categorias(self):
        self.preparar_vista("Categorías", "Categorías")

        vista = CategoriasView(
            self.contenedor_vistas,
            self.categorias_controller,
            self
        )

        self.mostrar_vista(vista)

# ------------- MODULO DE RECETAS ------------ 
    def mostrar_recetas(self):
        self.preparar_vista("Recetas", "Recetas")

        vista = CatalogoRecetasView(
            self.contenedor_vistas,
            self.recetas_controller,
            self
        )

        self.mostrar_vista(vista)

    # ---------- PRODUCTOS CRÍTICOS ----------

    def mostrar_productos_criticos(self):
        self.preparar_vista("Productos críticos", "Productos críticos")

        vista = ProductosCriticosView(
            self.contenedor_vistas,
            self.productos_criticos_controller,
            self.productos_controller,
            self
        )

        self.mostrar_vista(vista)

    # ---------- ACCIONES ADICIONALES ----------

    def mostrar_eliminar_producto(self):
        self.mostrar_productos()

    def mostrar_localizar_producto(self):
        self.mostrar_productos()

    def salir(self):
        self.root.destroy()
