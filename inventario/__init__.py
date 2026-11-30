from .producto import Producto
from .venta import IGV_TASA, Venta

from .operaciones import (
    agregar_producto,
    buscar_producto,
    actualizar_producto,
    eliminar_producto,
    realizar_venta
)

from .almacenamiento import (
    guardar_productos,
    cargar_productos,
    guardar_ventas,
    cargar_ventas
)

from .reporte import generar_reporte
from .estadisticas import (
    calcular_estadisticas,
    obtener_margenes_productos
)
