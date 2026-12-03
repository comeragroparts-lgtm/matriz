# 🚀 SISTEMA DE GESTIÓN EXIROS

Sistema completo para gestión de planos y licitaciones de EXIROS, SIDOC y SUPLOS.

---

## 📂 ESTRUCTURA DEL PROYECTO

```
exiros/
├── 📱 Lector de planos.exe        ← EJECUTABLE PRINCIPAL
├── 🔧 GENERAR EXE.bat              ← Regenerar ejecutable
├── 📊 Copia de EXIROS (005).xlsx   ← Excel de trabajo (283 hojas)
│
├── 📁 EXIROS/                      ← Módulo EXIROS
│   ├── interfaz_planos.py          ← Interfaz gráfica
│   ├── leer_planos.py              ← Backend de procesamiento
│   ├── solicitudes/                ← Solicitudes Word generadas
│   ├── respaldos/                  ← Respaldos automáticos
│   └── reportes/                   ← Reportes generados
│
├── 📁 SIDOC/                       ← Módulo SIDOC
│   └── [archivos SIDOC]
│
├── 📁 SUPLOS/                      ← Módulo SUPLOS
│   └── [archivos SUPLOS]
│
├── 📁 multimedia/                  ← Recursos visuales
│   ├── dddddd.ico                  ← Icono aplicación
│   ├── dddddd.PNG                  ← Logo
│   ├── FIRMA RONALD.png            ← Firma documentos
│   ├── pantalla_carga/             ← Animación (60 frames)
│   └── generador_descargas_exiros.mp4
│
├── 📁 plantillas/                  ← Plantillas Word/JSON
│   ├── Plantilla solicitud.docx
│   └── correos_compradores.json
│
├── 📁 scripts/                     ← Scripts de lanzamiento
│   ├── EXIROS.bat                  ← Lanzar EXIROS
│   ├── ABRIR INTERFAZ MATRIZ.bat   ← Lanzar matriz
│   ├── ABRIR INTERFAZ SIDOC.bat    ← Lanzar SIDOC
│   ├── ABRIR INTERFAZ SUPLOS.bat   ← Lanzar SUPLOS
│   └── README.txt                  ← Documentación scripts
│
├── 📁 docs/                        ← Documentación
│   ├── VALIDACION_PROYECTO.md
│   ├── REORGANIZACION_MULTIMEDIA.md
│   └── INFORME_VALIDACION.txt
│
├── 📁 logs/                        ← Logs de operación
└── 📁 dist/                        ← Carpeta de distribución

ARCHIVOS PYTHON PRINCIPALES:
├── interfaz_matriz.py              ← Interfaz matriz (punto entrada)
├── lanzador.py                     ← Lanzador principal
├── leer_planos.py                  ← Backend EXIROS (raíz)
├── interfaz_sidoc.py               ← Interfaz SIDOC
├── interfaz_suplos.py              ← Interfaz SUPLOS
├── leer_sidoc.py                   ← Backend SIDOC
└── leer_suplos.py                  ← Backend SUPLOS
```

---

## 🚀 CÓMO USAR

### Opción 1: Ejecutable (Recomendado)
```
Lector de planos.exe
```

### Opción 2: Scripts BAT (Desarrollo)
```
scripts\EXIROS.bat                  # Solo EXIROS
scripts\ABRIR INTERFAZ MATRIZ.bat   # Matriz completa
scripts\ABRIR INTERFAZ SIDOC.bat    # Solo SIDOC
scripts\ABRIR INTERFAZ SUPLOS.bat   # Solo SUPLOS
```

### Opción 3: Python directamente
```bash
python interfaz_matriz.py           # Matriz
python EXIROS/interfaz_planos.py    # Solo EXIROS
python interfaz_sidoc.py            # Solo SIDOC
python interfaz_suplos.py           # Solo SUPLOS
```

---

## 📋 CARACTERÍSTICAS

### EXIROS
- ✅ Cargar planos desde Word (.docx)
- ✅ Pegar contenido directamente
- ✅ Generar hojas en Excel automáticamente
- ✅ Respaldos automáticos
- ✅ Generar solicitudes Word
- ✅ Agregar imágenes a solicitudes
- ✅ Logs detallados

### SIDOC
- ✅ Procesar planos SIDOC
- ✅ Generar formatos comerciales
- ✅ Integración con EXIROS

### SUPLOS
- ✅ Procesar planos SUPLOS
- ✅ Generar formatos comerciales
- ✅ Firma automática en documentos

---

## 🔧 DESARROLLO

### Regenerar Ejecutable
```bash
GENERAR EXE.bat
```

### Requisitos
- Python 3.x
- PyInstaller
- openpyxl
- python-docx
- Pillow

### Instalar dependencias
```bash
pip install openpyxl python-docx Pillow pyinstaller
```

---

## 📊 DATOS

- **Excel:** 283 hojas procesadas
- **Ejecutable:** 35 MB
- **Archivos Python:** 8
- **Scripts BAT:** 6 (5 útiles + 1 duplicado)
- **Pantalla de carga:** 60 frames animados

---

## 📝 LOGS Y RESPALDOS

### Logs
Los logs se guardan en `logs/` con timestamp:
- `interfaz.log` - Log de la interfaz
- `debug.log` - Log de debug

### Respaldos
Los respaldos automáticos del Excel se guardan en:
- `EXIROS/respaldos/` - Con timestamp automático

### Solicitudes
Las solicitudes Word se generan en:
- `EXIROS/solicitudes/` - Por número de licitación

---

## 🎯 ESTRUCTURA MEJORADA

### Ventajas de la nueva estructura:

✅ **Organización modular**
- Cada sistema (EXIROS, SIDOC, SUPLOS) en su carpeta
- Multimedia separada de código
- Scripts en carpeta dedicada

✅ **Separación de datos**
- Solicitudes, respaldos y reportes por módulo
- Logs centralizados
- Documentación organizada

✅ **Mantenibilidad**
- Código más fácil de mantener
- Rutas claras y consistentes
- Fácil agregar nuevos módulos

✅ **Escalabilidad**
- Preparado para crecer
- Módulos independientes
- Fácil de expandir

---

## ⚠️ NOTAS IMPORTANTES

1. **Scripts BAT:**
   - Solo necesarios para desarrollo
   - Usar el ejecutable en producción
   - `ABRIR INTERFAZ.bat` es duplicado de `EXIROS.bat`

2. **Excel:**
   - Siempre usar "Copia de EXIROS (005).xlsx" en raíz
   - Respaldos automáticos en EXIROS/respaldos/

3. **Multimedia:**
   - Nunca modificar archivos en multimedia/
   - Son recursos del sistema

---

## 📞 SOPORTE

Revisar logs en caso de errores:
- `logs/interfaz.log`
- `logs/debug.log`

Ver documentación en:
- `docs/`

---

**Versión:** 2.0 (Estructura mejorada)  
**Última actualización:** 2026-11-25  
**Estado:** ✅ Completamente funcional
