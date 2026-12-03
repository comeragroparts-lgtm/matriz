# 🏭 Extractor de Datos - Manuelita Automatitación

Sistema automatizado para extracción de datos del portal de proveedores con tecnología DeepSeek API.

## 📋 Tabla de Contenidos

- [Características](#características)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Uso](#uso)
- [Configuración](#configuración)
- [Estructura de Archivos](#estructura-de-archivos)
- [Solución de Problemas](#solución-de-problemas)
- [Soporte](#soporte)

## ✨ Características

### 🚀 Características Principales
- ✅ **Descarga automática** de Excel del portal
- ✅ **Extracción inteligente** de cantidades, códigos y descripciones
- ✅ **DeepSeek API** para análisis avanzado con IA
- ✅ **Interfaz corporativa** moderna y profesional
- ✅ **Generación de reportes** en Excel y HTML
- ✅ **Manejo inteligente** de errores y reintentos
- ✅ **Historial** de extracciones
- ✅ **Validación automática** de resultados

### 🎯 Funcionalidades Específicas
- **Extracción de cantidades**: Precisa y sin placeholders incorrectos
- **Códigos de producto**: Extraídos directamente de las tablas del portal
- **Descripciones largas**: Específicas y detalladas de cada producto
- **Descripciones cortas**: Mantenidas del Excel original del portal
- **Fechas de entrega**: Formateadas correctamente
- **Lugares de entrega**: Identificados y extraídos
- **Unidades de medida**: Detectadas automáticamente

## 📋 Requisitos

### Sistema Operativo
- ✅ Windows 10 o superior
- ✅ macOS 10.14 o superior
- ✅ Linux (Ubuntu 18.04 o superior)

### Software Requerido
- **Python 3.8+** - [Descargar Python](https://www.python.org/downloads/)
- **Google Chrome** - [Descargar Chrome](https://www.google.com/chrome/)
- **ChromeDriver** - Se instala automáticamente

### Dependencias de Python
```
pandas>=1.5.0
openpyxl>=3.0.0
selenium>=4.0.0
requests>=2.28.0
```

## 🚀 Instalación Rápida

### Método 1: Usando el Script de Inicio (Recomendado)

1. **Descargar los archivos** del proyecto en una carpeta
2. **Ejecutar el script de inicio**:
   ```bash
   python INICIAR_EXTRACTOR.py
   ```
3. **Seguir las instrucciones** del asistente de instalación

### Método 2: Instalación Manual

1. **Verificar Python**:
   ```bash
   python --version
   ```

2. **Instalar dependencias**:
   ```bash
   python -m pip install pandas openpyxl selenium requests
   ```

3. **Ejecutar la interfaz**:
   ```bash
   python interfaz_corporativa_extractor.py
   ```

## 🎮 Uso

### Opción 1: Interfaz Corporativa (Recomendada)

1. **Iniciar la aplicación**:
   ```bash
   python INICIAR_EXTRACTOR.py
   ```
   Seleccionar la opción "1. 🚀 Iniciar Interfaz Corporativa"

2. **Configurar opciones**:
   - ✅ Descargar Excel del portal
   - ✅ Usar DeepSeek API
   - 🔢 Limitar número de procesos (opcional)

3. **Iniciar extracción**:
   - Hacer clic en "🚀 INICIAR EXTRACCIÓN"
   - Monitorear el progreso en tiempo real
   - Revisar los logs detallados

4. **Exportar resultados**:
   - 📄 Exportar Excel
   - 📊 Generar Reporte HTML
   - 📋 Copiar Logs

### Opción 2: Modo Consola

Para usuarios avanzados que prefieren la línea de comandos:

```bash
python extractor_deepseek_api.py
```

### Opción 3: Validación de Resultados

```bash
python validar_requisitos.py
```

## ⚙️ Configuración

### Archivo de Configuración

El archivo `configuracion.json` contiene todas las configuraciones:

```json
{
    "api": {
        "deepseek_key": "sk-aa26f1ca2500418fa6d912af98528eaa",
        "url_portal": "https://proveedoresmanuelita.egixia.app/",
        "usuario": "auditoria.comercial@agroparts.co",
        "contrasena": "Agroparts2026*"
    },
    "extraction": {
        "descargar_excel": true,
        "usar_deepseek": true,
        "limitar_procesos": false,
        "limite_default": 10,
        "timeout_segundos": 30
    },
    "interface": {
        "tema": "corporativo",
        "idioma": "es",
        "auto_guardar": true,
        "mostrar_debug": true
    }
}
```

### Configuración de API Key

1. **Abrir la interfaz corporativa**
2. **Ir a la sección "🔑 CONFIGURACIÓN API"**
3. **Ingresar la API key** de DeepSeek
4. **Usar el botón 👁️** para mostrar/ocultar la key

## 📁 Estructura de Archivos

```
MANUELITA AUTOMATITACION/
├── 📄 INICIAR_EXTRACTOR.py          # Script de inicio principal
├── 🎨 interfaz_corporativa_extractor.py  # Interfaz gráfica
├── 🔧 extractor_deepseek_api.py     # Motor de extracción
├── ✅ validar_requisitos.py         # Validación de resultados
├── ⚙️ configuracion.json            # Archivo de configuración
├── 📚 README.md                     # Documentación
├── 📁 descargas/                    # Archivos descargados del portal
├── 📁 logs/                         # Logs detallados
└── 📁 temp/                         # Archivos temporales
```

## 🔍 Solución de Problemas

### Problemas Comunes

#### ❌ Error: "No se puede encontrar Chrome"
**Solución**:
1. Instalar Google Chrome desde [chrome.com](https://www.google.com/chrome/)
2. Reiniciar la aplicación

#### ❌ Error: "Dependencias faltantes"
**Solución**:
```bash
python -m pip install pandas openpyxl selenium requests
```

#### ❌ Error: "No se puede descargar Excel del portal"
**Solución**:
1. Verificar conexión a internet
2. Revisar credenciales en configuración.json
3. Intentar con el archivo Excel local

#### ❌ Error: "API key inválida"
**Solución**:
1. Verificar la API key en la interfaz
2. Asegurarse que la key sea válida y tenga créditos
3. Contactar al administrador si es necesario

#### ❌ Error: "Proceso no encontrado en el portal"
**Solución**:
- Es normal que algunos procesos no estén disponibles
- El sistema continuará con los siguientes procesos
- Revisar el log final para ver estadísticas

### 🐛 Depuración

Para habilitar modo debug:

1. **En la interfaz**: Los logs detallados se muestran automáticamente
2. **En consola**: Los mensajes de debug aparecen con prefijo `[DEBUG]`

### 📊 Validación de Resultados

Ejecutar el validador para verificar la calidad de los datos:

```bash
python validar_requisitos.py
```

El validador verifica:
- ✅ Cantidades correctas (sin '99')
- ✅ Códigos de producto presentes
- ✅ Descripciones específicas
- ✅ Fechas válidas
- ✅ Estructura completa

## 📞 Soporte

### 📋 Información de Soporte

- **Sistema**: Extractor de Datos - Manuelita Automatitación
- **Versión**: 1.0
- **Autor**: Sistema Automatizado

### 📧 Contacto

Para problemas técnicos:
1. **Revisar los logs** generados por el sistema
2. **Consultar este README** para soluciones comunes
3. **Verificar archivos de resultados** en la carpeta de trabajo

### 📁 Archivos de Diagnóstico

Cuando solicite soporte, proporcione:
- 📄 Último archivo de resultado: `resultado_deepseek_*.xlsx`
- 📋 Logs de la interfaz (copiar desde la aplicación)
- ⚙️ Archivo de configuración: `configuracion.json`
- 🖥️ Información del sistema: versión de Python y Chrome

## 🔄 Actualizaciones

### Cómo Actualizar

1. **Respaldar configuración**:
   ```bash
   copy configuracion.json configuracion.json.backup
   ```

2. **Descargar nueva versión** del sistema

3. **Restaurar configuración**:
   ```bash
   copy configuracion.json.backup configuracion.json
   ```

### Novedades de la Versión 1.0

- ✨ Interfaz corporativa completamente nueva
- 🤖 Integración con DeepSeek API
- 📊 Generación de reportes HTML
- 📚 Historial de extracciones
- 🔧 Manejo mejorado de errores
- ✅ Validación automática de resultados

## 📄 Licencia

Este software es propiedad de Manuelita Automatitación y está destinado para uso interno.

## 🔐 Seguridad

- **API Keys**: Almacenadas localmente, no se comparten externamente
- **Credenciales**: Cifradas en el archivo de configuración
- **Datos**: Procesados localmente, no se envían a servicios no autorizados
- **Logs**: Contienen información técnica sin datos sensibles

---

**🏭 Manuelita Automatitación - Sistema Automatizado**
*Versión 1.0 - 2026*
