import sqlite3
import pandas as pd
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog


# ============================================================
# CONFIGURACIÓN
# ============================================================

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class AppVehiculos(ctk.CTk):

    def __init__(self):
        super().__init__()

        # ====================================================
        # VENTANA
        # ====================================================

        self.title("Control de Vehículos")

        # Tamaño inicial
        self.geometry("1400x750")

        # Tamaño mínimo
        self.minsize(100, 100)

        # Base de datos
        self.DB_NAME = "mi_base_de_datos.db"

        # Tabla
        self.TABLA_NAME = "datos"

        # Resultado actual
        self.df_actual = pd.DataFrame()

        # Columnas reales
        self.columnas_bd = []

        # ====================================================
        # VERIFICAR BD
        # ====================================================

        if not self.verificar_base_datos():
            return

        # ====================================================
        # TÍTULO
        # ====================================================

        self.lbl_titulo = ctk.CTkLabel(
            self,
            text="Panel de Control de Vehículos",
            font=ctk.CTkFont(
                size=22,
                weight="bold"
            )
        )

        self.lbl_titulo.pack(
            fill="x",
            padx=20,
            pady=(15, 10)
        )

        # ====================================================
        # CONTENEDOR PRINCIPAL
        # ====================================================

        self.contenedor_principal = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.contenedor_principal.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 20)
        )

        # ====================================================
        # GRID PRINCIPAL
        # ====================================================

        self.contenedor_principal.grid_columnconfigure(
            0,
            weight=1,
            minsize=400
        )

        self.contenedor_principal.grid_columnconfigure(
            1,
            weight=0,
            minsize=280
        )

        self.contenedor_principal.grid_rowconfigure(
            0,
            weight=1
        )

        # ====================================================
        # PANEL IZQUIERDO
        # ====================================================

        self.frame_izquierdo = ctk.CTkFrame(
            self.contenedor_principal
        )

        self.frame_izquierdo.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 8)
        )

        self.frame_izquierdo.grid_columnconfigure(
            0,
            weight=1
        )

        self.frame_izquierdo.grid_rowconfigure(
            1,
            weight=1
        )

        # ====================================================
        # PANEL DERECHO
        # ====================================================

        self.frame_derecho = ctk.CTkFrame(
            self.contenedor_principal
        )

        self.frame_derecho.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(8, 0)
        )

        # ====================================================
        # BUSCADOR
        # ====================================================

        self.frame_filtros = ctk.CTkFrame(
            self.frame_izquierdo
        )

        self.frame_filtros.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        self.frame_filtros.grid_columnconfigure(
            1,
            weight=1
        )

        self.lbl_placa = ctk.CTkLabel(
            self.frame_filtros,
            text="Buscar Placa:"
        )

        self.lbl_placa.grid(
            row=0,
            column=0,
            padx=(10, 5),
            pady=10
        )

        self.txt_buscar_placa = ctk.CTkEntry(
            self.frame_filtros,
            placeholder_text="Ej: AAC500"
        )

        self.txt_buscar_placa.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=5,
            pady=10
        )

        # ENTER
        self.txt_buscar_placa.bind(
            "<Return>",
            self.ejecutar_accion_enter
        )

        # BUSCAR
        self.btn_buscar = ctk.CTkButton(
            self.frame_filtros,
            text="Buscar 🔎",
            width=110,
            command=self.procesar_busqueda
        )

        self.btn_buscar.grid(
            row=0,
            column=2,
            padx=5,
            pady=10
        )

        # EXPORTAR
        self.btn_exportar = ctk.CTkButton(
            self.frame_filtros,
            text="Exportar CSV",
            width=110,
            fg_color="#2e7d32",
            hover_color="#1b5e20",
            command=self.exportar_a_csv
        )

        self.btn_exportar.grid(
            row=0,
            column=3,
            padx=(5, 10),
            pady=10
        )

        # ====================================================
        # CONTADOR
        # ====================================================

        self.lbl_contador = ctk.CTkLabel(
            self.frame_izquierdo,
            text="Registros encontrados: 0",
            font=ctk.CTkFont(
                size=12,
                weight="bold"
            )
        )

        self.lbl_contador.grid(
            row=1,
            column=0,
            sticky="nw",
            padx=10,
            pady=(0, 5)
        )

        # ====================================================
        # TABLA
        # ====================================================

        self.frame_tabla = ctk.CTkFrame(
            self.frame_izquierdo
        )

        self.frame_tabla.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=10,
            pady=(0, 10)
        )

        self.frame_izquierdo.grid_rowconfigure(
            2,
            weight=1
        )

        self.configurar_estilos_tabla()

        self.tabla = None
        self.scrollbar_vertical = None
        self.scrollbar_horizontal = None

        self.inicializar_tabla(
            self.columnas_bd
        )

        # ====================================================
        # FORMULARIO DERECHO
        # ====================================================

        self.frame_derecho.grid_columnconfigure(
            0,
            weight=1
        )

        self.frame_derecho.grid_rowconfigure(
            9,
            weight=1
        )

        self.lbl_form_titulo = ctk.CTkLabel(
            self.frame_derecho,
            text="Gestión de Registro",
            font=ctk.CTkFont(
                size=15,
                weight="bold"
            )
        )

        self.lbl_form_titulo.grid(
            row=0,
            column=0,
            padx=20,
            pady=(15, 10)
        )

        # ====================================================
        # CAMPOS
        # ====================================================

        self.txt_form_placa = self.crear_campo_formulario(
            "Placa:",
            "Ej: AAC500",
            1
        )

        self.txt_form_fecha = self.crear_campo_formulario(
            "Fecha de Matrícula:",
            "Ej: 2024-05-12",
            2
        )

        self.txt_form_pbv = self.crear_campo_formulario(
            "PBV:",
            "",
            3,
            opciones=[
                "LIGERO",
                "MEDIANO",
                "PESADO"
            ]
        )

        self.txt_form_codigo = self.crear_campo_formulario(
            "Código Vehículo:",
            "Código",
            4
        )

        self.txt_form_referencia = self.crear_campo_formulario(
            "Referencia:",
            "Referencia",
            5
        )

        self.txt_form_peso = self.crear_campo_formulario(
            "Peso Autorizado:",
            "Peso",
            6
        )

        self.txt_form_observaciones = self.crear_campo_formulario(
            "Observaciones:",
            "Observaciones",
            7
        )

        # ====================================================
        # BOTONES
        # ====================================================

        self.frame_botones = ctk.CTkFrame(
            self.frame_derecho,
            fg_color="transparent"
        )

        self.frame_botones.grid(
            row=9,
            column=0,
            sticky="sew",
            padx=20,
            pady=10
        )

        self.frame_botones.grid_columnconfigure(
            0,
            weight=1
        )

        # AGREGAR
        self.btn_insertar = ctk.CTkButton(
            self.frame_botones,
            text="Agregar ➕ Vehículo",
            fg_color="#1f538d",
            command=self.ejecutar_insertar
        )

        self.btn_insertar.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=4
        )

        # MODIFICAR
        self.btn_modificar = ctk.CTkButton(
            self.frame_botones,
            text="Modificar ✏ Seleccionado",
            fg_color="#e65100",
            hover_color="#b33600",
            command=self.ejecutar_modificar
        )

        self.btn_modificar.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=4
        )

        # ELIMINAR
        self.btn_eliminar = ctk.CTkButton(
            self.frame_botones,
            text="Eliminar 🗑 Seleccionado",
            fg_color="#c62828",
            hover_color="#9e1c1c",
            command=self.ejecutar_eliminar
        )

        self.btn_eliminar.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=4
        )

        # LIMPIAR
        self.btn_limpiar = ctk.CTkButton(
            self.frame_botones,
            text="Limpiar 🧹 Campos",
            fg_color="#757575",
            hover_color="#616161",
            command=self.limpiar_formulario
        )

        self.btn_limpiar.grid(
            row=3,
            column=0,
            sticky="ew",
            pady=(15, 4)
        )

        # ====================================================
        # PBV
        # ====================================================

        self.actualizar_opciones_combobox()

        # ====================================================
        # FOCO
        # ====================================================

        self.txt_buscar_placa.focus()


    # ========================================================
    # VERIFICAR BD
    # ========================================================

    def verificar_base_datos(self):

        try:

            conexion = sqlite3.connect(
                self.DB_NAME
            )

            cursor = conexion.cursor()

            cursor.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type='table'
                AND name=?
                """,
                (self.TABLA_NAME,)
            )

            if cursor.fetchone() is None:

                conexion.close()

                messagebox.showerror(
                    "Error",
                    f"No existe la tabla '{self.TABLA_NAME}'."
                )

                return False

            cursor.execute(
                f'PRAGMA table_info("{self.TABLA_NAME}")'
            )

            columnas = cursor.fetchall()

            self.columnas_bd = [
                columna[1]
                for columna in columnas
            ]

            if "PLACA" not in self.columnas_bd:

                conexion.close()

                messagebox.showerror(
                    "Error",
                    "La base de datos no contiene "
                    "la columna PLACA."
                )

                return False

            # Índice para búsqueda rápida
            cursor.execute(
                f'''
                CREATE INDEX IF NOT EXISTS
                idx_datos_placa
                ON "{self.TABLA_NAME}" ("PLACA")
                '''
            )

            conexion.commit()
            conexion.close()

            print(
                "BD conectada correctamente."
            )

            print(
                "Columnas:",
                self.columnas_bd
            )

            return True

        except Exception as error:

            messagebox.showerror(
                "Error de Base de Datos",
                str(error)
            )

            return False


    # ========================================================
    # ENTER + COPIAR
    # ========================================================

    def ejecutar_accion_enter(self, event=None):

        texto = (
            self.txt_buscar_placa
            .get()
            .strip()
            .upper()
        )

        if texto:

            self.procesar_busqueda()

            self.clipboard_clear()
            self.clipboard_append(texto)
            self.update()

        return "break"


    # ========================================================
    # ESTILOS
    # ========================================================

    def configurar_estilos_tabla(self):

        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="#2a2d32",
            foreground="white",
            rowheight=28,
            fieldbackground="#2a2d32",
            bd=0
        )

        style.configure(
            "Treeview.Heading",
            background="#1f538d",
            foreground="white",
            font=("Arial", 10, "bold")
        )

        style.map(
            "Treeview",
            background=[
                ("selected", "#1f538d")
            ]
        )


    # ========================================================
    # TABLA REDIMENSIONABLE
    # ========================================================

    def inicializar_tabla(self, columnas):

        if self.tabla:
            self.tabla.destroy()

        if self.scrollbar_vertical:
            self.scrollbar_vertical.destroy()

        if self.scrollbar_horizontal:
            self.scrollbar_horizontal.destroy()

        # Tabla
        self.tabla = ttk.Treeview(
            self.frame_tabla,
            columns=columnas,
            show="headings"
        )

        self.tabla.pack(
            side="left",
            fill="both",
            expand=True
        )

        # Scroll vertical
        self.scrollbar_vertical = ttk.Scrollbar(
            self.frame_tabla,
            orient="vertical",
            command=self.tabla.yview
        )

        self.scrollbar_vertical.pack(
            side="right",
            fill="y"
        )

        # Scroll horizontal
        self.scrollbar_horizontal = ttk.Scrollbar(
            self.frame_tabla,
            orient="horizontal",
            command=self.tabla.xview
        )

        self.scrollbar_horizontal.pack(
            side="bottom",
            fill="x"
        )

        self.tabla.configure(
            yscrollcommand=self.scrollbar_vertical.set,
            xscrollcommand=self.scrollbar_horizontal.set
        )

        # ====================================================
        # COLUMNAS
        # ====================================================

        for col in columnas:

            self.tabla.heading(
                col,
                text=col
            )

            if col == "PLACA":

                ancho = 110

            elif col == "OBSERVACIONES":

                ancho = 250

            elif col == "REFERENCIA":

                ancho = 180

            else:

                ancho = 140

            self.tabla.column(
                col,
                width=ancho,
                minwidth=80,
                anchor="center",
                stretch=True
            )

        self.tabla.bind(
            "<<TreeviewSelect>>",
            self.cargar_registro_seleccionado
        )


    # ========================================================
    # CREAR CAMPO RESPONSIVO
    # ========================================================

    def crear_campo_formulario(
        self,
        etiqueta,
        placeholder,
        fila,
        opciones=None
    ):

        frame = ctk.CTkFrame(
            self.frame_derecho,
            fg_color="transparent"
        )

        frame.grid(
            row=fila,
            column=0,
            sticky="ew",
            padx=20,
            pady=2
        )

        frame.grid_columnconfigure(
            0,
            weight=1
        )

        lbl = ctk.CTkLabel(
            frame,
            text=etiqueta
        )

        lbl.grid(
            row=0,
            column=0,
            sticky="w"
        )

        if opciones is not None:

            componente = ctk.CTkComboBox(
                frame,
                values=opciones
            )

            componente.set("")

        else:

            componente = ctk.CTkEntry(
                frame,
                placeholder_text=placeholder
            )

        componente.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(1, 2)
        )

        return componente


    # ========================================================
    # CARGAR SELECCIONADO
    # ========================================================

    def cargar_registro_seleccionado(
        self,
        event=None
    ):

        seleccion = self.tabla.selection()

        if not seleccion:
            return

        valores = self.tabla.item(
            seleccion,
            "values"
        )

        columnas = list(
            self.tabla["columns"]
        )

        self.limpiar_formulario()

        def obtener(nombre):

            if nombre in columnas:

                posicion = columnas.index(
                    nombre
                )

                if posicion < len(valores):

                    return valores[posicion]

            return ""

        self.txt_form_placa.insert(
            0,
            obtener("PLACA")
        )

        self.txt_form_fecha.insert(
            0,
            obtener("FECHA DE MATRICULA")
        )

        self.txt_form_pbv.set(
            obtener("PBV")
        )

        self.txt_form_codigo.insert(
            0,
            obtener("CODIGO VEHICULO")
        )

        self.txt_form_referencia.insert(
            0,
            obtener("REFERENCIA")
        )

        self.txt_form_peso.insert(
            0,
            obtener("PESO AUTORIZADO")
        )

        self.txt_form_observaciones.insert(
            0,
            obtener("OBSERVACIONES")
        )

        self.txt_form_placa.configure(
            state="disabled"
        )


    # ========================================================
    # LIMPIAR
    # ========================================================

    def limpiar_formulario(self):

        self.txt_form_placa.configure(
            state="normal"
        )

        self.txt_form_placa.delete(
            0,
            "end"
        )

        self.txt_form_fecha.delete(
            0,
            "end"
        )

        self.txt_form_pbv.set("")

        self.txt_form_codigo.delete(
            0,
            "end"
        )

        self.txt_form_referencia.delete(
            0,
            "end"
        )

        self.txt_form_peso.delete(
            0,
            "end"
        )

        self.txt_form_observaciones.delete(
            0,
            "end"
        )

        if self.tabla:

            self.tabla.selection_remove(
                self.tabla.selection()
            )


    # ========================================================
    # PBV
    # ========================================================

    def actualizar_opciones_combobox(self):

        try:

            conexion = sqlite3.connect(
                self.DB_NAME
            )

            cursor = conexion.cursor()

            cursor.execute(
                f'''
                SELECT DISTINCT "PBV"
                FROM "{self.TABLA_NAME}"
                WHERE "PBV" IS NOT NULL
                AND TRIM("PBV") <> ''
                ORDER BY "PBV"
                '''
            )

            resultados = cursor.fetchall()

            conexion.close()

            pbvs = [
                str(x[0]).strip()
                for x in resultados
                if x[0] is not None
            ]

            if pbvs:

                self.txt_form_pbv.configure(
                    values=pbvs
                )

        except Exception as error:

            print(
                "Error PBV:",
                error
            )


    # ========================================================
    # BUSCAR UNA SOLA PLACA
    # ========================================================

    def procesar_busqueda(self):

        termino = (
            self.txt_buscar_placa
            .get()
            .strip()
            .upper()
        )

        if not termino:

            self.lbl_contador.configure(
                text="Registros encontrados: 0"
            )

            return

        try:

            conexion = sqlite3.connect(
                self.DB_NAME
            )

            consulta = f'''
                SELECT *
                FROM "{self.TABLA_NAME}"
                WHERE UPPER("PLACA") = ?
                LIMIT 1
            '''

            df = pd.read_sql_query(
                consulta,
                conexion,
                params=(termino,)
            )

            conexion.close()

            self.df_actual = df.copy()

            self.inicializar_tabla(
                self.columnas_bd
            )

            for _, fila in df.iterrows():

                valores = [
                    "" if pd.isna(x)
                    else str(x)
                    for x in fila.tolist()
                ]

                self.tabla.insert(
                    "",
                    "end",
                    values=valores
                )

            self.lbl_contador.configure(
                text=f"Registros encontrados: {len(df)}"
            )

            if df.empty:

                quiere_registrar = messagebox.askyesno(
                    "Placa No Encontrada",
                    f"La placa '{termino}' no existe.\n\n"
                    "¿Deseas agregarla?"
                )

                if quiere_registrar:

                    self.preparar_nueva_placa(
                        termino
                    )

        except Exception as error:

            messagebox.showerror(
                "Error de búsqueda",
                str(error)
            )


    # ========================================================
    # NUEVA PLACA
    # ========================================================

    def preparar_nueva_placa(
        self,
        placa
    ):

        self.limpiar_formulario()

        self.txt_form_placa.insert(
            0,
            placa
        )

        self.txt_form_placa.configure(
            state="disabled"
        )

        self.txt_form_fecha.focus()

        messagebox.showinfo(
            "Nueva placa",
            f"La placa '{placa}' está lista "
            "para ser registrada."
        )


    # ========================================================
    # INSERTAR
    # ========================================================

    def ejecutar_insertar(self):

        self.txt_form_placa.configure(
            state="normal"
        )

        placa = (
            self.txt_form_placa
            .get()
            .strip()
            .upper()
        )

        fecha = (
            self.txt_form_fecha
            .get()
            .strip()
        )

        pbv = (
            self.txt_form_pbv
            .get()
            .strip()
        )

        codigo = (
            self.txt_form_codigo
            .get()
            .strip()
        )

        referencia = (
            self.txt_form_referencia
            .get()
            .strip()
        )

        peso = (
            self.txt_form_peso
            .get()
            .strip()
        )

        observaciones = (
            self.txt_form_observaciones
            .get()
            .strip()
        )

        if not placa:

            messagebox.showwarning(
                "Faltan Datos",
                "La placa es obligatoria."
            )

            return

        try:

            conexion = sqlite3.connect(
                self.DB_NAME
            )

            cursor = conexion.cursor()

            cursor.execute(
                f'''
                SELECT COUNT(*)
                FROM "{self.TABLA_NAME}"
                WHERE UPPER("PLACA") = ?
                ''',
                (placa,)
            )

            existe = cursor.fetchone()[0]

            if existe > 0:

                conexion.close()

                messagebox.showerror(
                    "Duplicado",
                    f"La placa '{placa}' ya existe."
                )

                return

            campos = {
                "PLACA": placa,
                "FECHA DE MATRICULA": fecha,
                "PBV": pbv,
                "CODIGO VEHICULO": codigo,
                "REFERENCIA": referencia,
                "PESO AUTORIZADO": peso,
                "OBSERVACIONES": observaciones
            }

            columnas = []
            valores = []

            for columna, valor in campos.items():

                if columna in self.columnas_bd:

                    columnas.append(
                        f'"{columna}"'
                    )

                    valores.append(
                        valor if valor else None
                    )

            placeholders = ", ".join(
                ["?"] * len(valores)
            )

            consulta = f'''
                INSERT INTO "{self.TABLA_NAME}"
                ({", ".join(columnas)})
                VALUES ({placeholders})
            '''

            cursor.execute(
                consulta,
                valores
            )

            conexion.commit()
            conexion.close()

            messagebox.showinfo(
                "Éxito",
                f"Vehículo '{placa}' registrado."
            )

            self.limpiar_formulario()

            self.txt_buscar_placa.delete(
                0,
                "end"
            )

            self.txt_buscar_placa.insert(
                0,
                placa
            )

            self.procesar_busqueda()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )


    # ========================================================
    # MODIFICAR
    # ========================================================

    def ejecutar_modificar(self):

        self.txt_form_placa.configure(
            state="normal"
        )

        placa = (
            self.txt_form_placa
            .get()
            .strip()
            .upper()
        )

        self.txt_form_placa.configure(
            state="disabled"
        )

        if not placa:

            messagebox.showwarning(
                "Selección Vacía",
                "Selecciona primero un vehículo."
            )

            return

        campos = {
            "FECHA DE MATRICULA":
                self.txt_form_fecha.get().strip(),

            "PBV":
                self.txt_form_pbv.get().strip(),

            "CODIGO VEHICULO":
                self.txt_form_codigo.get().strip(),

            "REFERENCIA":
                self.txt_form_referencia.get().strip(),

            "PESO AUTORIZADO":
                self.txt_form_peso.get().strip(),

            "OBSERVACIONES":
                self.txt_form_observaciones.get().strip()
        }

        try:

            conexion = sqlite3.connect(
                self.DB_NAME
            )

            cursor = conexion.cursor()

            partes = []
            valores = []

            for columna, valor in campos.items():

                if columna in self.columnas_bd:

                    partes.append(
                        f'"{columna}" = ?'
                    )

                    valores.append(
                        valor if valor else None
                    )

            valores.append(placa)

            consulta = f'''
                UPDATE "{self.TABLA_NAME}"
                SET {", ".join(partes)}
                WHERE UPPER("PLACA") = ?
            '''

            cursor.execute(
                consulta,
                valores
            )

            conexion.commit()

            filas = cursor.rowcount

            conexion.close()

            if filas == 0:

                messagebox.showwarning(
                    "No encontrado",
                    f"No existe '{placa}'."
                )

                return

            messagebox.showinfo(
                "Éxito",
                f"Registro '{placa}' actualizado."
            )

            self.txt_buscar_placa.delete(
                0,
                "end"
            )

            self.txt_buscar_placa.insert(
                0,
                placa
            )

            self.procesar_busqueda()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )


    # ========================================================
    # ELIMINAR
    # ========================================================

    def ejecutar_eliminar(self):

        self.txt_form_placa.configure(
            state="normal"
        )

        placa = (
            self.txt_form_placa
            .get()
            .strip()
            .upper()
        )

        self.txt_form_placa.configure(
            state="disabled"
        )

        if not placa:

            messagebox.showwarning(
                "Selección Vacía",
                "Selecciona un vehículo."
            )

            return

        dialogo = ctk.CTkInputDialog(
            text=(
                f"Para eliminar '{placa}',\n"
                "escribe BORRAR:"
            ),
            title="Confirmar eliminación"
        )

        respuesta = dialogo.get_input()

        if (
            respuesta is None
            or respuesta.strip().upper() != "BORRAR"
        ):

            return

        try:

            conexion = sqlite3.connect(
                self.DB_NAME
            )

            cursor = conexion.cursor()

            cursor.execute(
                f'''
                DELETE FROM "{self.TABLA_NAME}"
                WHERE UPPER("PLACA") = ?
                ''',
                (placa,)
            )

            conexion.commit()

            filas = cursor.rowcount

            conexion.close()

            if filas == 0:

                messagebox.showwarning(
                    "No encontrado",
                    f"No existe '{placa}'."
                )

                return

            messagebox.showinfo(
                "Eliminado",
                f"'{placa}' fue eliminado."
            )

            self.limpiar_formulario()

            self.txt_buscar_placa.delete(
                0,
                "end"
            )

            self.df_actual = pd.DataFrame()

            self.lbl_contador.configure(
                text="Registros encontrados: 0"
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )


    # ========================================================
    # EXPORTAR
    # ========================================================

    def exportar_a_csv(self):

        if self.df_actual.empty:

            messagebox.showwarning(
                "Exportación",
                "No hay ningún registro para exportar."
            )

            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[
                ("Archivos CSV", "*.csv"),
                ("Todos los archivos", "*.*")
            ],
            initialfile="vehiculo_filtrado.csv"
        )

        if not ruta:

            return

        try:

            self.df_actual.to_csv(
                ruta,
                index=False,
                encoding="utf-8-sig"
            )

            messagebox.showinfo(
                "Exportación Exitosa",
                f"Archivo guardado:\n\n{ruta}"
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )


# ============================================================
# EJECUTAR
# ============================================================

if __name__ == "__main__":

    app = AppVehiculos()

    app.mainloop()
