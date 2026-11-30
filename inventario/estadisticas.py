def obtener_margenes_productos(productos):
    margenes = []

    for producto in productos:
        margenes.append({
            "codigo": producto.codigo,
            "nombre": producto.nombre,
            "costo": producto.costo,
            "precio": producto.precio,
            "ganancia_unitaria": producto.ganancia_unitaria(),
            "margen": producto.margen_ganancia()
        })

    return margenes


def calcular_estadisticas(productos, ventas=None):
    ventas = ventas or []

    total_productos = len(productos)

    valor_inventario = sum(
        producto.precio * producto.stock
        for producto in productos
    )

    costo_inventario = sum(
        producto.costo * producto.stock
        for producto in productos
    )

    ganancia_potencial = valor_inventario - costo_inventario

    if total_productos > 0:
        margen_promedio = sum(
            producto.margen_ganancia() for producto in productos
        ) / total_productos
    else:
        margen_promedio = 0.0

    total_ventas = len(ventas)
    ingresos_totales = sum(venta.total for venta in ventas)
    igv_total = sum(venta.igv for venta in ventas)
    ganancia_realizada = sum(venta.ganancia for venta in ventas)

    categorias = {}
    for producto in productos:
        categorias[producto.categoria] = (
            categorias.get(producto.categoria, 0) + 1
        )

    return {
        "valor_inventario": valor_inventario,
        "costo_inventario": costo_inventario,
        "ganancia_potencial": ganancia_potencial,
        "margen_promedio": margen_promedio,
        "total_ventas": total_ventas,
        "ingresos_totales": ingresos_totales,
        "igv_total": igv_total,
        "ganancia_realizada": ganancia_realizada,
        "categorias": categorias,
        "margenes_productos": obtener_margenes_productos(productos)
    }
