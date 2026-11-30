import sqlite3
from .conection import conectar


def crear_tablas():
    conexion = conectar()
    conexion.execute("PRAGMA foreign_keys = OFF")

    try:
        conexion.executescript("""
            CREATE TABLE IF NOT EXISTS unidades(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                activa INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS proveedores(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                telefono TEXT,
                email TEXT
            );

            CREATE TABLE IF NOT EXISTS categorias(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT
            );

            CREATE TABLE IF NOT EXISTS productos(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE,
                nombre TEXT NOT NULL,
                precio REAL NOT NULL,
                stock REAL DEFAULT 0,
                unidad_id INTEGER,
                ubicacion TEXT,
                categoria_id INTEGER,
                proveedor_id INTEGER,

                FOREIGN KEY (unidad_id)
                    REFERENCES unidades(id),

                FOREIGN KEY (categoria_id)
                    REFERENCES categorias(id),

                FOREIGN KEY (proveedor_id)
                    REFERENCES proveedores(id)
            );
        """)

        cursor = conexion.cursor()

        # Migración: estado de los productos.
        cursor.execute("PRAGMA table_info(productos)")
        columnas = [columna[1] for columna in cursor.fetchall()]

        if "activo" not in columnas:
            cursor.execute("""
                ALTER TABLE productos
                ADD COLUMN activo INTEGER NOT NULL DEFAULT 1
            """)

        # Migración: existencia mínima para reabastecimiento.
        cursor.execute("PRAGMA table_info(productos)")
        columnas = [columna[1] for columna in cursor.fetchall()]

        if "stock_minimo" not in columnas:
            cursor.execute("""
                ALTER TABLE productos
                ADD COLUMN stock_minimo REAL NOT NULL DEFAULT 0
            """)

        # Migración: agregar descripción a los productos.
        cursor.execute("PRAGMA table_info(productos)")
        columnas = [columna[1] for columna in cursor.fetchall()]

        if "descripcion" not in columnas:
            cursor.execute("""
                ALTER TABLE productos
                ADD COLUMN descripcion TEXT
            """)
            
        # Migración: permitir precios nulos.
        cursor.execute("PRAGMA table_info(productos)")
        columnas_info = cursor.fetchall()

        precio_no_nulo = any(
            columna[1] == "precio" and columna[3] == 1
            for columna in columnas_info
        )

        if precio_no_nulo:

            conexion.execute("""
                CREATE TABLE productos_nuevo (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo TEXT UNIQUE,
                    nombre TEXT NOT NULL,
                    precio REAL,
                    stock REAL DEFAULT 0,
                    unidad_id INTEGER,
                    ubicacion TEXT,
                    categoria_id INTEGER,
                    proveedor_id INTEGER,
                    activo INTEGER NOT NULL DEFAULT 1,
                    stock_minimo REAL NOT NULL DEFAULT 0,
                    descripcion TEXT,

                    FOREIGN KEY (unidad_id)
                        REFERENCES unidades(id),

                    FOREIGN KEY (categoria_id)
                        REFERENCES categorias(id),

                    FOREIGN KEY (proveedor_id)
                        REFERENCES proveedores(id)
                )
            """)

            conexion.execute("""
                INSERT INTO productos_nuevo (
                    id, codigo, nombre, precio, stock,
                    unidad_id, ubicacion, categoria_id,
                    proveedor_id, activo, stock_minimo, descripcion
                )
                SELECT
                    id, codigo, nombre, precio, stock,
                    unidad_id, ubicacion, categoria_id,
                    proveedor_id, activo, stock_minimo, descripcion
                FROM productos
            """)

            conexion.execute("DROP TABLE productos")

            conexion.execute("""
                ALTER TABLE productos_nuevo
                RENAME TO productos
            """)

        # Migración: estado de las categorías.
        cursor.execute("PRAGMA table_info(categorias)")
        columnas_categorias = [
            columna[1] for columna in cursor.fetchall()
        ]

        if "activo" not in columnas_categorias:
            cursor.execute("""
                ALTER TABLE categorias
                ADD COLUMN activo INTEGER NOT NULL DEFAULT 1
            """)

        conexion.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_categorias_nombre_unico
            ON categorias(LOWER(TRIM(nombre)))
        """)

                # Historial de movimientos de inventario.
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS movimientos_inventario(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL,
                tipo TEXT NOT NULL CHECK (
                    tipo IN (
                        'existencia_inicial',
                        'entrada',
                        'salida',
                        'ajuste',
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
            )
        """)

        cursor.execute("PRAGMA table_info(movimientos_inventario)")
        columnas_movimientos = [
            columna[1] for columna in cursor.fetchall()
        ]

        cursor.execute("""
            SELECT sql
            FROM sqlite_master
            WHERE type = 'table'
              AND name = 'movimientos_inventario'
        """)

        estructura = cursor.fetchone()[0]

        necesita_migracion = (
            "fecha_movimiento" not in columnas_movimientos
            or "ajuste_positivo" not in estructura
            or "ajuste_negativo" not in estructura
        )

        if necesita_migracion:

            tiene_fecha_movimiento = (
                "fecha_movimiento" in columnas_movimientos
            )

            conexion.execute("""
                CREATE TABLE movimientos_inventario_nuevo(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producto_id INTEGER NOT NULL,
                    tipo TEXT NOT NULL CHECK (
                        tipo IN (
                            'existencia_inicial',
                            'entrada',
                            'salida',
                            'ajuste',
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
                )
            """)

            if tiene_fecha_movimiento:
                fecha_anterior = "fecha_movimiento"
            else:
                fecha_anterior = "fecha"

            conexion.execute(f"""
                INSERT INTO movimientos_inventario_nuevo (
                    id,
                    producto_id,
                    tipo,
                    cantidad,
                    stock_resultante,
                    motivo,
                    fecha,
                    fecha_movimiento
                )
                SELECT
                    id,
                    producto_id,
                    tipo,
                    cantidad,
                    stock_resultante,
                    motivo,
                    fecha,
                    {fecha_anterior}
                FROM movimientos_inventario
            """)

            conexion.execute("DROP TABLE movimientos_inventario")

            conexion.execute("""
                ALTER TABLE movimientos_inventario_nuevo
                RENAME TO movimientos_inventario
            """)
        
        # Migración: separar fecha del movimiento y fecha de registro.
        cursor.execute("PRAGMA table_info(movimientos_inventario)")
        columnas_movimientos = [
            columna[1] for columna in cursor.fetchall()
        ]

        if "fecha_movimiento" not in columnas_movimientos:
            cursor.execute("""
                ALTER TABLE movimientos_inventario
                ADD COLUMN fecha_movimiento TEXT
            """)

            # Los movimientos anteriores conservan su fecha original.
            cursor.execute("""
                UPDATE movimientos_inventario
                SET fecha_movimiento = fecha
                WHERE fecha_movimiento IS NULL
            """)

        
        # Productos seleccionados para seguimiento crítico.
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS productos_criticos(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL UNIQUE,
                motivo TEXT NOT NULL DEFAULT 'esencial'
                    CHECK (
                        motivo IN (
                            'esencial',
                            'dificil_conseguir',
                            'ambos'
                        )
                    ),
                frecuencia_reporte TEXT NOT NULL DEFAULT 'semanal'
                    CHECK (
                        frecuencia_reporte IN (
                            'cada_3_dias',
                            'semanal',
                            'desactivado'
                        )
                    ),
                alertas_activas INTEGER NOT NULL DEFAULT 1
                    CHECK (alertas_activas IN (0, 1)),
                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),
                fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id)
            )
        """)

        # Registro de alertas de inventario detectadas.
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS alertas_inventario(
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
            )
        """)

        
        # Productos seleccionados para seguimiento crítico.
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS productos_criticos(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL UNIQUE,
                motivo TEXT NOT NULL DEFAULT 'esencial'
                    CHECK (
                        motivo IN (
                            'esencial',
                            'dificil_conseguir',
                            'ambos'
                        )
                    ),
                frecuencia_reporte TEXT NOT NULL DEFAULT 'semanal'
                    CHECK (
                        frecuencia_reporte IN (
                            'cada_3_dias',
                            'semanal',
                            'desactivado'
                        )
                    ),
                alertas_activas INTEGER NOT NULL DEFAULT 1
                    CHECK (alertas_activas IN (0, 1)),
                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),
                fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id)
            )
        """)

        # Registro de alertas de inventario detectadas.
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS alertas_inventario(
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
            )
        """)

        # Productos seleccionados para seguimiento crítico.
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS productos_criticos(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL UNIQUE,
                motivo TEXT NOT NULL DEFAULT 'esencial'
                    CHECK (
                        motivo IN (
                            'esencial',
                            'dificil_conseguir',
                            'ambos'
                        )
                    ),
                frecuencia_reporte TEXT NOT NULL DEFAULT 'semanal'
                    CHECK (
                        frecuencia_reporte IN (
                            'cada_3_dias',
                            'semanal',
                            'desactivado'
                        )
                    ),
                alertas_activas INTEGER NOT NULL DEFAULT 1
                    CHECK (alertas_activas IN (0, 1)),
                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),
                fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id)
            )
        """)

        # Registro de alertas de inventario detectadas.
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS alertas_inventario(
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
            )
        """)

        # Productos seleccionados para seguimiento crítico.
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS productos_criticos(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL UNIQUE,
                motivo TEXT NOT NULL DEFAULT 'esencial'
                    CHECK (
                        motivo IN (
                            'esencial',
                            'dificil_conseguir',
                            'ambos'
                        )
                    ),
                frecuencia_reporte TEXT NOT NULL DEFAULT 'semanal'
                    CHECK (
                        frecuencia_reporte IN (
                            'cada_3_dias',
                            'semanal',
                            'desactivado'
                        )
                    ),
                alertas_activas INTEGER NOT NULL DEFAULT 1
                    CHECK (alertas_activas IN (0, 1)),
                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),
                fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id)
            )
        """)

        # Registro de alertas de inventario detectadas.
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS alertas_inventario(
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
            )
        """)

        
        # Productos seleccionados para seguimiento crítico.
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS productos_criticos(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL UNIQUE,
                motivo TEXT NOT NULL DEFAULT 'esencial'
                    CHECK (
                        motivo IN (
                            'esencial',
                            'dificil_conseguir',
                            'ambos'
                        )
                    ),
                frecuencia_reporte TEXT NOT NULL DEFAULT 'semanal'
                    CHECK (
                        frecuencia_reporte IN (
                            'cada_3_dias',
                            'semanal',
                            'desactivado'
                        )
                    ),
                alertas_activas INTEGER NOT NULL DEFAULT 1
                    CHECK (alertas_activas IN (0, 1)),
                activo INTEGER NOT NULL DEFAULT 1
                    CHECK (activo IN (0, 1)),
                fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (producto_id)
                    REFERENCES productos(id)
            )
        """)

        # Registro de alertas de inventario detectadas.
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS alertas_inventario(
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
            )
        """)

        # Verificar integridad de las relaciones.
        errores_fk = conexion.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if errores_fk:
            raise sqlite3.IntegrityError(
                f"Se encontraron errores de claves foráneas: {errores_fk}"
            )

        conexion.commit()
        conexion.execute("PRAGMA foreign_keys = ON")

    except Exception:
        conexion.rollback()
        conexion.execute("PRAGMA foreign_keys = ON")
        raise

    finally:
        conexion.close()