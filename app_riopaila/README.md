# 📥 Descarga Riopaila

Sistema de gestión y descarga de procesos de Riopaila con integración a SIESA CRM.

![AGROPARTS](assets/dddddd.PNG)

## 🚀 Características

- ✅ Descarga automática de procesos desde el portal de Riopaila
- ✅ Generación de reportes en Excel con formato profesional
- ✅ Integración directa con SIESA CRM
- ✅ Historial de descargas con base de datos SQLite
- ✅ Interfaz gráfica moderna con colores corporativos
- ✅ Homologación automática de productos

## 📋 Requisitos

- Windows 10 o superior
- Python 3.8+ (solo para desarrollo)
- Google Chrome instalado (para Selenium)
- ChromeDriver compatible con tu versión de Chrome

## 🔧 Instalación para Desarrollo

1. Clonar o descargar el proyecto
2. Instalar dependencias:
```bash
pip install -r requirements.txt
```

3. Ejecutar la aplicación:
```bash
python main.py
```

## 📦 Uso del Ejecutable

1. Descargar `DescargaRiopaila.exe` de la carpeta `dist/`
2. Ejecutar el archivo `.exe`
3. Ingresar credenciales de Riopaila y SIESA CRM
4. Seleccionar procesos a exportar
5. Hacer clic en "Exportar a Excel"

## 📁 Estructura del Proyecto

```
PROYECTO DESCARGAS RIOPAILA/
├── src/                    # Código fuente
│   ├── interfaz_procesos.py    # Aplicación principal
│   ├── controller.py           # Lógica de negocio
│   ├── view.py                 # Vistas adicionales
│   └── ...
├── assets/                 # Recursos (logos, iconos)
│   ├── dddddd.PNG
│   └── dddddd.ico
├── docs/                   # Documentación
│   ├── CREDENCIALES.md
│   └── ...
├── descargas/             # Archivos descargados
├── data/                  # Datos de la aplicación
├── main.py                # Punto de entrada
├── requirements.txt       # Dependencias
└── README.md             # Este archivo
```

## 🔐 Configuración de Credenciales

Las credenciales se ingresan directamente en la interfaz:

### Riopaila
- Usuario
- Contraseña

### SIESA CRM
- Usuario
- Contraseña
- Secret ID
- API Key

## 🛠️ Crear Ejecutable

Para generar el archivo `.exe`:

```bash
python build.py
```

El ejecutable se generará en la carpeta `dist/DescargaRiopaila/`

## 📊 Funcionalidades

### Exportar Procesos
1. Ingresar números de proceso (uno por línea)
2. O marcar "Exportar todos los procesos disponibles"
3. Clic en "Exportar a Excel"
4. El archivo se guarda en la carpeta `descargas/`

### Crear Oportunidad en CRM
1. Primero exportar procesos
2. Clic en "Crear oportunidad en CRM"
3. Se crea automáticamente con todos los datos
4. El Excel se adjunta a la oportunidad

### Historial
- Ver descargas anteriores
- Abrir archivos directamente
- Eliminar registros del historial

## 👥 Autor

**AGROPARTS**
- Sistema desarrollado para la gestión de procesos de Riopaila

## 📝 Versión

**1.0.0** - Versión inicial con todas las funcionalidades

## 🐛 Soporte

Para reportar problemas o solicitar nuevas funcionalidades, contactar al equipo de desarrollo de AGROPARTS.

---

© 2025 AGROPARTS - Todos los derechos reservados
