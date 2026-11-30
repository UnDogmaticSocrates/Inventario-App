import sqlite3
from .conection import conectar


def crear_tablas():
    conexion = conectar()

    try:
        conexion.executescript("""
            CREATE TABLE IF NOT EXISTS unidades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                activa INTEGER NOT NULL DEFAULT 1
                    CHECK (activa IN (0, 1))
            );

            CREATE TABLE IF NOT EXISTS proveedores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                telefono TEXT,
                email TEXT
            );

            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1))
            );

            CREATE UNIQUE INDEX IF NOT EXISTS
                idx_categorias_nombre_unico
            ON categorias(LOWER(TRIM(nombre)));

            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE,
                nombre TEXT NOT NULL,
                precio REAL,
                stock REAL NOT NULL DEFAULT 0,
                unidad_id INTEGER,
                ubicacion TEXT,
                categoria_id INTEGER,
                proveedor_id INTEGER,
                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),
                stock_minimo REAL NOT NULL DEFAULT 0,
                descripcion TEXT,

                FOREIGN KEY (unidad_id)
                    REFERENCES unidades(id),

                FOREIGN KEY (categoria_id)
                    REFERENCES categorias(id),

                FOREIGN KEY (proveedor_id)
                    REFERENCES proveedores(id)
            );

            CREATE TABLE IF NOT EXISTS movimientos_inventario (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL,

                tipo TEXT NOT NULL CHECK (
                    tipo IN (
                        'existencia_inicial',
                        'entrada',
                        'salida',
                        'ajuste_positivo',
                        'ajuste_negativo'
                    )
                ),

                cantidad REAL NOT NULL CHECK (cantidad >= 0),
                stock_resultante REAL NOT NULL,
                motivo TEXT,
                fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                fecha_movimiento TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id)
            );

            CREATE INDEX IF NOT EXISTS
                idx_movimientos_producto
            ON movimientos_inventario(producto_id);

            CREATE INDEX IF NOT EXISTS
                idx_movimientos_fecha
            ON movimientos_inventario(fecha_movimiento);

            CREATE TABLE IF NOT EXISTS productos_criticos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL UNIQUE,
                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),
                fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id)
            );

            CREATE TABLE IF NOT EXISTS alertas_inventario (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL,
                stock_detectado REAL NOT NULL,
                stock_minimo REAL NOT NULL,
                fecha_deteccion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                fecha_notificacion TEXT,

                estado TEXT NOT NULL DEFAULT 'pendiente'
                    CHECK (
                        estado IN (
                            'pendiente',
                            'notificada',
                            'resuelta'
                        )
                    ),

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id)
            );

            CREATE INDEX IF NOT EXISTS
                idx_alertas_estado
            ON alertas_inventario(estado);

            CREATE INDEX IF NOT EXISTS
                idx_alertas_producto
            ON alertas_inventario(producto_id);
        """)

        errores_fk = conexion.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if errores_fk:
            raise sqlite3.IntegrityError(
                f"Errores de claves foráneas: {errores_fk}"
            )

        conexion.commit()

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()
