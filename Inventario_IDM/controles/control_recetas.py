from dao import recetas_dao
from dao import unidades_dao
from controles import conversiones_unidades


class RecetasController:

    # -------------------------
    # VALIDACIONES
    # -------------------------

    def _validar_nombre(self, nombre):

        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("El nombre de la receta es obligatorio.")

        return nombre.strip()

    def _validar_categoria(self, categoria_id):

        if categoria_id is None:
            return

        categorias = recetas_dao.listar_categorias_recetas(activo=1)

        categorias_ids = {
            categoria["id"]
            for categoria in categorias
        }

        if categoria_id not in categorias_ids:
            raise ValueError("La categoría seleccionada no está activa o no existe.")

    def _validar_presentaciones(self, presentaciones):

        if not isinstance(presentaciones, list) or not presentaciones:
            raise ValueError("La receta debe tener al menos una presentación.")

        grupos = recetas_dao.listar_grupos_presentaciones(activo=1)

        grupos_ids = {
            grupo["id"]
            for grupo in grupos
        }

        presentaciones_disponibles = recetas_dao.listar_presentaciones(
            activo=1
        )

        presentaciones_dict = {
            presentacion["id"]: presentacion
            for presentacion in presentaciones_disponibles
        }

        productos = recetas_dao.listar_productos_ingredientes()

        productos_dict = {
            producto["id"]: producto
            for producto in productos
        }

        unidades = unidades_dao.listar_unidades_conversion()

        unidades_dict = {
            unidad["id"]: unidad
            for unidad in unidades
        }

        presentaciones_usadas = set()

        for presentacion_data in presentaciones:

            presentacion_id = presentacion_data.get("presentacion_id")

            if presentacion_id not in presentaciones_dict:
                raise ValueError(
                    "Una de las presentaciones seleccionadas no está activa o no existe."
                )

            if presentacion_id in presentaciones_usadas:
                raise ValueError(
                    "No puedes agregar dos veces la misma presentación."
                )

            presentaciones_usadas.add(presentacion_id)

            presentacion = presentaciones_dict[presentacion_id]

            if presentacion["grupo_id"] not in grupos_ids:
                raise ValueError(
                    "El grupo de una presentación no está activo."
                )

            ingredientes = presentacion_data.get("ingredientes", [])

            if not isinstance(ingredientes, list):
                raise ValueError(
                    "La lista de ingredientes no tiene un formato válido."
                )

            productos_usados = set()

            for ingrediente in ingredientes:

                producto_id = ingrediente.get("producto_id")
                unidad_id = ingrediente.get("unidad_id")

                if producto_id not in productos_dict:
                    raise ValueError(
                        "Uno de los ingredientes no existe o está desactivado."
                    )

                if producto_id in productos_usados:
                    raise ValueError(
                        "No puedes repetir un producto en la misma presentación."
                    )

                productos_usados.add(producto_id)

                if unidad_id not in unidades_dict:
                    raise ValueError(
                        "La unidad seleccionada no está activa o no existe."
                    )

                producto = productos_dict[producto_id]
                unidad_inventario = unidades_dict.get(
                    producto["unidad_id"]
                )
                unidad_seleccionada = unidades_dict[unidad_id]

                if unidad_inventario is None:
                    raise ValueError(
                        "El producto tiene una unidad de inventario inválida."
                    )

                conversiones_unidades.validar_compatibilidad_unidades(
                    producto["magnitud"],
                    producto["factor_base"],
                    unidad_seleccionada["magnitud"],
                    unidad_seleccionada["factor_base"]
                )

    def _validar_receta(
        self,
        nombre,
        categoria_id,
        presentaciones
    ):

        nombre = self._validar_nombre(nombre)

        self._validar_categoria(categoria_id)

        self._validar_presentaciones(presentaciones)

        return nombre

    # -------------------------
    # CRUD RECETAS
    # -------------------------

    def crear_receta(
        self,
        nombre,
        descripcion=None,
        categoria_id=None,
        presentaciones=None
    ):

        nombre = self._validar_receta(
            nombre,
            categoria_id,
            presentaciones
        )

        return recetas_dao.crear_receta(
            nombre,
            descripcion,
            categoria_id,
            presentaciones
        )

    def editar_receta(
        self,
        receta_id,
        nombre,
        descripcion=None,
        categoria_id=None,
        presentaciones=None
    ):

        nombre = self._validar_receta(
            nombre,
            categoria_id,
            presentaciones
        )

        return recetas_dao.editar_receta(
            receta_id,
            nombre,
            descripcion,
            categoria_id,
            presentaciones
        )

    def eliminar_receta(self, receta_id):

        return recetas_dao.eliminar_receta(receta_id)

    def cambiar_estado_receta(self, receta_id, activo):

        if activo not in (0, 1, True, False):
            raise ValueError("El estado de la receta no es válido.")

        return recetas_dao.cambiar_estado_receta(
            receta_id,
            int(activo)
        )

    # -------------------------
    # CONSULTAS RECETAS
    # -------------------------

    def obtener_receta(self, receta_id):

        return recetas_dao.obtener_receta(receta_id)

    def listar_recetas(
        self,
        busqueda=None,
        categoria_id=None,
        activo=1
    ):

        return recetas_dao.listar_recetas(
            busqueda,
            categoria_id,
            activo
        )

    # -------------------------
    # DATOS PARA LA INTERFAZ
    # -------------------------

    def listar_categorias(self):

        return recetas_dao.listar_categorias_recetas(activo=1)

    def listar_grupos_presentaciones(self):

        return recetas_dao.listar_grupos_presentaciones(activo=1)

    def listar_presentaciones(self, grupo_id=None):

        return recetas_dao.listar_presentaciones(
            grupo_id=grupo_id,
            activo=1
        )

    def listar_productos_ingredientes(self, busqueda=None):

        return recetas_dao.listar_productos_ingredientes(busqueda)

    def listar_unidades(self):

        return unidades_dao.listar_unidades_conversion()
