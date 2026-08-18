import sqlite3
import pandas as pd
import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog

# Configuración del diseño visual (Tema oscuro elegante)
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class AppVehiculos(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title(" Control de Vehículos 🚗")
        self.geometry("1100x650")
        self.DB_NAME = "mi_base_de_datos.db"
        self.TABLA_NAME = "vehiculos"
        
        # Verificar o crear base de datos adaptada a tus columnas
        self.verificar_base_datos()
        
        # DataFrame en memoria para almacenar la búsqueda actual (útil para exportar)
        self.df_actual = pd.DataFrame()
        
        # --- DISEÑO DE LA INTERFAZ ---
        # Título Principal
        self.lbl_titulo = ctk.CTkLabel(self, text="Panel de Control de Vehículos", font=ctk.CTkFont(size=22, weight="bold"))
        self.lbl_titulo.pack(pady=15)
        
        # Contenedor Principal (Divide la pantalla en Izquierda: Tabla, Derecha: Formulario)
        self.contenedor_principal = ctk.CTkFrame(self, fg_color="transparent")
        self.contenedor_principal.pack(fill="both", expand=True, padx=20, pady=10)
        
        # --- BLOQUE IZQUIERDO: BUSCADOR Y TABLA ---
        self.frame_izquierdo = ctk.CTkFrame(self.contenedor_principal, fg_color="transparent")
        self.frame_izquierdo.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Contenedor de filtros
        self.frame_filtros = ctk.CTkFrame(self.frame_izquierdo)
        self.frame_filtros.pack(fill="x", pady=(0, 10))
        
        self.lbl_placa = ctk.CTkLabel(self.frame_filtros, text="Buscar Placa:")
        self.lbl_placa.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        self.txt_buscar_placa = ctk.CTkEntry(self.frame_filtros, placeholder_text="Ej: AAC500")
        self.txt_buscar_placa.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        # --- VÍNCULO CON LA TECLA ENTER ---
        # Ejecuta la acción combinada al presionar Enter estando dentro de la caja de texto
        self.txt_buscar_placa.bind("<Return>", self.ejecutar_accion_enter)
        
        # El botón Exportar CSV se desplaza a la columna 2 debido a las eliminaciones
        self.btn_exportar = ctk.CTkButton(self.frame_filtros, text="Exportar CSV", 
                                          fg_color="#2e7d32", hover_color="#1b5e20", width=110, command=self.exportar_a_csv)
        self.btn_exportar.grid(row=0, column=2, padx=10, pady=10)
        
        self.frame_filtros.columnconfigure(1, weight=1)
        
        # Contador de resultados
        self.lbl_contador = ctk.CTkLabel(self.frame_izquierdo, text="Registros encontrados: 0", font=ctk.CTkFont(size=12, weight="bold"))
        self.lbl_contador.pack(anchor="w", pady=5)
        
        # Contenedor para la tabla
        self.frame_tabla = ctk.CTkFrame(self.frame_izquierdo)
        self.frame_tabla.pack(fill="both", expand=True)
        
        # Estilos y referencias de la tabla
        self.configurar_estilos_tabla()
        self.tabla = None
        self.scrollbar = None
        self.inicializar_tabla(["PLACA", "FECHA DE MATRICULA", "PBV"]) # Columnas de tu BD
        
        # --- BLOQUE DERECHO: FORMULARIO CRUD ---
        self.frame_derecho = ctk.CTkFrame(self.contenedor_principal, width=300)
        self.frame_derecho.pack(side="right", fill="y", padx=(10, 0))
        self.frame_derecho.pack_propagate(False) # Mantener ancho fijo
        
        self.lbl_form_titulo = ctk.CTkLabel(self.frame_derecho, text="Gestión de Registro", font=ctk.CTkFont(size=15, weight="bold"))
        self.lbl_form_titulo.pack(pady=15)
        
        # Opciones predeterminadas para el ComboBox de PBV (Peso Bruto Vehicular)
        pbv_defecto = ["LIGERO", "MEDIANO", "PESADO"]
        
        # Campos del formulario adaptados
        self.txt_form_placa = self.crear_campo_formulario("Placa Patente:", "Obligatorio (Ej: AAC500)")
        self.txt_form_fecha = self.crear_campo_formulario("Fecha de Matrícula:", "Ej: 2024-05-12 o Año")
        self.txt_form_pbv = self.crear_campo_formulario("PBV (Peso Bruto):", "", opciones=pbv_defecto)
        
        # Botones de Acción CRUD
        self.btn_insertar = ctk.CTkButton(self.frame_derecho, text="Agregar ➕ Vehículo", fg_color="#1f538d", command=self.ejecutar_insertar)
        self.btn_insertar.pack(fill="x", padx=20, pady=10)
        
        self.btn_modificar = ctk.CTkButton(self.frame_derecho, text="Modificar ✏ Seleccionado", fg_color="#e65100", hover_color="#b33600", command=self.ejecutar_modificar)
        self.btn_modificar.pack(fill="x", padx=20, pady=5)
        
        self.btn_eliminar = ctk.CTkButton(self.frame_derecho, text="Eliminar 🗑 Seleccionado", fg_color="#c62828", hover_color="#9e1c1c", command=self.ejecutar_eliminar)
        self.btn_eliminar.pack(fill="x", padx=20, pady=5)
        
        self.btn_limpiar = ctk.CTkButton(self.frame_derecho, text="Limpiar 🧹 Campos", fg_color="#757575", hover_color="#616161", command=self.limpiar_formulario)
        self.btn_limpiar.pack(fill="x", padx=20, pady=(20, 0))
        
        # Carga inicial de datos desde la BD al arrancar
        self.procesar_busqueda()

    # --- NUEVA FUNCIÓN CONTROLADORA DE EVENTO ENTER ---
    def ejecutar_accion_enter(self, event):
        """Dispara de manera consecutiva el filtrado de datos y el copiado al portapapeles."""
        # 1. Filtra y procesa los datos en la tabla
        self.procesar_busqueda()
        
        # 2. Copia de inmediato el texto digitado al portapapeles
        texto = self.txt_buscar_placa.get().strip()
        if texto:
            self.clipboard_clear()
            self.clipboard_append(texto)
            self.update()  # Confirma los cambios al portapapeles del SO
            print(f"[Sistema] Buscado y copiado: '{texto}'")

    # --- BASE DE DATOS ---
    def verificar_base_datos(self):
        """Crea la base de datos con tus columnas exactas si no existen."""
        conexion = sqlite3.connect(self.DB_NAME)
        cursor = conexion.cursor()
        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {self.TABLA_NAME} (
        PLACA TEXT PRIMARY KEY,
        [FECHA DE MATRICULA] TEXT,
        PBV TEXT )""")
        cursor.execute(f"SELECT COUNT(*) FROM {self.TABLA_NAME}")
        if cursor.fetchone() == 0:
            datos_dummy = [
                ("AAC500", "2022-01-15", "LIGERO"),
                ("BBX123", "2020-06-20", "MEDIANO"),
                ("CCZ987", "2023-11-02", "PESADO")
            ]
            cursor.executemany(f"INSERT INTO {self.TABLA_NAME} VALUES (?, ?, ?)", datos_dummy)
            conexion.commit()
        conexion.close()

    # --- COMPONENTES VISUALES ---
    def configurar_estilos_tabla(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2a2d32", foreground="white", rowheight=28, fieldbackground="#2a2d32", bd=0)
        style.configure("Treeview.Heading", background="#1f538d", foreground="white", font=("Arial", 10, "bold"))
        style.map("Treeview", background=[('selected', '#1f538d')])

    def inicializar_tabla(self, columnas):
        if self.tabla: self.tabla.destroy()
        if self.scrollbar: self.scrollbar.destroy()
        self.tabla = ttk.Treeview(self.frame_tabla, columns=columnas, show="headings")
        self.tabla.pack(fill="both", expand=True, side="left")
        
        self.scrollbar = ttk.Scrollbar(self.frame_tabla, orient="vertical", command=self.tabla.yview)
        self.scrollbar.pack(fill="y", side="right")
        self.tabla.configure(yscrollcommand=self.scrollbar.set)
        
        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, anchor="center", width=150)
        
        self.tabla.bind("<<TreeviewSelect>>", self.cargar_registro_seleccionado)

    def crear_campo_formulario(self, etiqueta, placeholder, opciones=None):
        lbl = ctk.CTkLabel(self.frame_derecho, text=etiqueta, font=ctk.CTkFont(size=12))
        lbl.pack(anchor="w", padx=20, pady=(5, 0))
        
        if opciones is not None:
            componente = ctk.CTkComboBox(self.frame_derecho, values=opciones)
            componente.set("")
        else:
            componente = ctk.CTkEntry(self.frame_derecho, placeholder_text=placeholder)
        
        componente.pack(fill="x", padx=20, pady=(0, 5))
        return componente

    def cargar_registro_seleccionado(self, event):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        
        valores = self.tabla.item(seleccion, "values")
        columnas = self.tabla["columns"]
        
        self.limpiar_formulario()
        
        if "PLACA" in columnas: self.txt_form_placa.insert(0, valores[columnas.index("PLACA")])
        if "FECHA DE MATRICULA" in columnas: self.txt_form_fecha.insert(0, valores[columnas.index("FECHA DE MATRICULA")])
        if "PBV" in columnas: self.txt_form_pbv.set(valores[columnas.index("PBV")])
        
        self.txt_form_placa.configure(state="disabled")

    def limpiar_formulario(self):
        self.txt_form_placa.configure(state="normal")
        self.txt_form_placa.delete(0, "end")
        self.txt_form_fecha.delete(0, "end")
        self.txt_form_pbv.set("")

    def actualizar_opciones_combobox(self):
        try:
            conexion = sqlite3.connect(self.DB_NAME)
            df_total = pd.read_sql_query(f"SELECT PBV FROM {self.TABLA_NAME}", conexion)
            conexion.close()
            pbvs = sorted([str(p).upper() for p in df_total['PBV'].dropna().unique() if str(p).strip() != ""])
            if pbvs: self.txt_form_pbv.configure(values=pbvs)
        except Exception:
            pass

    def procesar_busqueda(self):
        try:
            # 1. Abrimos, leemos y CERRAMOS la conexión inmediatamente
            conexion = sqlite3.connect(self.DB_NAME)
            df = pd.read_sql_query(f"SELECT * FROM {self.TABLA_NAME}", conexion)
            conexion.close()  # <--- Crucial para liberar el archivo antes de cualquier otra lógica
            
            df.columns = df.columns.str.strip().str.upper()
            termino = self.txt_buscar_placa.get().strip().upper()
            
            if 'PLACA' not in df.columns:
                messagebox.showerror("Error", "La tabla requiere una columna 'PLACA'.")
                return
                
            if termino:
                df = df[df['PLACA'].astype(str).str.upper().str.contains(termino)]
            
            self.df_actual = df.copy()
            self.inicializar_tabla(list(df.columns))
            for _, fila in df.iterrows():
                valores = ["" if pd.isna(x) else x for x in fila.tolist()]
                self.tabla.insert("", "end", values=valores)
            
            self.lbl_contador.configure(text=f"Registros encontrados: {len(df)}")
            self.actualizar_opciones_combobox()
            
            # --- NUEVA LÓGICA CORREGIDA SIN BLOQUEO ---
            if df.empty and termino:
                quiere_registrar = messagebox.askyesno(
                    "Placa No Encontrada", 
                    f"La placa '{termino}' no existe.\n\n¿Deseas agregarla automáticamente a la base de datos?"
                )
                if quiere_registrar:
                    try:
                        # Al estar la conexión anterior totalmente cerrada, esta nueva conexión de escritura funcionará sin errores
                        nueva_conexion = sqlite3.connect(self.DB_NAME)
                        cursor = nueva_conexion.cursor()
                        cursor.execute(
                            f"INSERT INTO {self.TABLA_NAME} (PLACA, [FECHA DE MATRICULA], PBV) VALUES (?, ?, ?)",
                            (termino, None, None)
                        )
                        nueva_conexion.commit()
                        nueva_conexion.close()
                        
                        messagebox.showinfo("Éxito", f"Placa '{termino}' agregada correctamente.")
                        self.procesar_busqueda()
                    except Exception as error:
                        messagebox.showerror("Error", f"No se pudo registrar la placa de forma automática:\n{error}")
                        
        except Exception as error:
            messagebox.showerror("Error De Carga", f"No se pudo consultar la base de datos:\n{error}")

    def ejecutar_insertar(self):
        placa = self.txt_form_placa.get().strip().upper()
        fecha = self.txt_form_fecha.get().strip().upper()
        pbv = self.txt_form_pbv.get().strip().upper()
        if not placa:
            messagebox.showwarning("Faltan Datos", "El campo 'Placa' es obligatorio.")
            return
        try:
            conexion = sqlite3.connect(self.DB_NAME)
            cursor = conexion.cursor()
            cursor.execute(f"INSERT INTO {self.TABLA_NAME} (PLACA, [FECHA DE MATRICULA], PBV) VALUES (?, ?, ?)", 
                           (placa, fecha if fecha else None, pbv if pbv else None))
            conexion.commit()
            conexion.close()
            
            messagebox.showinfo("Éxito", f"Vehículo '{placa}' registrado.")
            self.limpiar_formulario()
            self.procesar_busqueda()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error de Duplicado", f"La placa '{placa}' ya existe.")
        except Exception as error:
            messagebox.showerror("Error", f"No se pudo guardar: {error}")

    def ejecutar_modificar(self):
        self.txt_form_placa.configure(state="normal")
        placa = self.txt_form_placa.get().strip().upper()
        self.txt_form_placa.configure(state="disabled")
        
        fecha = self.txt_form_fecha.get().strip().upper()
        pbv = self.txt_form_pbv.get().strip().upper()
        if not placa:
            messagebox.showwarning("Selección Vacía", "Selecciona primero un vehículo de la tabla.")
            return
        try:
            conexion = sqlite3.connect(self.DB_NAME)
            cursor = conexion.cursor()
            cursor.execute(f"UPDATE {self.TABLA_NAME} SET [FECHA DE MATRICULA]=?, PBV=? WHERE PLACA=?", 
                           (fecha if fecha else None, pbv if pbv else None, placa))
            conexion.commit()
            conexion.close()
            
            messagebox.showinfo("Éxito", f"Registro '{placa}' actualizado.")
            self.limpiar_formulario()
            self.procesar_busqueda()
        except Exception as error:
            messagebox.showerror("Error", f"No se pudo modificar: {error}")

    def ejecutar_eliminar(self):
        self.txt_form_placa.configure(state="normal")
        placa = self.txt_form_placa.get().strip().upper()
        self.txt_form_placa.configure(state="disabled")
        if not placa:
            messagebox.showwarning("Selección Vacía", "Selecciona el vehículo que deseas eliminar.")
            return
        dialogo = ctk.CTkInputDialog(
            text=f"Para confirmar la eliminación permanente del vehículo '{placa}',\nescribe la palabra BORRAR a continuación:", 
            title="Confirmación Requerida ⚠"
        )
        respuesta = dialogo.get_input()
        if respuesta is None or respuesta.strip().upper() != "BORRAR":
            messagebox.showinfo("Cancelado", "Eliminación cancelada. El texto ingresado no coincide.")
            return
        try:
            conexion = sqlite3.connect(self.DB_NAME)
            cursor = conexion.cursor()
            cursor.execute(f"DELETE FROM {self.TABLA_NAME} WHERE PLACA=?", (placa,))
            conexion.commit()
            conexion.close()
            
            messagebox.showinfo("Eliminado", f"El vehículo '{placa}' fue removido.")
            self.limpiar_formulario()
            self.procesar_busqueda()
        except Exception as error:
            messagebox.showerror("Error", f"No se pudo eliminar: {error}")

    def exportar_a_csv(self):
        if self.df_actual.empty:
            messagebox.showwarning("Exportación Vacía", "No hay datos en la vista actual para exportar.")
            return
        ruta_guardado = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivos CSV", "*.csv"), ("Todos los archivos", "*.*")],
            title="Guardar resultados de búsqueda como...",
            initialfile="vehiculos_filtrados.csv"
        )
        if not ruta_guardado: return
        try:
            self.df_actual.to_csv(ruta_guardado, index=False, encoding='utf-8-sig')
            messagebox.showinfo("Exportación Exitosa", f"Datos guardados en:\n{ruta_guardado}")
        except Exception as error:
            messagebox.showerror("Error al guardar", f"No se pudo escribir el archivo CSV:\n{error}")

if __name__ == "__main__":
    app = AppVehiculos()
    app.mainloop()
