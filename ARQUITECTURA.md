# Arquitectura del Sistema - Panel Matriz

## 📁 Estructura del Proyecto

```
exiros/
├── app_exiros/              # Aplicación EXIROS (Lector de planos Word)
│   ├── interfaz_planos.py   # Interfaz gráfica
│   ├── leer_planos.py       # Lógica de negocio
│   ├── solicitudes/         # Archivos generados
│   ├── reportes/            # Reportes JSON
│   └── respaldos/           # Backups automáticos
│
├── app_suplos/              # Aplicación SUPLOS (Formato Comercial)
│   ├── interfaz_suplos.py   # Interfaz gráfica
│   ├── leer_suplos.py       # Procesamiento
│   └── formatos/            # Documentos generados
│
├── app_sidoc/               # Aplicación SIDOC (Abastyc)
│   ├── interfaz_sidoc.py    # Interfaz gráfica
│   ├── leer_sidoc.py        # Procesamiento
│   └── formatos/            # Documentos generados
│
├── app_riopaila/            # Aplicación RIOPAILA (Descargas)
│   └── descargas/           # Archivos descargados
│
├── app_manuelita/           # Aplicación MANUELITA (Extractor)
│   └── descargas/           # Archivos procesados
│
├── multimedia/              # Recursos visuales
│   ├── icono_*.ico          # Iconos de aplicaciones
│   ├── logo_*.png/jpg       # Logotipos empresas
│   ├── pantalla_carga/      # Splash screens
│   └── instructivo_*/       # Imágenes de ayuda
│
├── plantillas/              # Plantillas Word/JSON
│   ├── Plantilla solicitud.docx
│   └── correos_compradores.json
│
├── docs/                    # Documentación del proyecto
│   ├── VALIDACION_PROYECTO.md
│   ├── ESTRUCTURA_MEJORADA.md
│   └── README.md
│
├── logs/                    # Logs de aplicaciones
│   └── interfaz.log
│
├── actualizaciones/         # Sistema de updates
│   └── [versiones descargadas]
│
├── scripts/                 # Utilidades
│   └── [scripts auxiliares]
│
├── interfaz_matriz.py       # 🔵 VENTANA PRINCIPAL
├── actualizador_matriz.py   # Sistema de actualizaciones
├── version_matriz.json      # Control de versiones
├── github_config.py         # Configuración GitHub
├── configurar_token.py      # Setup inicial
└── lanzador.py             # Entry point principal
```

## 🏗️ Componentes Principales

### 1. Interfaz Matriz (`interfaz_matriz.py`)
**Responsabilidad:** Ventana central que agrupa todos los generadores

**Características:**
- Pantalla de carga profesional (splash screen)
- Sistema de ayuda interactivo paso a paso
- Verificación automática de actualizaciones
- Apertura independiente de cada aplicativo

**Dependencias:**
- `actualizador_matriz.py`
- `version_matriz.json`
- Módulos PIL/Pillow para gráficos

### 2. Aplicaciones Independientes

#### EXIROS (`EXIROS/interfaz_planos.py`)
- Genera planos desde Word (.docx) o texto pegado
- Actualiza Excel de control automáticamente
- Genera documentos Word de solicitud con imágenes

#### SUPLOS (`interfaz_suplos.py`)
- Genera formato comercial desde Word o texto
- Registra: proceso, cliente, comprador, fecha límite
- Exporta documento Word diligenciado

#### SIDOC (`interfaz_sidoc.py`)
- Procesa correos/planos de SIDOC (Abastyc)
- Programa hora automática: 10:00:00 a.m.
- Genera formato comercial para Auditoría

#### RIOPAILA & MANUELITA
- Sistemas de descarga y procesamiento de documentos
- Extracción automatizada de información

### 3. Sistema de Actualización (`actualizador_matriz.py`)

**Versión:** 1.2.0

**Funcionalidades:**
- Verificación automática en GitHub
- Descarga de nuevas versiones
- Respaldos automáticos antes de actualizar
- Aplicación de updates sin intervención manual

**Flujo:**
1. Verifica versión remota vs local
2. Descarga archivos si hay update
3. Crea respaldo con timestamp
4. Reemplaza archivos antiguos
5. Notifica resultado al usuario

### 4. Pantalla de Carga (v1.6.0)

**Características:**
- Aparece instantáneamente al abrir
- Barra de progreso animada
- Estados: Inicializando → Configurando → Cargando → Listo
- Cierra automáticamente cuando app está lista

## 🔄 Flujo de Inicio

```
1. Usuario hace doble clic en interfaz_matriz.py
   ↓
2. Splash screen aparece (<100ms)
   ↓
3. Carga componentes en background
   ↓
4. Renderiza interfaz completa
   ↓
5. Cierra splash, muestra ventana principal
   ↓
6. [5 segundos después] Verifica actualizaciones en background
```

## 📦 Gestión de Versiones

**Archivos de versión:**
- `version_matriz.json` - Versión del panel principal
- `version_sidoc.json` - Versión de SIDOC
- `version_suplos.json` - Versión de SUPLOS

**Formato:**
```json
{
  "version": "1.6.0",
  "fecha": "2024-12-03",
  "modulo": "Interfaz Matriz",
  "cambios": ["...", "..."],
  "dependencias": {"...": "1.0.0"}
}
```

## 🎨 Diseño e Identidad Visual

**Paleta de colores corporativa:**
- EXIROS: Azul #004B9B
- SUPLOS: Verde #006837
- SIDOC: Naranja #B84308
- RIOPAILA: Morado #7C3AED
- MANUELITA: Verde Menta #10B981

**Componentes UI:**
- Tarjetas con ondas superiores (diseño moderno)
- Botones principales con color de marca
- Botones secundarios con bordes de color
- Sistema de ayuda con indicadores 3D animados

## 🔐 Seguridad y Configuración

**Token GitHub:**
- Configurado en `github_config.py`
- NO incluido en repositorio (.gitignore)
- Usado solo para verificación de actualizaciones

**Respaldos:**
- Automáticos antes de cada actualización
- Formato: `respaldo_matriz_{version}_{timestamp}/`
- Incluye todos los archivos modificados

## 📊 Logs y Reportes

**Logs:**
- `/logs/interfaz.log` - Log principal
- Rotación automática por tamaño
- Nivel: INFO, DEBUG según configuración

**Reportes:**
- `/EXIROS/reportes/` - Reportes JSON de procesos
- Incluyen: timestamp, archivos procesados, resultados

## 🚀 Despliegue y Distribución

**Generación de ejecutable:**
- Script: `GENERAR EXE.bat`
- Herramienta: PyInstaller
- Salida: `/dist/interfaz_matriz.exe`

**Distribución:**
- Repositorio GitHub: comeragroparts-lgtm/matriz
- Rama principal: main
- Sistema de releases automático

## 📝 Notas de Desarrollo

**Principios arquitectónicos aplicados:**
- Separación de responsabilidades (cada app es independiente)
- DRY (actualizador centralizado)
- UX primero (splash screen, feedback visual)
- Mantenibilidad (versionado granular)
- Escalabilidad (fácil agregar nuevas apps)

**Tecnologías:**
- Python 3.x
- Tkinter (interfaz gráfica)
- PIL/Pillow (procesamiento imágenes)
- openpyxl (manipulación Excel)
- python-docx (documentos Word)
- requests (comunicación HTTP)

---

**Versión del documento:** 1.0
**Última actualización:** 2024-12-03
**Mantenedor:** Gestión TI - Agroparts
