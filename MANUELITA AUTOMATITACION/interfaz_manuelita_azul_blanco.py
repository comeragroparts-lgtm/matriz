import tkinter as tk
from tkinter import messagebox, filedialog, scrolledtext
import threading
import os
from datetime import datetime
from PIL import Image, ImageTk

class InterfazManuelitaAzulBlanco:
    def __init__(self, root):
        self.root = root
        self.root.title("Extractor de Datos - Manuelita Automatitación")
        self.root.geometry("900x700")
        self.root.configure(bg='#FFFFFF')
        
        # Colores corporativos Manuelita - Solo Azul y Blanco
        self.azul_corporativo = '#003D7A'  # Azul corporativo
        self.azul_claro = '#0056B3'        # Azul más claro para acentos
        self.azul_oscuro = '#002855'       # Azul más oscuro para bordes
        self.blanco = '#FFFFFF'            # Blanco puro
        self.gris_texto = '#333333'        # Gris solo para texto en logs
        
        # Variables
        self.ejecutando = False
        self.excel_path = None
        
        # Crear interfaz con estilo Azul y Blanco
        self.crear_interfaz_azul_blanco()
    
    def crear_interfaz_azul_blanco(self):
        # Frame principal con borde azul
        main_frame = tk.Frame(self.root, bg=self.azul_corporativo, relief='raised', bd=3)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame interior blanco
        inner_frame = tk.Frame(main_frame, bg=self.blanco)
        inner_frame.pack(fill='both', expand=True, padx=3, pady=3)
        
        # Header superior con logo centrado - Altura aumentada para acomodar todo
        header_frame = tk.Frame(inner_frame, bg=self.azul_corporativo, height=150)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Contenedor principal del header
        header_container = tk.Frame(header_frame, bg=self.azul_corporativo)
        header_container.pack(expand=True, fill='both')
        
        # Frame para el logo y título (lado a lado)
        top_frame = tk.Frame(header_container, bg=self.azul_corporativo)
        top_frame.pack(pady=(15, 5), expand=True)
        
        # Frame para el logo (izquierda)
        logo_frame = tk.Frame(top_frame, bg=self.azul_corporativo)
        logo_frame.pack(side='left', padx=(20, 10))
        
        # Cargar y mostrar el logo
        try:
            # Cargar el logo
            logo_path = os.path.join(os.path.dirname(__file__), "OIP.webp")
            if os.path.exists(logo_path):
                # Abrir y redimensionar el logo (tamaño optimizado)
                logo_image = Image.open(logo_path)
                logo_image = logo_image.resize((50, 50), Image.Resampling.LANCZOS)
                logo_photo = ImageTk.PhotoImage(logo_image)
                
                # Mostrar el logo
                logo_label = tk.Label(logo_frame, image=logo_photo, bg=self.azul_corporativo)
                logo_label.image = logo_photo  # Mantener referencia
                logo_label.pack()
            else:
                print("Logo no encontrado en:", logo_path)
        except Exception as e:
            print(f"Error cargando logo: {str(e)}")
        
        # Frame para el título y contador (derecha del logo)
        title_frame = tk.Frame(top_frame, bg=self.azul_corporativo)
        title_frame.pack(side='left', padx=(10, 20))
        
        # Título principal
        titulo_label = tk.Label(
            title_frame,
            text="MANUELITA AUTOMATITACIÓN",
            font=('Arial Bold', 18),
            bg=self.azul_corporativo,
            fg=self.blanco
        )
        titulo_label.pack()
        
        # Subtítulo
        subtitle_label = tk.Label(
            title_frame,
            text="Sistema Automatizado de Extracción de Datos",
            font=('Arial', 11),
            bg=self.azul_corporativo,
            fg=self.blanco
        )
        subtitle_label.pack()
        
        # Contador de tiempo (debajo del logo y título)
        self.contador_header_label = tk.Label(
            title_frame,
            text="⏱️ 00:00",
            font=('Arial Bold', 14),
            bg=self.azul_corporativo,
            fg='#FFD700'  # Amarillo dorado
        )
        self.contador_header_label.pack(pady=(5, 0))
        
        # Frame de contenido
        content_frame = tk.Frame(inner_frame, bg=self.blanco)
        content_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Panel de configuración
        config_frame = tk.LabelFrame(
            content_frame,
            text="⚙️ CONFIGURACIÓN DE EXTRACCIÓN",
            font=('Arial Bold', 12),
            bg=self.blanco,
            fg=self.azul_corporativo,
            relief='solid',
            bd=2
        )
        config_frame.pack(fill='x', pady=(0, 15))
        
        # Opciones de configuración
        opciones_frame = tk.Frame(config_frame, bg=self.blanco)
        opciones_frame.pack(fill='x', padx=15, pady=15)
        
        # Checkboxes con estilo Azul y Blanco
        # --- Botón y label para cargar Excel del usuario ---
        cargar_excel_frame = tk.Frame(opciones_frame, bg=self.blanco)
        cargar_excel_frame.pack(anchor='w', pady=5, fill='x')

        self.cargar_excel_btn = tk.Button(
            cargar_excel_frame,
            text="📂 CARGAR EXCEL",
            command=self.seleccionar_excel,
            font=('Arial Bold', 11),
            bg=self.azul_claro,
            fg=self.blanco,
            relief='raised',
            bd=2,
            padx=12,
            pady=6,
            cursor='hand2',
            activebackground=self.azul_corporativo,
            activeforeground=self.blanco
        )
        self.cargar_excel_btn.pack(side='left', padx=(0, 10))

        self.excel_ruta_label = tk.Label(
            cargar_excel_frame,
            text="⚠️ No se ha cargado ningún archivo Excel",
            font=('Arial', 10),
            bg=self.blanco,
            fg='#CC0000'
        )
        self.excel_ruta_label.pack(side='left', fill='x', expand=True)
        
        self.deepseek_var = tk.BooleanVar(value=True)
        self.check_deepseek = tk.Checkbutton(
            opciones_frame,
            text="🤖 Usar DeepSeek API para análisis",
            variable=self.deepseek_var,
            font=('Arial', 11),
            bg=self.blanco,
            fg=self.azul_corporativo,
            selectcolor=self.azul_claro,
            activebackground=self.blanco,
            activeforeground=self.azul_corporativo
        )
        self.check_deepseek.pack(anchor='w', pady=3)
        
        self.limitar_var = tk.BooleanVar(value=False)
        self.check_limitar = tk.Checkbutton(
            opciones_frame,
            text="🔢 Limitar número de procesos",
            variable=self.limitar_var,
            command=self.toggle_limite,
            font=('Arial', 11),
            bg=self.blanco,
            fg=self.azul_corporativo,
            selectcolor=self.azul_claro,
            activebackground=self.blanco,
            activeforeground=self.azul_corporativo
        )
        self.check_limitar.pack(anchor='w', pady=3)
        
        # Frame para límite
        self.limite_frame = tk.Frame(opciones_frame, bg=self.blanco)
        self.limite_frame.pack(fill='x', pady=(5, 0))
        
        tk.Label(
            self.limite_frame,
            text="Límite máximo:",
            font=('Arial', 10),
            bg=self.blanco,
            fg=self.azul_corporativo
        ).pack(side='left')
        
        self.limite_entry = tk.Entry(
            self.limite_frame,
            width=10,
            font=('Arial', 10),
            bg=self.blanco,
            fg=self.azul_corporativo,
            relief='solid',
            bd=1,
            insertbackground=self.azul_corporativo
        )
        self.limite_entry.pack(side='left', padx=5)
        self.limite_entry.insert(0, "10")
        self.limite_entry.config(state='disabled')
        
        # Panel de botones
        botones_frame = tk.Frame(content_frame, bg=self.blanco)
        botones_frame.pack(fill='x', pady=(0, 15))
        
        # Botón principal de inicio - Azul corporativo
        self.iniciar_btn = tk.Button(
            botones_frame,
            text="🚀 INICIAR EXTRACCIÓN",
            command=self.iniciar_extraccion,
            font=('Arial Bold', 12),
            bg=self.azul_corporativo,
            fg=self.blanco,
            relief='raised',
            bd=3,
            padx=20,
            pady=10,
            cursor='hand2',
            activebackground=self.azul_claro,
            activeforeground=self.blanco
        )
        self.iniciar_btn.pack(side='left', padx=(0, 10))
        
        # Botón de detener - Azul oscuro
        self.detener_btn = tk.Button(
            botones_frame,
            text="⏹️ DETENER",
            command=self.detener_extraccion,
            font=('Arial Bold', 11),
            bg=self.azul_oscuro,
            fg=self.blanco,
            relief='raised',
            bd=2,
            padx=15,
            pady=8,
            cursor='hand2',
            state='disabled',
            activebackground=self.azul_corporativo,
            activeforeground=self.blanco
        )
        self.detener_btn.pack(side='left', padx=(0, 10))
        
        # Botón de limpiar - Azul claro
        tk.Button(
            botones_frame,
            text="🧹 LIMPIAR",
            command=self.limpiar_logs,
            font=('Arial', 10),
            bg=self.azul_claro,
            fg=self.blanco,
            relief='raised',
            bd=2,
            padx=15,
            pady=8,
            cursor='hand2',
            activebackground=self.azul_corporativo,
            activeforeground=self.blanco
        ).pack(side='left', padx=(0, 10))
        
        # Botón de abrir carpeta - Azul corporativo
        tk.Button(
            botones_frame,
            text="📁 CARPETA",
            command=self.abrir_carpeta,
            font=('Arial', 10),
            bg=self.azul_corporativo,
            fg=self.blanco,
            relief='raised',
            bd=2,
            padx=15,
            pady=8,
            cursor='hand2',
            activebackground=self.azul_claro,
            activeforeground=self.blanco
        ).pack(side='left', padx=(0, 10))
        
        # Botón de historial de descargas - Azul claro
        tk.Button(
            botones_frame,
            text="📜 HISTORIAL",
            command=self.mostrar_historial_descargas,
            font=('Arial', 10),
            bg=self.azul_claro,
            fg=self.blanco,
            relief='raised',
            bd=2,
            padx=15,
            pady=8,
            cursor='hand2',
            activebackground=self.azul_corporativo,
            activeforeground=self.blanco
        ).pack(side='left')
        
        # Panel de progreso
        progreso_frame = tk.LabelFrame(
            content_frame,
            text="📊 PROGRESO DE EXTRACCIÓN",
            font=('Arial Bold', 11),
            bg=self.blanco,
            fg=self.azul_corporativo,
            relief='solid',
            bd=2
        )
        progreso_frame.pack(fill='x', pady=(0, 15))
        
        # Barra de progreso personalizada
        progress_container = tk.Frame(progreso_frame, bg=self.blanco)
        progress_container.pack(fill='x', padx=15, pady=10)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = tk.Scale(
            progress_container,
            from_=0,
            to=100,
            orient='horizontal',
            variable=self.progress_var,
            showvalue=True,
            label="Porcentaje Completado",
            font=('Arial', 10),
            bg=self.blanco,
            fg=self.azul_corporativo,
            troughcolor='#E8F4FD',
            activebackground=self.azul_claro,
            highlightthickness=0,
            relief='solid',
            bd=1
        )
        self.progress_bar.pack(fill='x')
        
        # Panel de logs
        logs_frame = tk.LabelFrame(
            content_frame,
            text="📋 REGISTRO DE ACTIVIDAD",
            font=('Arial Bold', 11),
            bg=self.blanco,
            fg=self.azul_corporativo,
            relief='solid',
            bd=2
        )
        logs_frame.pack(fill='both', expand=True)
        
        # Área de logs con scrollbar
        logs_container = tk.Frame(logs_frame, bg=self.blanco)
        logs_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.log_text = scrolledtext.ScrolledText(
            logs_container,
            height=12,
            font=('Consolas', 9),
            bg='#F8FBFF',
            fg=self.azul_corporativo,
            relief='solid',
            bd=1,
            insertbackground=self.azul_corporativo
        )
        self.log_text.pack(fill='both', expand=True)
        
        # Configurar tags para colores en logs (usando tonos de azul)
        self.log_text.tag_config('info', foreground=self.azul_corporativo)
        self.log_text.tag_config('success', foreground=self.azul_claro)
        self.log_text.tag_config('warning', foreground='#0066CC')
        self.log_text.tag_config('error', foreground=self.azul_oscuro)
        
        # Barra de estado azul
        status_frame = tk.Frame(inner_frame, bg=self.azul_corporativo, height=30)
        status_frame.pack(fill='x', side='bottom')
        status_frame.pack_propagate(False)
        
        # Estado y reloj
        status_container = tk.Frame(status_frame, bg=self.azul_corporativo)
        status_container.pack(expand=True, fill='both')
        
        self.estado_label = tk.Label(
            status_container,
            text="✅ Listo para iniciar",
            font=('Arial', 10),
            bg=self.azul_corporativo,
            fg=self.blanco
        )
        self.estado_label.pack(side='left', padx=15, pady=5)
        
        self.reloj_label = tk.Label(
            status_container,
            text="",
            font=('Arial', 10),
            bg=self.azul_corporativo,
            fg=self.blanco
        )
        self.reloj_label.pack(side='right', padx=15, pady=5)
        
        # Variables para contador de tiempo
        self.tiempo_inicio = None
        self.contador_activo = False
        
        # Iniciar reloj
        self.actualizar_reloj()
    
    def actualizar_reloj(self):
        ahora = datetime.now().strftime("%H:%M:%S")
        self.reloj_label.config(text=f"🕒 {ahora}")
        
        # Actualizar contador de extracción si está activo
        if self.contador_activo and self.tiempo_inicio:
            tiempo_transcurrido = datetime.now() - self.tiempo_inicio
            minutos = int(tiempo_transcurrido.total_seconds() // 60)
            segundos = int(tiempo_transcurrido.total_seconds() % 60)
            tiempo_texto = f"⏱️ {minutos:02d}:{segundos:02d}"
            self.contador_header_label.config(text=tiempo_texto)  # Actualizar contador en header
        
        self.root.after(1000, self.actualizar_reloj)
    
    def toggle_limite(self):
        if self.limitar_var.get():
            self.limite_entry.config(state='normal')
        else:
            self.limite_entry.config(state='disabled')
    
    def log(self, mensaje, tipo='info'):
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Determinar icono según tipo
        if tipo == 'success':
            icono = '✅'
        elif tipo == 'warning':
            icono = '⚠️'
        elif tipo == 'error':
            icono = '❌'
        else:
            icono = 'ℹ️'
        
        # Insertar mensaje con formato
        self.log_text.insert('end', f"[{timestamp}] {icono} {mensaje}\n", tipo)
        self.log_text.see('end')
        self.root.update()
    
    def seleccionar_excel(self):
        """Abrir diálogo para seleccionar el Excel de entrada"""
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo Excel de entrada",
            filetypes=[("Archivos Excel", "*.xlsx *.xls"), ("Todos los archivos", "*.*")]
        )
        if ruta:
            self.excel_path = ruta
            nombre = os.path.basename(ruta)
            self.excel_ruta_label.config(
                text=f"✅ {nombre}",
                fg=self.azul_corporativo
            )
            self.log(f"📂 Excel cargado: {ruta}", 'success')
        else:
            self.log("⚠️ No se seleccionó ningún archivo", 'warning')
    
    def iniciar_extraccion(self):
        if self.ejecutando:
            messagebox.showwarning("Advertencia", "La extracción ya está en ejecución")
            return
        
        # Verificar que se haya cargado un Excel
        if not self.excel_path:
            messagebox.showwarning(
                "Excel requerido",
                "Por favor carga un archivo Excel antes de iniciar la extracción.\n"
                "Usa el botón '📂 CARGAR EXCEL'."
            )
            return
        
        self.ejecutando = True
        self.iniciar_btn.config(state='disabled')
        self.detener_btn.config(state='normal')
        self.estado_label.config(text="🔄 Extracción en progreso...")
        
        # Iniciar contador de tiempo
        self.tiempo_inicio = datetime.now()
        self.contador_activo = True
        
        # Limpiar logs
        self.log_text.delete(1.0, 'end')
        
        self.log("🚀 Iniciando sistema de extracción de datos Manuelita", 'info')
        self.log("📊 Configuración aplicada correctamente", 'success')
        
        # Iniciar en hilo separado
        thread = threading.Thread(target=self.ejecutar_extractor)
        thread.daemon = True
        thread.start()
    
    def ejecutar_extractor(self):
        try:
            # Importar y ejecutar el extractor
            import sys
            sys.path.append(os.path.dirname(os.path.abspath(__file__)))
            
            from extractor_deepseek_api import ExtractorDeepSeekAPI
            
            # Redirigir salida
            import builtins
            original_print = builtins.print
            
            def print_log(*args, **kwargs):
                mensaje = ' '.join(str(arg) for arg in args)
                self.log(mensaje, 'info')
                original_print(*args, **kwargs)
            
            builtins.print = print_log
            
            try:
                # Crear extractor
                extractor = ExtractorDeepSeekAPI()
                
                # PASO 1: Configurar driver y hacer login
                self.log("🔧 Configurando navegador web...", 'info')
                if not extractor.configurar_driver():
                    self.log("❌ Error configurando el navegador", 'error')
                    return
                
                self.log("🔐 Iniciando sesión en el portal...", 'info')
                if not extractor.login():
                    self.log("❌ Error en el inicio de sesión", 'error')
                    return
                
                self.progress_var.set(25)
                self.log("✅ Sesión iniciada correctamente", 'success')
                
                # PASO 2: Cargar Excel del usuario
                self.log(f"📂 Cargando Excel del usuario: {self.excel_path}", 'info')
                if not extractor.cargar_excel_usuario(self.excel_path):
                    self.log("❌ No se pudo cargar el archivo Excel", 'error')
                    return
                
                self.progress_var.set(40)
                self.log("✅ Excel cargado correctamente", 'success')
                
                # PASO 3: Validar registros con campos incompletos
                self.log("🔍 Buscando registros con campos incompletos...", 'info')
                if not extractor.validar_excel():
                    self.log("⚠️ No se encontraron registros con campos incompletos", 'warning')
                    return
                
                total = len(extractor.procesos_a_procesar)
                self.log(f"📋 Se encontraron {total} procesos con campos incompletos", 'info')
                self.progress_var.set(50)
                
                # PASO 4: Procesar cada proceso y extraer datos del portal
                self.log("🤖 Extrayendo datos del portal...", 'info')
                
                exitosos = 0
                fallidos = 0
                
                for i, proceso in enumerate(extractor.procesos_a_procesar):
                    try:
                        proceso_id = proceso['numero_proceso']
                        self.log(f"🔄 Proceso {i+1}/{total} - ID: {proceso_id}", 'info')
                        
                        datos_deepseek = extractor.extraer_cantidad_correcta(proceso_id)
                        
                        if datos_deepseek:
                            resultado = {
                                'index': proceso.get('index', i),
                                'numero_proceso': proceso_id,
                                'cantidad': datos_deepseek.get('cantidad', ''),
                                'und_medida': datos_deepseek.get('und_medida', ''),
                                'codigo': datos_deepseek.get('codigo', ''),
                                'descripcion_corta': datos_deepseek.get('descripcion_corta', ''),
                                'descripcion_larga': datos_deepseek.get('descripcion_larga', ''),
                                'fecha_entrega': datos_deepseek.get('fecha_entrega', ''),
                                'lugar_entrega': datos_deepseek.get('lugar_entrega', ''),
                                'observaciones': datos_deepseek.get('observaciones', ''),
                                'confianza': datos_deepseek.get('confianza', 'baja'),
                                'datos_excel': proceso['datos_completos']
                            }
                            extractor.resultados_finales.append(resultado)
                            exitosos += 1
                            self.log(f"✅ Proceso {proceso_id}: can={resultado['cantidad']} und={resultado['und_medida']}", 'success')
                        else:
                            fallidos += 1
                            self.log(f"⚠️ Proceso {proceso_id}: No se encontraron datos", 'warning')
                        
                        # Actualizar barra de progreso
                        progreso = 50 + int((i + 1) / total * 45)
                        self.progress_var.set(progreso)
                        
                        import time
                        time.sleep(1.5)
                        
                    except Exception as e:
                        fallidos += 1
                        self.log(f"❌ Error en proceso {i+1}: {str(e)}", 'error')
                        continue
                
                # PASO 5: Crear Excel de salida
                if extractor.resultados_finales:
                    self.log("📊 Generando Excel de resultados...", 'info')
                    ruta_resultado = extractor.crear_excel_final_deepseek()
                    self.progress_var.set(100)
                    self.log(f"🎉 Extracción completada. {exitosos} exitosos, {fallidos} fallidos.", 'success')
                    if ruta_resultado:
                        self.log(f"📁 Resultado guardado en: {ruta_resultado}", 'info')
                else:
                    self.log("⚠️ No se generaron resultados para guardar", 'warning')
                
                # Guardar resultados para estadísticas
                if hasattr(extractor, 'resultados_finales'):
                    self.resultados = extractor.resultados_finales
                    self.log(f"📊 Se procesaron {len(self.resultados)} registros", 'success')
                
            finally:
                builtins.print = original_print
                if extractor.driver:
                    try:
                        extractor.driver.quit()
                    except:
                        pass
                
        except Exception as e:
            self.log(f"❌ Error crítico: {str(e)}", 'error')
            import traceback
            self.log(f"🔍 Detalles técnicos: {traceback.format_exc()}", 'error')
            messagebox.showerror("Error", f"Error en extracción: {str(e)}")
        
        finally:
            self.ejecutando = False
            self.contador_activo = False
            
            # Calcular tiempo total
            if self.tiempo_inicio:
                tiempo_total = datetime.now() - self.tiempo_inicio
                minutos = int(tiempo_total.total_seconds() // 60)
                segundos = int(tiempo_total.total_seconds() % 60)
                self.contador_header_label.config(text=f"⏱️ {minutos:02d}:{segundos:02d}", fg='#00FF00')
                self.log(f"⏱️ Tiempo total de extracción: {minutos} min {segundos} seg", 'success')
            
            self.iniciar_btn.config(state='normal')
            self.detener_btn.config(state='disabled')
            self.estado_label.config(text="✅ Extracción completada")
    
    def detener_extraccion(self):
        self.ejecutando = False
        self.contador_activo = False
        
        # Calcular tiempo transcurrido hasta la detención
        if self.tiempo_inicio:
            tiempo_transcurrido = datetime.now() - self.tiempo_inicio
            minutos = int(tiempo_transcurrido.total_seconds() // 60)
            segundos = int(tiempo_transcurrido.total_seconds() % 60)
            self.contador_header_label.config(text=f"⏱️ {minutos:02d}:{segundos:02d}", fg='#FF6B6B')
            self.log(f"⏱️ Tiempo transcurrido antes de detener: {minutos} min {segundos} seg", 'warning')
        
        self.log("⏹️ Deteniendo extracción por solicitud del usuario", 'warning')
        self.iniciar_btn.config(state='normal')
        self.detener_btn.config(state='disabled')
        self.estado_label.config(text="⏹️ Extracción detenida")
    
    def limpiar_logs(self):
        self.log_text.delete(1.0, 'end')
        self.progress_var.set(0)
        self.estado_label.config(text="✅ Listo para iniciar")
        
        # Reiniciar contador
        self.tiempo_inicio = None
        self.contador_activo = False
        self.contador_header_label.config(text="⏱️ 00:00", fg='#FFD700')
        
        self.log("🧹 Logs limpiados", 'info')
    
    def abrir_carpeta(self):
        try:
            os.startfile(os.getcwd())
            self.log("📁 Carpeta de trabajo abierta", 'success')
        except Exception as e:
            self.log(f"❌ No se puede abrir la carpeta: {str(e)}", 'error')
    
    def mostrar_historial_descargas(self):
        """Mostrar ventana con historial de descargas"""
        try:
            from historial_descargas import HistorialDescargas
            
            # Crear ventana emergente
            historial_window = tk.Toplevel(self.root)
            historial_window.title("📜 Historial de Descargas - Manuelita")
            historial_window.geometry("700x500")
            historial_window.configure(bg=self.blanco)
            
            # Header
            header = tk.Frame(historial_window, bg=self.azul_corporativo, height=60)
            header.pack(fill='x')
            header.pack_propagate(False)
            
            tk.Label(
                header,
                text="📜 HISTORIAL DE DESCARGAS",
                font=('Arial Bold', 16),
                bg=self.azul_corporativo,
                fg=self.blanco
            ).pack(expand=True)
            
            # Contenido
            content = tk.Frame(historial_window, bg=self.blanco)
            content.pack(fill='both', expand=True, padx=20, pady=20)
            
            # Obtener historial
            historial = HistorialDescargas()
            stats = historial.obtener_estadisticas()
            
            # Estadísticas
            stats_frame = tk.LabelFrame(
                content,
                text="📊 Estadísticas",
                font=('Arial Bold', 11),
                bg=self.blanco,
                fg=self.azul_corporativo
            )
            stats_frame.pack(fill='x', pady=(0, 10))
            
            tk.Label(
                stats_frame,
                text=f"Total descargas: {stats['total']}  |  Exitosas: {stats['exitosas']}  |  Fallidas: {stats['fallidas']}",
                font=('Arial', 11),
                bg=self.blanco,
                fg=self.azul_corporativo
            ).pack(pady=10)
            
            if stats['ultima_descarga']:
                tk.Label(
                    stats_frame,
                    text=f"Última descarga: {stats['ultima_descarga']}",
                    font=('Arial', 10),
                    bg=self.blanco,
                    fg=self.azul_claro
                ).pack()
            
            # Lista de descargas
            list_frame = tk.LabelFrame(
                content,
                text="📋 Registro de Descargas",
                font=('Arial Bold', 11),
                bg=self.blanco,
                fg=self.azul_corporativo
            )
            list_frame.pack(fill='both', expand=True)
            
            # Treeview o scrolledtext para mostrar descargas
            from tkinter import scrolledtext
            historial_text = scrolledtext.ScrolledText(
                list_frame,
                height=15,
                font=('Consolas', 9),
                bg='#F8FBFF',
                fg=self.azul_corporativo
            )
            historial_text.pack(fill='both', expand=True, padx=10, pady=10)
            
            # Insertar datos
            descargas = historial.obtener_ultimas_descargas(20)
            if descargas:
                for descarga in reversed(descargas):
                    estado_icono = "✅" if descarga['estado'] == 'exitoso' else "❌"
                    historial_text.insert('end', 
                        f"{estado_icono} #{descarga['id']} - {descarga['fecha']} {descarga['hora']}\n"
                        f"   📁 {descarga['nombre_archivo']}\n"
                    )
                    if descarga['tamaño_bytes'] > 0:
                        mb = descarga['tamaño_bytes'] / 1024 / 1024
                        historial_text.insert('end', f"   💾 {mb:.2f} MB\n")
                    historial_text.insert('end', "-" * 50 + "\n")
            else:
                historial_text.insert('end', "No hay descargas registradas aún.\n")
                historial_text.insert('end', "Las descargas se registrarán automáticamente.\n")
            
            historial_text.config(state='disabled')
            
            # Botón cerrar
            tk.Button(
                content,
                text="✅ Cerrar",
                command=historial_window.destroy,
                font=('Arial Bold', 11),
                bg=self.azul_corporativo,
                fg=self.blanco,
                relief='raised',
                bd=2,
                padx=20,
                pady=8
            ).pack(pady=(10, 0))
            
            self.log("📜 Historial de descargas abierto", 'info')
            
        except Exception as e:
            self.log(f"❌ Error abriendo historial: {str(e)}", 'error')
            messagebox.showerror("Error", f"No se pudo abrir el historial: {str(e)}")

def main():
    root = tk.Tk()
    app = InterfazManuelitaAzulBlanco(root)
    
    # Centrar ventana en pantalla
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()
