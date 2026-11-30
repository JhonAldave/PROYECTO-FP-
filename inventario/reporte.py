def generar_reporte(productos, ventas=None):
    ventas = ventas or []

    total_productos = len(productos)

    total_unidades = sum(
        producto.stock for producto in productos
    )

    valor_inventario = sum(
        producto.precio * producto.stock
        for producto in productos
    )

    productos_stock_bajo = [
        producto for producto in productos
        if producto.tiene_stock_bajo()
    ]

    producto_mayor_stock = max(
        productos,
        key=lambda producto: producto.stock,
        default=None
    )

    producto_menor_stock = min(
        productos,
        key=lambda producto: producto.stock,
        default=None
    )

    categorias = {}

    for producto in productos:
        categorias[producto.categoria] = (
            categorias.get(producto.categoria, 0) + 1
        )

    return {
        "total_productos": total_productos,
        "total_unidades": total_unidades,
        "valor_inventario": valor_inventario,
        "productos_stock_bajo": productos_stock_bajo,
        "producto_mayor_stock": producto_mayor_stock,
        "producto_menor_stock": producto_menor_stock,
        "categorias": categorias,
        "total_ventas": len(ventas)
    }
