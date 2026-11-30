import tkinter as tk
from tkinter import ttk, messagebox

from inventario.almacenamiento import (
    cargar_productos,
    guardar_productos,
    cargar_ventas,
    guardar_ventas
)

from inventario.operaciones import (
    agregar_producto,
    actualizar_producto,
    eliminar_producto,
    buscar_producto,
    realizar_venta
)

from inventario.reporte import generar_reporte
from inventario.estadisticas import calcular_estadisticas
from inventario.venta import IGV_TASA


class AplicacionInventario:

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Sistema de Gestión de Inventario y Ventas")
        self.ventana.geometry("1220x740")
        self.ventana.minsize(1000, 640)
        self.ventana.configure(bg="#F1F5F9")

        try:
            self.productos = cargar_productos()
        except RuntimeError as error:
            messagebox.showerror("Error", str(error))
            self.productos = []

        try:
            self.ventas = cargar_ventas()
        except RuntimeError as error:
            messagebox.showerror("Error", str(error))
            self.ventas = []

        self.carrito = []
        self.botones_menu = {}

        self.configurar_estilos()
        self.crear_interfaz()
        self.mostrar_inicio()

    # -------------------------------------------------
    # ESTILOS E INTERFAZ PRINCIPAL
    # -------------------------------------------------

    def configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")

        estilo.configure(
            "Treeview",
            background="white",
            foreground="#1E293B",
            fieldbackground="white",
            rowheight=28,
            font=("Arial", 10)
        )
        estilo.configure(
            "Treeview.Heading",
            background="#1E293B",
            foreground="white",
            font=("Arial", 10, "bold"),
            relief="flat"
        )
        estilo.map(
            "Treeview.Heading",
            background=[("active", "#334155")]
        )
        estilo.map(
            "Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", "#1E3A8A")]
        )

    def crear_interfaz(self):
        self.menu = tk.Frame(
            self.ventana,
            bg="#0F172A",
            width=240
        )
        self.menu.pack(side="left", fill="y")
        self.menu.pack_propagate(False)

        tk.Label(
            self.menu,
            text="INVENTARIO",
            bg="#0F172A",
            fg="white",
            font=("Arial", 20, "bold")
        ).pack(pady=(30, 4))

        tk.Label(
            self.menu,
            text="Control de stock y ventas",
            bg="#0F172A",
            fg="#94A3B8",
            font=("Arial", 10)
        ).pack(pady=(0, 25))

        opciones_menu = [
            ("inicio", "Inicio", self.mostrar_inicio),
            ("inventario", "Inventario", self.mostrar_inventario),
            ("registrar", "Registrar producto", self.formulario_agregar),
            ("venta", "Realizar venta", self.mostrar_realizar_venta),
            ("historial", "Historial de ventas", self.mostrar_historial_ventas),
            ("estadisticas", "Estadísticas", self.mostrar_estadisticas)
        ]

        for clave, texto, comando in opciones_menu:
            self.crear_boton_menu(clave, texto, comando)

        # Aviso de alertas de stock bajo en el menú lateral
        self.etiqueta_alerta_menu = tk.Label(
            self.menu,
            text="",
            bg="#0F172A",
            fg="#FCA5A5",
            font=("Arial", 9, "bold"),
            wraplength=200,
            justify="center"
        )
        self.etiqueta_alerta_menu.pack(side="bottom", pady=(5, 15), padx=12)

        boton_salir = tk.Button(
            self.menu,
            text="Salir",
            command=self.salir,
            bg="#1E293B",
            fg="#FCA5A5",
            activebackground="#7F1D1D",
            activeforeground="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            anchor="w",
            padx=22,
            pady=12,
            cursor="hand2"
        )
        boton_salir.pack(side="bottom", fill="x", padx=14, pady=(5, 10))

        self.contenido = tk.Frame(
            self.ventana,
            bg="#F1F5F9"
        )
        self.contenido.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.actualizar_alerta_menu()

    def crear_boton_menu(self, clave, texto, comando):
        boton = tk.Button(
            self.menu,
            text=texto,
            command=comando,
            bg="#1E293B",
            fg="#E2E8F0",
            activebackground="#2563EB",
            activeforeground="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            anchor="w",
            padx=22,
            pady=12,
            cursor="hand2"
        )
        boton.pack(fill="x", padx=14, pady=4)
        self.botones_menu[clave] = boton

    def marcar_menu_activo(self, clave_activa):
        for clave, boton in self.botones_menu.items():
            if clave == clave_activa:
                boton.config(bg="#2563EB", fg="white")
            else:
                boton.config(bg="#1E293B", fg="#E2E8F0")

    def limpiar_contenido(self):
        for widget in self.contenido.winfo_children():
            widget.destroy()

    def crear_titulo(self, titulo, descripcion=""):
        encabezado = tk.Frame(self.contenido, bg="#F1F5F9")
        encabezado.pack(fill="x", padx=32, pady=(24, 10))

        tk.Label(
            encabezado,
            text=titulo,
            bg="#F1F5F9",
            fg="#0F172A",
            font=("Arial", 22, "bold")
        ).pack(anchor="w")

        if descripcion:
            tk.Label(
                encabezado,
                text=descripcion,
                bg="#F1F5F9",
                fg="#64748B",
                font=("Arial", 10)
            ).pack(anchor="w", pady=(3, 0))

    def crear_tarjeta(self, padre, titulo, valor, color_valor="#2563EB"):
        tarjeta = tk.Frame(
            padre,
            bg="white",
            padx=18,
            pady=18,
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )
        tarjeta.pack(
            side="left",
            expand=True,
            fill="both",
            padx=8
        )

        tk.Label(
            tarjeta,
            text=titulo,
            bg="white",
            fg="#64748B",
            font=("Arial", 10, "bold")
        ).pack(anchor="w")

        etiqueta_valor = tk.Label(
            tarjeta,
            text=str(valor),
            bg="white",
            fg=color_valor,
            font=("Arial", 20, "bold")
        )
        etiqueta_valor.pack(anchor="w", pady=(10, 0))

        return etiqueta_valor

    # -------------------------------------------------
    # ACTUALIZACIÓN DE DATOS
    # -------------------------------------------------

    def guardar_datos(self):
        try:
            guardar_productos(self.productos)
            self.actualizar_alerta_menu()
            return True
        except RuntimeError as error:
            messagebox.showerror("Error al guardar", str(error))
            return False

    def guardar_datos_ventas(self):
        try:
            guardar_ventas(self.ventas)
            return True
        except RuntimeError as error:
            messagebox.showerror("Error al guardar ventas", str(error))
            return False

    def actualizar_alerta_menu(self):
        bajo_stock = [
            producto for producto in self.productos
            if producto.tiene_stock_bajo()
        ]
        if bajo_stock:
            self.etiqueta_alerta_menu.config(
                text=f"⚠ {len(bajo_stock)} producto(s) con stock bajo",
                fg="#FCA5A5"
            )
        else:
            self.etiqueta_alerta_menu.config(
                text="✔ Stock en niveles normales",
                fg="#86EFAC"
            )

    def actualizar_resumen(self):
        self.actualizar_alerta_menu()

        if not hasattr(self, "tarjetas"):
            return

        try:
            if not all(
                widget.winfo_exists()
                for widget in self.tarjetas.values()
            ):
                return

            datos = generar_reporte(self.productos, self.ventas)
            cantidad_alertas = len(datos["productos_stock_bajo"])

            valores = {
                "Productos registrados": datos["total_productos"],
                "Unidades disponibles": datos["total_unidades"],
                "Valor del inventario": f'S/ {datos["valor_inventario"]:.2f}',
                "Ventas realizadas": datos["total_ventas"],
                "Alertas de stock bajo": cantidad_alertas
            }

            for nombre, valor in valores.items():
                if nombre in self.tarjetas:
                    self.tarjetas[nombre].config(text=str(valor))

            if "Alertas de stock bajo" in self.tarjetas:
                color = "#DC2626" if cantidad_alertas > 0 else "#16A34A"
                self.tarjetas["Alertas de stock bajo"].config(fg=color)

        except tk.TclError:
            return

    def actualizar_tabla(self, solo_stock_bajo=False):
        if not hasattr(self, "tabla"):
            return

        if not self.tabla.winfo_exists():
            return

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        for producto in self.productos:
            if solo_stock_bajo and not producto.tiene_stock_bajo():
                continue

            es_bajo = producto.tiene_stock_bajo()
            estado = "Stock bajo" if es_bajo else "Normal"
            tag = ("stock_bajo",) if es_bajo else ()

            self.tabla.insert(
                "",
                "end",
                values=(
                    producto.codigo,
                    producto.nombre,
                    producto.categoria,
                    f"S/ {producto.costo:.2f}",
                    f"S/ {producto.precio:.2f}",
                    producto.stock,
                    producto.stock_minimo,
                    estado
                ),
                tags=tag
            )

        self.actualizar_resumen()

    # -------------------------------------------------
    # PANEL DE INICIO
    # -------------------------------------------------

    def mostrar_inicio(self):
        self.marcar_menu_activo("inicio")
        self.limpiar_contenido()
        self.crear_titulo(
            "Panel principal",
            "Resumen general del inventario, ventas y alertas de stock"
        )

        datos = generar_reporte(self.productos, self.ventas)
        productos_bajo_stock = datos["productos_stock_bajo"]

        contenedor = tk.Frame(self.contenido, bg="#F1F5F9")
        contenedor.pack(fill="x", padx=24, pady=10)

        self.tarjetas = {}
        self.tarjetas["Productos registrados"] = self.crear_tarjeta(
            contenedor,
            "Productos registrados",
            datos["total_productos"],
            "#2563EB"
        )
        self.tarjetas["Unidades disponibles"] = self.crear_tarjeta(
            contenedor,
            "Unidades disponibles",
            datos["total_unidades"],
            "#0284C7"
        )
        self.tarjetas["Valor del inventario"] = self.crear_tarjeta(
            contenedor,
            "Valor del inventario",
            f'S/ {datos["valor_inventario"]:.2f}',
            "#0F766E"
        )
        self.tarjetas["Ventas realizadas"] = self.crear_tarjeta(
            contenedor,
            "Ventas realizadas",
            datos["total_ventas"],
            "#7C3AED"
        )
        self.tarjetas["Alertas de stock bajo"] = self.crear_tarjeta(
            contenedor,
            "Alertas de stock bajo",
            len(productos_bajo_stock),
            "#DC2626" if productos_bajo_stock else "#16A34A"
        )

        # Panel de alertas de stock bajo
        marco_alertas = tk.Frame(
            self.contenido,
            bg="white",
            padx=22,
            pady=18,
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )
        marco_alertas.pack(fill="both", expand=True, padx=32, pady=(15, 25))

        tk.Label(
            marco_alertas,
            text="Alertas de stock bajo",
            bg="white",
            fg="#0F172A",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(0, 8))

        if not productos_bajo_stock:
            tk.Label(
                marco_alertas,
                text="Todos los productos tienen stock por encima de su mínimo configurado.",
                bg="white",
                fg="#16A34A",
                font=("Arial", 11)
            ).pack(anchor="w", pady=10)
        else:
            tk.Label(
                marco_alertas,
                text=(
                    "Los siguientes productos han alcanzado o bajado de su stock mínimo. "
                    "Puedes modificar el mínimo de cada producto desde el botón Editar en Inventario."
                ),
                bg="white",
                fg="#64748B",
                font=("Arial", 10)
            ).pack(anchor="w", pady=(0, 10))

            columnas = ("codigo", "nombre", "categoria", "stock", "minimo")
            tabla_alertas = ttk.Treeview(
                marco_alertas,
                columns=columnas,
                show="headings",
                height=8
            )
            tabla_alertas.tag_configure(
                "alerta",
                background="#FEE2E2",
                foreground="#991B1B"
            )

            encabezados = {
                "codigo": "Código",
                "nombre": "Producto",
                "categoria": "Categoría",
                "stock": "Stock actual",
                "minimo": "Stock mínimo"
            }

            for col in columnas:
                tabla_alertas.heading(col, text=encabezados[col])
                tabla_alertas.column(col, anchor="center", width=150)

            for producto in productos_bajo_stock:
                tabla_alertas.insert(
                    "",
                    "end",
                    values=(
                        producto.codigo,
                        producto.nombre,
                        producto.categoria,
                        producto.stock,
                        producto.stock_minimo
                    ),
                    tags=("alerta",)
                )

            tabla_alertas.pack(fill="both", expand=True)

    # -------------------------------------------------
    # INVENTARIO
    # -------------------------------------------------

    def mostrar_inventario(self):
        self.marcar_menu_activo("inventario")
        self.limpiar_contenido()

        self.crear_titulo(
            "Inventario de productos",
            "Consulta, busca, edita o elimina productos. Los productos con stock bajo se resaltan en rojo."
        )

        zona_busqueda = tk.Frame(self.contenido, bg="#F1F5F9")
        zona_busqueda.pack(fill="x", padx=32, pady=8)

        tk.Label(
            zona_busqueda,
            text="Buscar producto:",
            bg="#F1F5F9",
            fg="#1E293B",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        self.entrada_busqueda = tk.Entry(
            zona_busqueda,
            font=("Arial", 11),
            width=28
        )
        self.entrada_busqueda.pack(side="left", padx=10)

        tk.Button(
            zona_busqueda,
            text="Buscar",
            command=self.buscar_en_tabla,
            bg="#2563EB",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2"
        ).pack(side="left", padx=4)

        tk.Button(
            zona_busqueda,
            text="Mostrar todos",
            command=lambda: self.actualizar_tabla(False),
            bg="#64748B",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2"
        ).pack(side="left", padx=4)

        tk.Button(
            zona_busqueda,
            text="Solo stock bajo",
            command=lambda: self.actualizar_tabla(True),
            bg="#DC2626",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2"
        ).pack(side="left", padx=4)

        columnas = (
            "codigo",
            "nombre",
            "categoria",
            "costo",
            "precio",
            "stock",
            "stock_minimo",
            "estado"
        )

        marco_tabla = tk.Frame(self.contenido, bg="#F1F5F9")
        marco_tabla.pack(
            fill="both",
            expand=True,
            padx=32,
            pady=12
        )

        self.tabla = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings",
            height=15
        )
        self.tabla.tag_configure(
            "stock_bajo",
            background="#FEE2E2",
            foreground="#991B1B"
        )

        encabezados = {
            "codigo": "Código",
            "nombre": "Nombre",
            "categoria": "Categoría",
            "costo": "Costo (S/)",
            "precio": "Precio (S/)",
            "stock": "Stock",
            "stock_minimo": "Mínimo",
            "estado": "Estado"
        }

        anchos = {
            "codigo": 90,
            "nombre": 190,
            "categoria": 130,
            "costo": 100,
            "precio": 100,
            "stock": 80,
            "stock_minimo": 80,
            "estado": 100
        }

        for columna in columnas:
            self.tabla.heading(columna, text=encabezados[columna])
            self.tabla.column(
                columna,
                width=anchos[columna],
                anchor="center"
            )

        scroll = ttk.Scrollbar(
            marco_tabla,
            orient="vertical",
            command=self.tabla.yview
        )
        self.tabla.configure(yscrollcommand=scroll.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        zona_botones = tk.Frame(self.contenido, bg="#F1F5F9")
        zona_botones.pack(pady=(4, 16))

        tk.Button(
            zona_botones,
            text="Editar producto / stock mínimo",
            command=self.editar_seleccionado,
            bg="#D97706",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=18,
            pady=10,
            cursor="hand2"
        ).pack(side="left", padx=8)

        tk.Button(
            zona_botones,
            text="Eliminar producto",
            command=self.eliminar_seleccionado,
            bg="#DC2626",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=18,
            pady=10,
            cursor="hand2"
        ).pack(side="left", padx=8)

        self.actualizar_tabla()

    def buscar_en_tabla(self):
        termino = self.entrada_busqueda.get().strip().lower()

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        for producto in self.productos:
            if (
                termino in producto.codigo.lower()
                or termino in producto.nombre.lower()
                or termino in producto.categoria.lower()
            ):
                es_bajo = producto.tiene_stock_bajo()
                estado = "Stock bajo" if es_bajo else "Normal"
                tag = ("stock_bajo",) if es_bajo else ()

                self.tabla.insert(
                    "",
                    "end",
                    values=(
                        producto.codigo,
                        producto.nombre,
                        producto.categoria,
                        f"S/ {producto.costo:.2f}",
                        f"S/ {producto.precio:.2f}",
                        producto.stock,
                        producto.stock_minimo,
                        estado
                    ),
                    tags=tag
                )

    # -------------------------------------------------
    # REGISTRAR / EDITAR PRODUCTO
    # -------------------------------------------------

    def formulario_agregar(self):
        self.mostrar_formulario("Registrar nuevo producto")

    def mostrar_formulario(self, titulo, producto=None):
        ventana_form = tk.Toplevel(self.ventana)
        ventana_form.title(titulo)
        ventana_form.geometry("440x640")
        ventana_form.resizable(False, False)
        ventana_form.configure(bg="white")
        ventana_form.transient(self.ventana)
        ventana_form.grab_set()

        tk.Label(
            ventana_form,
            text=titulo,
            bg="white",
            fg="#0F172A",
            font=("Arial", 17, "bold")
        ).pack(pady=20)

        campos = [
            ("Código", "codigo", ""),
            ("Nombre del Producto", "nombre", ""),
            ("Categoría", "categoria", ""),
            ("Precio de venta (S/)", "precio", ""),
            ("Costo de compra (S/)", "costo", "0.00"),
            ("Stock actual", "stock", ""),
            ("Stock mínimo para alerta", "stock_minimo", "5")
        ]

        entradas = {}

        for etiqueta, clave, valor_defecto in campos:
            tk.Label(
                ventana_form,
                text=etiqueta,
                bg="white",
                fg="#334155",
                font=("Arial", 10, "bold")
            ).pack(anchor="w", padx=45)

            entrada = tk.Entry(
                ventana_form,
                font=("Arial", 11),
                width=38
            )
            entrada.pack(padx=45, pady=(4, 10))

            if producto:
                valor = getattr(producto, clave)
                entrada.insert(0, str(valor))
            elif valor_defecto:
                entrada.insert(0, valor_defecto)

            if producto and clave == "codigo":
                entrada.config(state="disabled")

            entradas[clave] = entrada

        def obtener_valor(clave):
            if producto and clave == "codigo":
                return producto.codigo
            return entradas[clave].get().strip()

        def guardar():
            try:
                datos = {
                    clave: obtener_valor(clave)
                    for clave in entradas
                }

                if not all(str(valor).strip() for valor in datos.values()):
                    raise ValueError("Completa todos los campos.")

                if producto:
                    actualizar_producto(
                        self.productos,
                        producto.codigo,
                        datos
                    )
                    mensaje = "Producto actualizado correctamente."
                else:
                    agregar_producto(self.productos, datos)
                    mensaje = "Producto registrado correctamente."

                if not self.guardar_datos():
                    return

                messagebox.showinfo("Éxito", mensaje)
                ventana_form.destroy()

                self.actualizar_tabla()
                self.actualizar_resumen()

            except ValueError as error:
                messagebox.showerror("Datos incorrectos", str(error))

        tk.Button(
            ventana_form,
            text="Guardar producto",
            command=guardar,
            bg="#2563EB",
            fg="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            padx=25,
            pady=10,
            cursor="hand2"
        ).pack(pady=14)

    def editar_seleccionado(self):
        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Aviso",
                "Selecciona un producto para editar."
            )
            return

        valores = self.tabla.item(seleccion[0], "values")
        producto = buscar_producto(self.productos, valores[0])

        if producto:
            self.mostrar_formulario(
                "Editar producto",
                producto
            )

    def eliminar_seleccionado(self):
        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Aviso",
                "Selecciona un producto para eliminar."
            )
            return

        valores = self.tabla.item(seleccion[0], "values")
        codigo = valores[0]

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Deseas eliminar el producto {valores[1]}?"
        )

        if confirmar:
            try:
                eliminar_producto(self.productos, codigo)

                if not self.guardar_datos():
                    return

                self.actualizar_tabla()

                messagebox.showinfo(
                    "Éxito",
                    "Producto eliminado correctamente."
                )

            except ValueError as error:
                messagebox.showerror("Error", str(error))

    # -------------------------------------------------
    # REALIZAR VENTA
    # -------------------------------------------------

    def mostrar_realizar_venta(self):
        self.marcar_menu_activo("venta")
        self.limpiar_contenido()
        self.carrito = []

        self.crear_titulo(
            "Realizar venta",
            "Agrega productos al carrito, revisa el cálculo de IGV (18%) y confirma la venta."
        )

        # Zona superior: selección de producto y cantidad
        panel_agregar = tk.Frame(
            self.contenido,
            bg="white",
            padx=20,
            pady=16,
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )
        panel_agregar.pack(fill="x", padx=32, pady=(5, 12))

        tk.Label(
            panel_agregar,
            text="Producto:",
            bg="white",
            fg="#1E293B",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        opciones_productos = [
            f"{p.codigo} - {p.nombre} (Stock: {p.stock} | S/ {p.precio:.2f})"
            for p in self.productos
            if p.stock > 0
        ]

        self.combo_producto_venta = ttk.Combobox(
            panel_agregar,
            values=opciones_productos,
            state="readonly",
            width=48,
            font=("Arial", 10)
        )
        self.combo_producto_venta.pack(side="left", padx=10)
        if opciones_productos:
            self.combo_producto_venta.current(0)

        tk.Label(
            panel_agregar,
            text="Cantidad:",
            bg="white",
            fg="#1E293B",
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=(10, 5))

        self.entrada_cantidad_venta = tk.Entry(
            panel_agregar,
            font=("Arial", 11),
            width=8
        )
        self.entrada_cantidad_venta.insert(0, "1")
        self.entrada_cantidad_venta.pack(side="left", padx=5)

        tk.Button(
            panel_agregar,
            text="Agregar al carrito",
            command=self.agregar_al_carrito,
            bg="#2563EB",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=16,
            pady=7,
            cursor="hand2"
        ).pack(side="left", padx=12)

        # Zona central: tabla del carrito y resumen de pago
        zona_central = tk.Frame(self.contenido, bg="#F1F5F9")
        zona_central.pack(fill="both", expand=True, padx=32, pady=8)

        marco_carrito = tk.Frame(zona_central, bg="#F1F5F9")
        marco_carrito.pack(side="left", fill="both", expand=True)

        columnas = ("codigo", "nombre", "cantidad", "precio", "subtotal")
        self.tabla_carrito = ttk.Treeview(
            marco_carrito,
            columns=columnas,
            show="headings",
            height=13
        )

        encabezados = {
            "codigo": "Código",
            "nombre": "Producto",
            "cantidad": "Cantidad",
            "precio": "Precio Unit.",
            "subtotal": "Subtotal"
        }
        anchos = {
            "codigo": 90,
            "nombre": 210,
            "cantidad": 80,
            "precio": 110,
            "subtotal": 110
        }

        for col in columnas:
            self.tabla_carrito.heading(col, text=encabezados[col])
            self.tabla_carrito.column(col, width=anchos[col], anchor="center")

        self.tabla_carrito.pack(fill="both", expand=True)

        botones_carrito = tk.Frame(marco_carrito, bg="#F1F5F9")
        botones_carrito.pack(fill="x", pady=10)

        tk.Button(
            botones_carrito,
            text="Quitar seleccionado",
            command=self.quitar_del_carrito,
            bg="#D97706",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2"
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            botones_carrito,
            text="Vaciar carrito",
            command=self.vaciar_carrito,
            bg="#64748B",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2"
        ).pack(side="left")

        # Panel derecho: totales e IGV
        panel_totales = tk.Frame(
            zona_central,
            bg="white",
            width=290,
            padx=22,
            pady=22,
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )
        panel_totales.pack(side="right", fill="y", padx=(18, 0), pady=(0, 42))
        panel_totales.pack_propagate(False)

        tk.Label(
            panel_totales,
            text="Resumen de venta",
            bg="white",
            fg="#0F172A",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(0, 18))

        self.lbl_subtotal_venta = tk.Label(
            panel_totales,
            text="Subtotal: S/ 0.00",
            bg="white",
            fg="#475569",
            font=("Arial", 12)
        )
        self.lbl_subtotal_venta.pack(anchor="w", pady=6)

        self.lbl_igv_venta = tk.Label(
            panel_totales,
            text=f"IGV ({int(IGV_TASA * 100)}%): S/ 0.00",
            bg="white",
            fg="#475569",
            font=("Arial", 12)
        )
        self.lbl_igv_venta.pack(anchor="w", pady=6)

        ttk.Separator(panel_totales, orient="horizontal").pack(fill="x", pady=14)

        self.lbl_total_venta = tk.Label(
            panel_totales,
            text="Total: S/ 0.00",
            bg="white",
            fg="#16A34A",
            font=("Arial", 18, "bold")
        )
        self.lbl_total_venta.pack(anchor="w", pady=6)

        tk.Button(
            panel_totales,
            text="Confirmar venta",
            command=self.confirmar_venta,
            bg="#16A34A",
            fg="white",
            font=("Arial", 12, "bold"),
            relief="flat",
            pady=12,
            cursor="hand2"
        ).pack(side="bottom", fill="x")

    def agregar_al_carrito(self):
        seleccion = self.combo_producto_venta.get()
        if not seleccion:
            messagebox.showwarning("Aviso", "No hay productos disponibles con stock.")
            return

        codigo = seleccion.split(" - ")[0].strip()
        producto = buscar_producto(self.productos, codigo)

        if producto is None:
            messagebox.showerror("Error", "No se encontró el producto seleccionado.")
            return

        try:
            cantidad = int(self.entrada_cantidad_venta.get().strip())
            if cantidad <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingresa una cantidad válida mayor a 0.")
            return

        cantidad_en_carrito = 0
        for item in self.carrito:
            if item["codigo"] == codigo:
                cantidad_en_carrito = item["cantidad"]
                break

        if cantidad_en_carrito + cantidad > producto.stock:
            messagebox.showwarning(
                "Stock insuficiente",
                f"Solo quedan {producto.stock} unidades de {producto.nombre}."
            )
            return

        encontrado = False
        for item in self.carrito:
            if item["codigo"] == codigo:
                item["cantidad"] += cantidad
                encontrado = True
                break

        if not encontrado:
            self.carrito.append({
                "codigo": producto.codigo,
                "nombre": producto.nombre,
                "cantidad": cantidad,
                "precio": producto.precio
            })

        self.actualizar_tabla_carrito()

    def quitar_del_carrito(self):
        seleccion = self.tabla_carrito.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona un producto del carrito.")
            return

        valores = self.tabla_carrito.item(seleccion[0], "values")
        codigo = valores[0]

        self.carrito = [item for item in self.carrito if item["codigo"] != codigo]
        self.actualizar_tabla_carrito()

    def vaciar_carrito(self):
        self.carrito = []
        self.actualizar_tabla_carrito()

    def actualizar_tabla_carrito(self):
        for fila in self.tabla_carrito.get_children():
            self.tabla_carrito.delete(fila)

        subtotal = 0.0
        for item in self.carrito:
            sub_item = item["precio"] * item["cantidad"]
            subtotal += sub_item
            self.tabla_carrito.insert(
                "",
                "end",
                values=(
                    item["codigo"],
                    item["nombre"],
                    item["cantidad"],
                    f'S/ {item["precio"]:.2f}',
                    f"S/ {sub_item:.2f}"
                )
            )

        igv = round(subtotal * IGV_TASA, 2)
        total = round(subtotal + igv, 2)

        self.lbl_subtotal_venta.config(text=f"Subtotal: S/ {subtotal:.2f}")
        self.lbl_igv_venta.config(text=f"IGV ({int(IGV_TASA * 100)}%): S/ {igv:.2f}")
        self.lbl_total_venta.config(text=f"Total: S/ {total:.2f}")

    def confirmar_venta(self):
        try:
            venta = realizar_venta(self.productos, self.ventas, self.carrito)

            if not self.guardar_datos() or not self.guardar_datos_ventas():
                return

            # Verificar si algún producto vendido quedó con stock bajo
            alertas = []
            for item in venta.items:
                producto = buscar_producto(self.productos, item["codigo"])
                if producto and producto.tiene_stock_bajo():
                    alertas.append(
                        f"• {producto.nombre}: {producto.stock} unid. "
                        f"(mínimo: {producto.stock_minimo})"
                    )

            mensaje = (
                f"Venta {venta.id_venta} registrada.\n"
                f"Subtotal: S/ {venta.subtotal:.2f}\n"
                f"IGV (18%): S/ {venta.igv:.2f}\n"
                f"Total: S/ {venta.total:.2f}"
            )
            messagebox.showinfo("Venta realizada", mensaje)

            if alertas:
                messagebox.showwarning(
                    "Alerta de stock bajo",
                    "Los siguientes productos quedaron con stock bajo:\n\n"
                    + "\n".join(alertas)
                )

            self.mostrar_realizar_venta()

        except ValueError as error:
            messagebox.showerror("No se pudo realizar la venta", str(error))

    # -------------------------------------------------
    # HISTORIAL DE VENTAS
    # -------------------------------------------------

    def mostrar_historial_ventas(self):
        self.marcar_menu_activo("historial")
        self.limpiar_contenido()

        self.crear_titulo(
            "Historial de ventas",
            "Consulta todas las ventas registradas, su IGV y el detalle de productos vendidos."
        )

        marco_superior = tk.Frame(self.contenido, bg="#F1F5F9")
        marco_superior.pack(fill="both", expand=True, padx=32, pady=(5, 10))

        columnas = (
            "id_venta",
            "fecha",
            "productos",
            "subtotal",
            "igv",
            "total",
            "ganancia"
        )

        self.tabla_ventas = ttk.Treeview(
            marco_superior,
            columns=columnas,
            show="headings",
            height=9
        )

        encabezados = {
            "id_venta": "ID Venta",
            "fecha": "Fecha y hora",
            "productos": "Cant. Items",
            "subtotal": "Subtotal",
            "igv": "IGV (18%)",
            "total": "Total",
            "ganancia": "Ganancia"
        }
        anchos = {
            "id_venta": 90,
            "fecha": 170,
            "productos": 90,
            "subtotal": 110,
            "igv": 110,
            "total": 110,
            "ganancia": 110
        }

        for col in columnas:
            self.tabla_ventas.heading(col, text=encabezados[col])
            self.tabla_ventas.column(col, width=anchos[col], anchor="center")

        scroll_ventas = ttk.Scrollbar(
            marco_superior,
            orient="vertical",
            command=self.tabla_ventas.yview
        )
        self.tabla_ventas.configure(yscrollcommand=scroll_ventas.set)

        self.tabla_ventas.pack(side="left", fill="both", expand=True)
        scroll_ventas.pack(side="right", fill="y")

        for venta in reversed(self.ventas):
            total_items = sum(item["cantidad"] for item in venta.items)
            self.tabla_ventas.insert(
                "",
                "end",
                values=(
                    venta.id_venta,
                    venta.fecha,
                    total_items,
                    f"S/ {venta.subtotal:.2f}",
                    f"S/ {venta.igv:.2f}",
                    f"S/ {venta.total:.2f}",
                    f"S/ {venta.ganancia:.2f}"
                )
            )

        # Detalle de la venta seleccionada
        tk.Label(
            self.contenido,
            text="Detalle de la venta seleccionada (haz clic en una fila)",
            bg="#F1F5F9",
            fg="#1E293B",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", padx=32, pady=(6, 4))

        marco_detalle = tk.Frame(self.contenido, bg="#F1F5F9")
        marco_detalle.pack(fill="both", expand=True, padx=32, pady=(0, 20))

        cols_det = ("codigo", "nombre", "cantidad", "precio", "subtotal")
        self.tabla_detalle_venta = ttk.Treeview(
            marco_detalle,
            columns=cols_det,
            show="headings",
            height=6
        )

        encabezados_det = {
            "codigo": "Código",
            "nombre": "Producto",
            "cantidad": "Cantidad",
            "precio": "Precio Unit.",
            "subtotal": "Subtotal"
        }

        for col in cols_det:
            self.tabla_detalle_venta.heading(col, text=encabezados_det[col])
            self.tabla_detalle_venta.column(col, anchor="center", width=140)

        self.tabla_detalle_venta.pack(fill="both", expand=True)

        self.tabla_ventas.bind("<<TreeviewSelect>>", self.mostrar_detalle_venta)

    def mostrar_detalle_venta(self, _evento):
        seleccion = self.tabla_ventas.selection()
        if not seleccion:
            return

        id_venta = self.tabla_ventas.item(seleccion[0], "values")[0]

        for fila in self.tabla_detalle_venta.get_children():
            self.tabla_detalle_venta.delete(fila)

        for venta in self.ventas:
            if venta.id_venta == id_venta:
                for item in venta.items:
                    self.tabla_detalle_venta.insert(
                        "",
                        "end",
                        values=(
                            item["codigo"],
                            item["nombre"],
                            item["cantidad"],
                            f'S/ {item["precio_unitario"]:.2f}',
                            f'S/ {item["subtotal"]:.2f}'
                        )
                    )
                break

    # -------------------------------------------------
    # ESTADÍSTICAS Y MARGEN DE GANANCIA
    # -------------------------------------------------

    def mostrar_estadisticas(self):
        self.marcar_menu_activo("estadisticas")
        self.limpiar_contenido()

        self.crear_titulo(
            "Estadísticas y margen de ganancias",
            "Resumen financiero de ventas, inventario y margen de ganancia por producto."
        )

        datos = calcular_estadisticas(self.productos, self.ventas)

        # Tarjetas superiores de estadísticas
        contenedor = tk.Frame(self.contenido, bg="#F1F5F9")
        contenedor.pack(fill="x", padx=24, pady=8)

        self.crear_tarjeta(
            contenedor,
            "Ingresos por ventas",
            f'S/ {datos["ingresos_totales"]:.2f}',
            "#2563EB"
        )
        self.crear_tarjeta(
            contenedor,
            "IGV acumulado (18%)",
            f'S/ {datos["igv_total"]:.2f}',
            "#D97706"
        )
        self.crear_tarjeta(
            contenedor,
            "Ganancia por ventas",
            f'S/ {datos["ganancia_realizada"]:.2f}',
            "#16A34A"
        )
        self.crear_tarjeta(
            contenedor,
            "Margen promedio",
            f'{datos["margen_promedio"]:.1f}%',
            "#7C3AED"
        )

        # Resumen secundario de inventario
        marco_resumen = tk.Frame(
            self.contenido,
            bg="white",
            padx=20,
            pady=12,
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )
        marco_resumen.pack(fill="x", padx=32, pady=10)

        texto_resumen = (
            f'Valor de venta del inventario: S/ {datos["valor_inventario"]:.2f}    |    '
            f'Costo del inventario: S/ {datos["costo_inventario"]:.2f}    |    '
            f'Ganancia potencial: S/ {datos["ganancia_potencial"]:.2f}'
        )
        tk.Label(
            marco_resumen,
            text=texto_resumen,
            bg="white",
            fg="#1E293B",
            font=("Arial", 11, "bold")
        ).pack(anchor="w")

        # Tabla de margen de ganancias por producto
        tk.Label(
            self.contenido,
            text="Margen de ganancia por producto",
            bg="#F1F5F9",
            fg="#0F172A",
            font=("Arial", 13, "bold")
        ).pack(anchor="w", padx=32, pady=(10, 6))

        marco_tabla = tk.Frame(self.contenido, bg="#F1F5F9")
        marco_tabla.pack(fill="both", expand=True, padx=32, pady=(0, 10))

        columnas = ("codigo", "nombre", "costo", "precio", "ganancia", "margen")
        tabla_margen = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings",
            height=10
        )

        encabezados = {
            "codigo": "Código",
            "nombre": "Producto",
            "costo": "Costo (S/)",
            "precio": "Precio Venta (S/)",
            "ganancia": "Ganancia Unit. (S/)",
            "margen": "Margen (%)"
        }

        for col in columnas:
            tabla_margen.heading(col, text=encabezados[col])
            tabla_margen.column(col, anchor="center", width=140)

        scroll_margen = ttk.Scrollbar(
            marco_tabla,
            orient="vertical",
            command=tabla_margen.yview
        )
        tabla_margen.configure(yscrollcommand=scroll_margen.set)

        tabla_margen.pack(side="left", fill="both", expand=True)
        scroll_margen.pack(side="right", fill="y")

        for item in datos["margenes_productos"]:
            tabla_margen.insert(
                "",
                "end",
                values=(
                    item["codigo"],
                    item["nombre"],
                    f'S/ {item["costo"]:.2f}',
                    f'S/ {item["precio"]:.2f}',
                    f'S/ {item["ganancia_unitaria"]:.2f}',
                    f'{item["margen"]:.1f}%'
                )
            )

        # Categorías al pie
        if datos["categorias"]:
            resumen_cat = "   •   ".join(
                f"{cat}: {cant}"
                for cat, cant in datos["categorias"].items()
            )
            tk.Label(
                self.contenido,
                text=f"Productos por categoría:   {resumen_cat}",
                bg="#F1F5F9",
                fg="#475569",
                font=("Arial", 10)
            ).pack(anchor="w", padx=32, pady=(4, 14))

    # -------------------------------------------------
    # SALIR
    # -------------------------------------------------

    def salir(self):
        confirmar = messagebox.askyesno(
            "Salir",
            "¿Estás seguro de que deseas cerrar el sistema?"
        )

        if confirmar:
            self.ventana.destroy()


# -------------------------------------------------
# EJECUCIÓN DEL PROGRAMA
# -------------------------------------------------

if __name__ == "__main__":
    ventana = tk.Tk()
    aplicacion = AplicacionInventario(ventana)
    ventana.mainloop()
