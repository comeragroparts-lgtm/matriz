# Arquitectura del Sistema - Panel Matriz

## 📁 Estructura del Proyecto (v1.8.0 - Reorganización Profesional)

```
exiros/
├── 📱 apps/                    # TODAS las aplicaciones del sistema
│   ├── app_exiros/            # Aplicación EXIROS (Lector de planos Word)
│   │   ├── interfaz_planos.py # Interfaz gráfica
│   │   ├── leer_planos.py     # Lógica de negocio
│   │   ├── solicitudes/       # Archivos generados
│   │   ├── reportes/          # Reportes JSON
│   │   └── respaldos/         # Backups automáticos
│   │
│   ├── app_suplos/            # Aplicación SUPLOS (Formato Comercial)
│   │   ├── interfaz_suplos.py # Interfaz gráfica
│   │   ├── leer_suplos.py     # Procesamiento
│   │   └── formatos/          # Documentos generados
│   │
│   ├── app_sidoc/             # Aplicación SIDOC (Abastyc)
│   │   ├── interfaz_sidoc.py  # Interfaz gráfica
│   │   ├── leer_sidoc.py      # Procesamiento
│   │   └── formatos/          # Documentos generados
│   │
│   ├── app_riopaila/          # Aplicación RIOPAILA (Descargas)
│   │   ├── main.py            # Script principal
│   │   └── descargas/         # Archivos descargados
│   │
│   └── app_manuelita/         # Aplicación MANUELITA (Extractor)
│       ├── interfaz_manuelita_azul_blanco.py
│       └── descargas/         # Archivos procesados
│
├── 🎨 assets/                  # Recursos multimedia organizados
│   ├── icons/                 # Iconos de aplicaciones (.ico)
│   │   ├── icono_exiros.ico
│   │   ├── icono_suplos.ico
│   │   ├── icono_sidoc.ico
│   │   ├── icono_riopaila.ico
│   │   └── icono_manuelita.ico
│   │
│   ├── logos/                 # Logotipos de empresas
│   │   ├── logo para exiros.jpg
│   │   ├── logo para suplos.png
│   │   ├── logo para sidoc.png
│   │   ├── logo para riopaila.png
│   │   └── logo para manuelita.png
│   │
│   └── images/                # Imágenes generales
│       ├── dddddd.ico         # Icono principal aplicación
│       ├── dddddd.PNG         # Logo AGROPARTS
│       ├── pantalla_carga/    # Splash screens
│       ├── instructivo exiros/# Ayuda visual EXIROS
│       └── instructivo riopaila/
│
├── 🔧 config/                  # Configuraciones del sistema
│   ├── github_config.py       # Configuración GitHub (NO versionado)
│   ├── configurar_token.py    # Asistente de configuración
│   ├── version_matriz.json    # Versión panel principal
│   ├── version_sidoc.json     # Versión SIDOC
│   └── version_suplos.json    # Versión SUPLOS
│
├── 🚀 src/                     # Código fuente principal
│   ├── interfaz_matriz.py     # 🔵 VENTANA PRINCIPAL
│   ├── actualizador_matriz.py # Sistema de actualizaciones
│   └── lanzador.py            # (deprecated)
│
├── 📋 templates/               # Plantillas de documentos
│   ├── Plantilla solicitud.docx
│   └── correos_compradores.json
│
├── 📜 scripts/                 # Scripts batch y utilidades
│   ├── GENERAR EXE.bat        # Compilar a .exe con PyInstaller
│   ├── ABRIR INTERFAZ MATRIZ.bat
│   ├── ABRIR INTERFAZ EXIROS.bat
│   ├── ABRIR INTERFAZ SUPLOS.bat
│   └── ABRIR INTERFAZ SIDOC.bat
│
├── 📚 docs/                    # Documentación completa
│   ├── ARQUITECTURA.md        # Este archivo
│   ├── PRODUCCION_DEPLOY.md   # Guía de despliegue
│   ├── VALIDACION_PROYECTO.md
│   ├── ESTRUCTURA_MEJORADA.md
│   └── LIMPIEZA_PROYECTO.md
│
├── 🔄 updates/                 # Sistema de actualizaciones
│   └── versions/              # Versiones descargadas
│
├── 📊 logs/                    # Logs centralizados
│   └── interfaz.log
│
├── 📦 dist/                    # Ejecutables compilados
│   └── Lector de planos.exe
│
├── 🎯 launcher.py              # PUNTO DE ENTRADA para desarrollo
├── Lector de planos.exe        # EJECUTABLE PRINCIPAL
├── README.md                   # Documentación principal
└── .gitignore                  # Exclusiones Git
```

## 🏗️ Principios Arquitectónicos Aplicados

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


---

## 🎯 Reorganización v1.8.0 - Estructura Profesional

### Mejoras Implementadas

#### 1. Separación por Responsabilidad
- **`apps/`**: Todas las aplicaciones independientes (antes dispersas en raíz)
- **`assets/`**: Recursos multimedia organizados por tipo
- **`config/`**: Configuraciones centralizadas
- **`src/`**: Código fuente principal del sistema
- **`templates/`**: Plantillas de documentos
- **`scripts/`**: Utilidades y herramientas

#### 2. Nomenclatura Consistente
- Todas las apps siguen patrón `app_*` (exiros, suplos, sidoc, riopaila, manuelita)
- Assets organizados por tipo: icons/, logos/, images/
- Configuraciones en un solo lugar

#### 3. Punto de Entrada Claro
```python
launcher.py          # Desarrollo: python launcher.py
Lector de planos.exe # Producción: doble clic
```

#### 4. Rutas Relativas Dinámicas
El código detecta automáticamente si está:
- En desarrollo (`src/`) → navega a raíz
- Empaquetado (`.exe`) → usa carpeta del ejecutable

#### 5. Documentación Mejorada
- README.md principal con guía rápida
- ARQUITECTURA.md con diseño completo
- Docs organizadas en `/docs`

### Migraciones de Rutas

**Antes:**
```
multimedia/logo para exiros.jpg
plantillas/Plantilla solicitud.docx
app_exiros/interfaz_planos.py
```

**Después:**
```
assets/logos/logo para exiros.jpg
templates/Plantilla solicitud.docx
apps/app_exiros/interfaz_planos.py
```

### Beneficios

✅ **Escalabilidad**: Fácil agregar nuevas apps en `apps/`  
✅ **Mantenibilidad**: Cada cosa en su lugar  
✅ **Profesionalismo**: Estructura estándar de la industria  
✅ **Claridad**: Cualquier desarrollador entiende la estructura  
✅ **Deployment**: Ejecutable funciona igual que desarrollo

---

**Versión del documento:** 1.8.0  
**Última actualización:** 2024-12-01  
**Reorganización:** Arquitectura Profesional Completa
