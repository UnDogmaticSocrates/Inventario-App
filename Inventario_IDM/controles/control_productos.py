
import dao.productos_dao


class ProductosController:

    def crear_producto(
        self, codigo, nombre, precio, unidad_id, ubicacion, 
        categoria_id, cantidad_inicial = None,
        registrar_existencia_inicial = True, 
        stock_minimo = 0,
        descripcion = None
    ):
        return dao.productos_dao.crear_producto(
            codigo,
            nombre,
            precio,
            unidad_id,
            ubicacion,
            categoria_id,
            cantidad_inicial,
            registrar_existencia_inicial,
            stock_minimo,
            descripcion
        )

    def obtener_productos(self):
        return dao.productos_dao.obtener_productos()

    def obtener_producto_por_id(self, id_producto):
        return dao.productos_dao.obtener_producto_por_id(id_producto)

    def actualizar_producto(
        self, id_producto, codigo, nombre, precio,
        unidad_id, ubicacion, categoria_id, stock_minimo=0,
        descripcion=None
    ):
        return dao.productos_dao.actualizar_producto(
            id_producto,
            codigo,
            nombre,
            precio,
            unidad_id,
            ubicacion,
            categoria_id,
            stock_minimo,
            descripcion
        )

    def desactivar_producto(self, id_producto):
        return dao.productos_dao.desactivar_producto(id_producto)

    def activar_producto(self, id_producto):
        return dao.productos_dao.activar_producto(id_producto)
    
    def obtener_productos_desactivados(self):
        return dao.productos_dao.obtener_productos_desactivados()
    
    def registrar_movimiento(
        self,
        id_producto,
        tipo,
        cantidad,
        motivo=None,
        fecha_movimiento=None
    ):
        return dao.productos_dao.registrar_movimiento(
            id_producto,
            tipo,
            cantidad,
            motivo,
            fecha_movimiento
        )

    def obtener_historial_movimientos(self, id_producto):
        return dao.productos_dao.obtener_historial_movimientos(
            id_producto
        )
