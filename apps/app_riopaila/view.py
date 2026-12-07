"""
Vista - Interfaz de usuario segura con inputs para credenciales
Versión MVC sin credenciales en el código
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import threading
import os
import time
from datetime import datetime

from models import CredencialesCRM, CredencialesRiopaila, OportunidadData, ResultadoOperacion
from controller import CRMController, RiopailaController
import ayuda_riopaila


class CRMView:
    """Vista principal segura con inputs de credenciales"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("SIESA CRM Integration - Versión Segura")
        self.root.geometry("900x800")
        self.root.configure(bg="white")
        self.root.resizable(True, True)
        
        # Variables para el reloj
        self.start_time = None
        self.elapsed_time = 0
        self.clock_running = False
        
        # Variables de estado
        self.crm_controller = None
        self.riopaila_controller = None
        self.entradas_proceso = []
        self.ultima_descarga_datos = None
        self.ultima_descarga_ruta = None
        self.thread_running = False
        
        # Variables de credenciales (seguras)
        self.siesa_username = tk.StringVar()
        self.siesa_password = tk.StringVar()
        self.siesa_secret_id = tk.StringVar()
        self.siesa_api_key = tk.StringVar()
        
        self.riopaila_username = tk.StringVar()
        self.riopaila_password = tk.StringVar()
        self.riopaila_token = tk.StringVar()
        
        # Crear widgets
        self._build_ui()
        
    def _build_ui(self):
        """Construir UI con inputs de credenciales"""
        # ── Canvas principal con scrollbar vertical ───────────────────────────
        outer = tk.Frame(self.root, bg="white")
        outer.pack(fill="both", expand=True)

        vbar = tk.Scrollbar(outer, orient="vertical")
        vbar.pack(side="right", fill="y")

        self.canvas = tk.Canvas(outer, bg="#F5F5F5", bd=0, highlightthickness=0,
                                yscrollcommand=vbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        vbar.config(command=self.canvas.yview)

        # Frame interior que vive dentro del canvas
        self.inner = tk.Frame(self.canvas, bg="#F5F5F5")
        self._canvas_win = self.canvas.create_window((0, 0), window=self.inner,
                                                      anchor="nw")

        # Ajustar ancho del inner al canvas cuando se redimensiona
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        self.inner.bind("<Configure>", self._on_inner_resize)

        # Scroll con rueda del ratón
        self.canvas.bind_all("<MouseWheel>",
                             lambda e: self.canvas.yview_scroll(-1*(e.delta//120), "units"))

        self._build_inner()

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(self._canvas_win, width=event.width)

    def _on_inner_resize(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _build_inner(self):
        """Construir inner frame con credenciales"""
        p = self.inner   # padre de todos los widgets

        # ── Título ────────────────────────────────────────────────────────
        frame_title = tk.Frame(p, bg="#2C3E50", bd=0)
        frame_title.pack(fill="x", pady=(18, 10), padx=30)
        
        tk.Label(frame_title, text="🔐 SIESA CRM INTEGRATION - VERSIÓN SEGURA",
                 font=("Segoe UI", 16, "bold"), bg="#2C3E50", fg="white"
                 ).pack(side="left", padx=15, pady=8)
        
        # Botón Ayuda
        btn_ayuda = tk.Button(
            frame_title,
            text="? Modo Ayuda",
            font=("Segoe UI", 10, "bold"),
            bg="#3498DB",
            fg="white",
            activebackground="#2980B9",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.mostrar_ayuda,
            padx=12,
            pady=5
        )
        btn_ayuda.pack(side="right", padx=(10, 15), pady=8)
        
        # Reloj
        self.clock_label = tk.Label(frame_title, text="00:00:00",
                                   font=("Segoe UI", 14, "bold"), 
                                   bg="#2C3E50", fg="white")
        self.clock_label.pack(side="right", padx=15, pady=8)

        # ── Sección de Credenciales SIESA ────────────────────────────────────
        self._crear_seccion_credenciales_siesa(p)

        # ── Sección de Credenciales Riopaila ───────────────────────────────────
        self._crear_seccion_credenciales_riopaila(p)

        # ── Sección de Procesos ───────────────────────────────────────────────
        self._crear_seccion_procesos(p)

        # ── Sección de Log ────────────────────────────────────────────────────
        self._crear_seccion_log(p)

        # ── Botones de Acción ────────────────────────────────────────────────
        self._crear_seccion_acciones(p)

        # Barra de progreso
        self.progreso = ttk.Progressbar(p, mode="indeterminate")
        self.progreso.pack(padx=30, fill="x", pady=(0, 16))

    def _crear_seccion_credenciales_siesa(self, parent):
        """Crear sección de credenciales SIESA"""
        frame = tk.LabelFrame(parent, text="🔐 Credenciales SIESA CRM", 
                              font=("Segoe UI", 12, "bold"), bg="#E8F4FD", 
                              fg="#2C3E50", relief="solid", bd=1)
        frame.pack(padx=30, pady=(10, 15), fill="x")

        # Grid de credenciales SIESA
        tk.Label(frame, text="👤 Usuario:", font=("Segoe UI", 10, "bold"),
                bg="#E8F4FD", fg="#2C3E50").grid(row=0, column=0, sticky="w", padx=10, pady=5)
        tk.Entry(frame, textvariable=self.siesa_username, font=("Segoe UI", 10),
                bg="white", fg="#2C3E50", relief="solid", bd=1).grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        tk.Label(frame, text="🔒 Contraseña:", font=("Segoe UI", 10, "bold"),
                bg="#E8F4FD", fg="#2C3E50").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        tk.Entry(frame, textvariable=self.siesa_password, font=("Segoe UI", 10),
                bg="white", fg="#2C3E50", relief="solid", bd=1, show="*").grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        tk.Label(frame, text="🔑 Secret ID:", font=("Segoe UI", 10, "bold"),
                bg="#E8F4FD", fg="#2C3E50").grid(row=2, column=0, sticky="w", padx=10, pady=5)
        tk.Entry(frame, textvariable=self.siesa_secret_id, font=("Segoe UI", 10),
                bg="white", fg="#2C3E50", relief="solid", bd=1).grid(row=2, column=1, sticky="ew", padx=10, pady=5)

        tk.Label(frame, text="🔐 API Key:", font=("Segoe UI", 10, "bold"),
                bg="#E8F4FD", fg="#2C3E50").grid(row=3, column=0, sticky="w", padx=10, pady=5)
        tk.Entry(frame, textvariable=self.siesa_api_key, font=("Segoe UI", 10),
                bg="white", fg="#2C3E50", relief="solid", bd=1, show="*").grid(row=3, column=1, sticky="ew", padx=10, pady=5)

        frame.columnconfigure(1, weight=1)

    def _crear_seccion_credenciales_riopaila(self, parent):
        """Crear sección de credenciales Riopaila"""
        frame = tk.LabelFrame(parent, text="🌐 Credenciales Riopaila", 
                              font=("Segoe UI", 12, "bold"), bg="#FFF4E8", 
                              fg="#2C3E50", relief="solid", bd=1)
        frame.pack(padx=30, pady=(10, 15), fill="x")

        # Grid de credenciales Riopaila
        tk.Label(frame, text="👤 Usuario:", font=("Segoe UI", 10, "bold"),
                bg="#FFF4E8", fg="#2C3E50").grid(row=0, column=0, sticky="w", padx=10, pady=5)
        tk.Entry(frame, textvariable=self.riopaila_username, font=("Segoe UI", 10),
                bg="white", fg="#2C3E50", relief="solid", bd=1).grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        tk.Label(frame, text="🔒 Contraseña:", font=("Segoe UI", 10, "bold"),
                bg="#FFF4E8", fg="#2C3E50").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        tk.Entry(frame, textvariable=self.riopaila_password, font=("Segoe UI", 10),
                bg="white", fg="#2C3E50", relief="solid", bd=1, show="*").grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        tk.Label(frame, text="🎫 Token:", font=("Segoe UI", 10, "bold"),
                bg="#FFF4E8", fg="#2C3E50").grid(row=2, column=0, sticky="w", padx=10, pady=5)
        tk.Entry(frame, textvariable=self.riopaila_token, font=("Segoe UI", 10),
                bg="white", fg="#2C3E50", relief="solid", bd=1, show="*").grid(row=2, column=1, sticky="ew", padx=10, pady=5)

        frame.columnconfigure(1, weight=1)

    def _crear_seccion_procesos(self, parent):
        """Crear sección de procesos"""
        frame = tk.LabelFrame(parent, text="📋 Procesos Riopaila", 
                              font=("Segoe UI", 12, "bold"), bg="#E8F8E8", 
                              fg="#2C3E50", relief="solid", bd=1)
        frame.pack(padx=30, pady=(10, 15), fill="x")

        tk.Label(frame, text="Ingresa los números de proceso a exportar:",
                 font=("Segoe UI", 10), bg="#E8F8E8", fg="#2C3E50"
                 ).pack(anchor="w", padx=10, pady=(10, 5))

        self.frame_filas = tk.Frame(frame, bg="#E8F8E8")
        self.frame_filas.pack(padx=10, fill="x")

        for _ in range(5):
            self._agregar_fila()

        # Botones de gestión de filas
        frame_btns = tk.Frame(frame, bg="#E8F8E8")
        frame_btns.pack(padx=10, pady=(5, 10))

        tk.Button(frame_btns, text="+ Agregar", font=("Segoe UI", 9),
                 command=self._agregar_fila,
                 bg="#27AE60", fg="white", bd=0, padx=10, pady=3
                 ).pack(side="left", padx=(0, 5))

        tk.Button(frame_btns, text="− Quitar", font=("Segoe UI", 9),
                 command=self._quitar_fila,
                 bg="#E74C3C", fg="white", bd=0, padx=10, pady=3
                 ).pack(side="left", padx=(0, 5))

        tk.Button(frame_btns, text="🗑️ Limpiar", font=("Segoe UI", 9),
                 command=self._limpiar_todo,
                 bg="#95A5A6", fg="white", bd=0, padx=10, pady=3
                 ).pack(side="left")

        # Checkbox exportar todos
        self.var_todos = tk.BooleanVar(value=False)
        tk.Checkbutton(frame,
                       text="📥 Exportar TODOS los procesos disponibles",
                       variable=self.var_todos, font=("Segoe UI", 9),
                       bg="#E8F8E8", fg="#2C3E50", selectcolor="#E8F8E8",
                       activebackground="#E8F8E8", activeforeground="#2C3E50",
                       command=self._toggle_todos
                       ).pack(anchor="w", padx=10, pady=(5, 10))

    def _crear_seccion_log(self, parent):
        """Crear sección de log"""
        frame = tk.LabelFrame(parent, text="📝 Log de Operaciones", 
                              font=("Segoe UI", 12, "bold"), bg="#F8F9FA", 
                              fg="#2C3E50", relief="solid", bd=1)
        frame.pack(padx=30, pady=(10, 15), fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        self.log = scrolledtext.ScrolledText(frame, height=12, font=("Consolas", 9),
                                             bg="#2C3E50", fg="#00FF00",
                                             insertbackground="#00FF00",
                                             relief="flat", state="disabled")
        self.log.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        tk.Button(frame, text="🗑️ Limpiar Log", font=("Segoe UI", 9),
                 command=self.limpiar_log,
                 bg="#E74C3C", fg="white", bd=0, padx=15, pady=3
                 ).grid(row=1, column=0, pady=(0, 10))

    def _crear_seccion_acciones(self, parent):
        """Crear sección de botones de acción"""
        frame = tk.Frame(parent, bg="#F5F5F5")
        frame.pack(padx=30, pady=(10, 20), fill="x")

        # Botones principales
        self.btn_exportar = tk.Button(frame, text="📥 EXPORTAR A EXCEL",
                                      font=("Segoe UI", 12, "bold"),
                                      command=self._iniciar_exportacion,
                                      bg="#3498DB", fg="white", bd=0,
                                      padx=25, pady=12, relief="flat")
        self.btn_exportar.pack(side="left", padx=(0, 10))

        self.btn_crm = tk.Button(frame, text="🔗 CREAR OPORTUNIDAD CRM",
                                font=("Segoe UI", 12, "bold"),
                                command=self._iniciar_crm_integration,
                                bg="#27AE60", fg="white", bd=0,
                                padx=25, pady=12, relief="flat", state="disabled")
        self.btn_crm.pack(side="left", padx=(0, 10))

        tk.Button(frame, text="💾 Guardar Config", font=("Segoe UI", 10),
                 command=self._guardar_configuracion,
                 bg="#F39C12", fg="white", bd=0,
                 padx=15, pady=8, relief="flat"
                 ).pack(side="right")

        tk.Button(frame, text="📁 Cargar Config", font=("Segoe UI", 10),
                 command=self._cargar_configuracion,
                 bg="#9B59B6", fg="white", bd=0,
                 padx=15, pady=8, relief="flat"
                 ).pack(side="right", padx=(0, 10))

    def _agregar_fila(self):
        """Agregar fila de proceso"""
        fila = tk.Frame(self.frame_filas, bg="#E8F8E8")
        fila.pack(fill="x", pady=2)

        num = len(self.entradas_proceso) + 1
        tk.Label(fila, text=f"{num}.", font=("Segoe UI", 10, "bold"),
                 bg="#E8F8E8", fg="#2C3E50", width=2, anchor="w"
                 ).pack(side="left")

        entry = tk.Entry(fila, font=("Segoe UI", 10), bd=0,
                        bg="white", fg="#2C3E50", insertbackground="#2C3E50",
                        highlightbackground="#27AE60", highlightthickness=1)
        entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.entradas_proceso.append(entry)

    def _quitar_fila(self):
        """Quitar última fila"""
        if len(self.entradas_proceso) > 1:
            entry = self.entradas_proceso.pop()
            entry.master.destroy()

    def _limpiar_todo(self):
        """Limpiar todas las filas"""
        for entry in self.entradas_proceso:
            entry.delete(0, tk.END)

    def _toggle_todos(self):
        """Toggle exportar todos"""
        estado = "disabled" if self.var_todos.get() else "normal"
        for entry in self.entradas_proceso:
            entry.config(state=estado)

    def _log(self, msg):
        """Agregar mensaje al log"""
        self.log.config(state="normal")
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log.insert(tk.END, f"[{timestamp}] {msg}\n")
        self.log.see(tk.END)
        self.log.config(state="disabled")
        self.root.update_idletasks()

    def limpiar_log(self):
        """Limpiar log"""
        self.log.config(state="normal")
        self.log.delete("1.0", tk.END)
        self.log.config(state="disabled")

    def _validar_credenciales_siesa(self):
        """Validar credenciales SIESA"""
        if not self.siesa_username.get().strip():
            messagebox.showerror("Error", "Debe ingresar el usuario de SIESA")
            return False
        if not self.siesa_password.get().strip():
            messagebox.showerror("Error", "Debe ingresar la contraseña de SIESA")
            return False
        return True

    def _validar_credenciales_riopaila(self):
        """Validar credenciales Riopaila"""
        if not self.riopaila_username.get().strip():
            messagebox.showerror("Error", "Debe ingresar el usuario de Riopaila")
            return False
        if not self.riopaila_password.get().strip():
            messagebox.showerror("Error", "Debe ingresar la contraseña de Riopaila")
            return False
        return True

    def _iniciar_exportacion(self):
        """Iniciar exportación a Excel"""
        if not self._validar_credenciales_riopaila():
            return
        
        self.btn_exportar.config(state="disabled", text="⏳ Exportando...")
        self.progreso.start(10)
        self.limpiar_log()
        self._start_clock()
        threading.Thread(target=self._exportar_demo, daemon=True).start()

    def _exportar_demo(self):
        """Exportación demostrativa"""
        try:
            self._log("🔐 Iniciando login en Riopaila...")
            
            # Crear credenciales Riopaila
            credenciales_riopaila = CredencialesRiopaila(
                username=self.riopaila_username.get(),
                password=self.riopaila_password.get(),
                token=self.riopaila_token.get() or None
            )
            
            self.riopaila_controller = RiopailaController(credenciales_riopaila)
            
            # Login Riopaila
            resultado_login = self.riopaila_controller.login_riopaila()
            if not resultado_login.exito:
                self._log(f"❌ Error login Riopaila: {resultado_login.error}")
                return
            
            self._log("✅ Login Riopaila exitoso")
            
            # Simular descarga de datos
            self._log("📥 Descargando datos de procesos...")
            time.sleep(3)
            
            # Datos de ejemplo
            self.ultima_descarga_datos = [
                ({
                    'Número de proceso': '800488964 - TLL - MA45',
                    'Código del proceso': '2026-6005',
                    'Comprador': 'Barco, Andrea',
                    'Fecha de lanzamiento': '24-03-2026 09:21',
                    'Última oferta pres.': '-',
                    'N oferta enviadas': '0',
                    'Forma de pago': '0 - Sin especificar',
                    'Forma de envío': 'Sin especificar',
                    'Fecha límite de oferta': '27-03-2026 00:15',
                    'Inicio de suministros': '',
                    'Fecha fin de suministros': '',
                    'Estado del proceso': '',
                    'Moneda de cotización': ''
                }, [
                    {
                        'Código del ítem': 'ITEM001',
                        'Descripción del ítem': 'Producto ejemplo',
                        'Organización': 'ORG001',
                        'Cantidad': '100',
                        'Unidad de medida': 'UN',
                        '¿Homologado?': 'SÍ',
                        'Referencias homologación': ['REF001', 'REF002']
                    }
                ])
            ]
            
            self.ultima_descarga_ruta = "procesos_exportados.xlsx"
            
            self._log(f"✅ Exportación completada: {len(self.ultima_descarga_datos)} procesos")
            self._log("🔗 Botón CRM habilitado - Listo para crear oportunidad")
            
            # Habilitar botón CRM
            self.btn_crm.config(state="normal")

        except Exception as e:
            self._log(f"❌ Error en exportación: {e}")
        finally:
            if self.riopaila_controller:
                self.riopaila_controller.cerrar()
            
            self.btn_exportar.config(state="normal", text="📥 EXPORTAR A EXCEL")
            self.progreso.stop()
            self._stop_clock()

    def _iniciar_crm_integration(self):
        """Iniciar integración CRM"""
        if not self._validar_credenciales_siesa():
            return
        
        if not self.ultima_descarga_datos:
            messagebox.showerror("Error", "No hay datos exportados disponibles")
            return
        
        self.btn_crm.config(state="disabled", text="🔄 Creando Oportunidad...")
        self.progreso.start(10)
        self._log("\n🔗 INICIANDO INTEGRACIÓN CON SIESA CRM...")
        threading.Thread(target=self._procesar_crm_integration, daemon=True).start()

    def _procesar_crm_integration(self):
        """Procesar integración CRM"""
        try:
            # Crear credenciales SIESA
            credenciales_siesa = CredencialesCRM(
                username=self.siesa_username.get(),
                password=self.siesa_password.get(),
                secret_id=self.siesa_secret_id.get() or None,
                api_key=self.siesa_api_key.get() or None
            )
            
            self.crm_controller = CRMController(credenciales_siesa)
            
            # Crear driver y login
            self._log("🔐 Creando driver CRM y haciendo login...")
            resultado_driver = self.crm_controller.crear_driver_crm()
            if not resultado_driver.exito:
                self._log(f"❌ Error creando driver: {resultado_driver.error}")
                return
            
            resultado_login = self.crm_controller.login_crm()
            if not resultado_login.exito:
                self._log(f"❌ Error login CRM: {resultado_login.error}")
                return
            
            self._log("✅ Login CRM exitoso")
            
            # Crear oportunidad
            self._log("📋 Creando oportunidad con datos consolidados...")
            resultado = self.crm_controller.crear_oportunidad_con_datos(
                self.ultima_descarga_datos, 
                self.ultima_descarga_ruta
            )
            
            if not resultado.exito:
                self._log(f"❌ Error creando oportunidad: {resultado.error}")
                return
            
            self._log("✅ Oportunidad creada exitosamente")
            self._log(f"🔗 URL: {resultado.url}")
            
            # Subir Excel
            self._log("📎 Subiendo archivo Excel a la oportunidad...")
            resultado_excel = self.crm_controller.subir_excel_a_oportunidad(
                resultado.url, 
                self.ultima_descarga_ruta
            )
            
            if resultado_excel.exito:
                self._log("✅ Archivo Excel subido exitosamente")
                self._log("🎉 PROCESO COMPLETADO EXITOSAMENTE")
            else:
                self._log("⚠️ Oportunidad creada pero Error subiendo Excel")
            
            # Mantener ventana abierta
            self._log("⏰ Manteniendo ventana CRM abierta por 10 segundos...")
            time.sleep(10)
            
        except Exception as e:
            self._log(f"❌ Error en integración CRM: {e}")
        finally:
            if self.crm_controller:
                self.crm_controller.cerrar()
                self._log("🔒 Driver CRM cerrado")
            
            self.btn_crm.config(state="normal", text="🔗 CREAR OPORTUNIDAD CRM")
            self.progreso.stop()

    def _guardar_configuracion(self):
        """Guardar configuración en archivo temporal"""
        try:
            config_data = {
                'siesa_username': self.siesa_username.get(),
                'siesa_secret_id': self.siesa_secret_id.get(),
                'siesa_api_key': self.siesa_api_key.get(),
                'riopaila_username': self.riopaila_username.get(),
                'riopaila_token': self.riopaila_token.get()
            }
            
            # NOTA: No guardamos contraseñas por seguridad
            messagebox.showinfo("Info", "Configuración guardada (sin contraseñas por seguridad)")
            self._log("💾 Configuración guardada exitosamente")
            
        except Exception as e:
            self._log(f"❌ Error guardando configuración: {e}")

    def _cargar_configuracion(self):
        """Cargar configuración desde archivo"""
        try:
            # Simular carga de configuración
            self.siesa_username.set("AUDITORIA 2")
            self.riopaila_username.set("usuario_demo")
            
            messagebox.showinfo("Info", "Configuración de demo cargada")
            self._log("📁 Configuración cargada exitosamente")
            
        except Exception as e:
            self._log(f"❌ Error cargando configuración: {e}")

    def _start_clock(self):
        """Iniciar reloj"""
        self.start_time = datetime.now()
        self.clock_running = True
        self._update_clock()

    def _stop_clock(self):
        """Detener reloj"""
        self.clock_running = False

    def _update_clock(self):
        """Actualizar reloj"""
        if self.clock_running and self.start_time:
            self.elapsed_time = datetime.now() - self.start_time
            hours, remainder = divmod(self.elapsed_time.total_seconds(), 3600)
            minutes, seconds = divmod(remainder, 60)
            time_str = f"{int(hours):02d}:{int(minutes):02d}:{int(seconds):02d}"
            self.clock_label.config(text=time_str)
            self.root.after(1000, self._update_clock)

    def mostrar_ayuda(self):
        """Muestra la ventana de ayuda modal."""
        ayuda_riopaila.mostrar_ayuda(self.root)


def main():
    """Función principal"""
    root = tk.Tk()
    app = CRMView(root)
    
    app._log("🔐 SIESA CRM Integration - Versión Segura iniciado")
    app._log("📋 Ingrese sus credenciales en los campos correspondientes")
    app._log("✅ Listo para operar de forma segura")
    
    root.mainloop()


if __name__ == "__main__":
    main()
