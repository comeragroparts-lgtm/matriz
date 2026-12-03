# 🚀 Sistema Matriz AGROPARTS

Sistema integrado de generación de planos y formatos comerciales para licitaciones.

## 📁 Estructura del Proyecto

```
exiros/
├── 📱 apps/                    # Aplicaciones del sistema
│   ├── app_exiros/            # Generador planos EXIROS
│   ├── app_suplos/            # Formato comercial SUPLOS
│   ├── app_sidoc/             # Formato comercial SIDOC
│   ├── app_riopaila/          # Descargas RIOPAILA
│   └── app_manuelita/         # Extractor MANUELITA
│
├── 🎨 assets/                  # Recursos multimedia
│   ├── icons/                 # Iconos de aplicaciones (.ico)
│   ├── logos/                 # Logotipos empresas (.png, .jpg)
│   └── images/                # Imágenes, instructivos, splash
│
├── 🔧 config/                  # Configuraciones del sistema
│   ├── github_config.py       # Configuración GitHub (privado)
│   ├── configurar_token.py    # Asistente configuración
│   └── version_*.json         # Control de versiones
│
├── 🚀 src/                     # Código fuente principal
│   ├── interfaz_matriz.py     # Ventana principal
│   ├── actualizador_matriz.py # Sistema de actualizaciones
│   └── lanzador.py            # (deprecated - usar launcher.py raíz)
│
├── 📋 templates/               # Plantillas Word/JSON
│   ├── Plantilla solicitud.docx
│   └── correos_compradores.json
│
├── 📜 scripts/                 # Scripts de utilidad
│   ├── GENERAR EXE.bat        # Compilar a ejecutable
│   └── ABRIR INTERFAZ*.bat    # Launchers individuales
│
├── 📚 docs/                    # Documentación
│   ├── ARQUITECTURA.md        # Diseño del sistema
│   ├── PRODUCCION_DEPLOY.md   # Guía de despliegue
│   └── ...
│
├── 🔄 updates/                 # Sistema de actualizaciones
│   └── versions/              # Versiones descargadas
│
├── 📊 logs/                    # Logs del sistema
│   └── interfaz.log
│
├── 📦 dist/                    # Ejecutables compilados
│   └── Lector de planos.exe
│
├── launcher.py                 # 🎯 PUNTO DE ENTRADA
├── Lector de planos.exe        # Ejecutable principal
└── README.md                   # Este archivo
```

## 🎯 Uso Rápido

### Para usuarios finales:
```
Doble clic en: "Lector de planos.exe"
```

### Para desarrollo:
```bash
python launcher.py
```

### Generar ejecutable:
```bash
scripts\GENERAR EXE.bat
```

## 🔧 Configuración Inicial

1. **Configurar token GitHub** (solo primera vez):
   ```bash
   python config/configurar_token.py
   ```

2. **Verificar estructura**:
   - Todas las carpetas apps/, assets/, config/, templates/ deben existir
   - Los logos deben estar en assets/logos/
   - Los iconos en assets/icons/

## 📱 Módulos del Sistema

### EXIROS
Genera planos desde Word (.docx) o texto pegado, actualiza Excel de control automáticamente.

### SUPLOS
Genera formato comercial desde Word o texto, registra proceso, cliente, comprador y fecha límite.

### SIDOC
Procesa correos/planos de SIDOC (Abastyc), programa hora automática 10:00 a.m.

### RIOPAILA & MANUELITA
Sistemas de descarga y procesamiento automatizado de documentos.

## 🔄 Sistema de Actualización

El sistema verifica automáticamente actualizaciones en GitHub:
- Verificación al iniciar (después de 5 segundos)
- Descarga automática de nuevas versiones
- Respaldos antes de actualizar
- Aplicación sin intervención manual

## 🏗️ Arquitectura

Este proyecto sigue principios de arquitectura de software profesional:

- ✅ **Separación de responsabilidades**: Cada módulo en su carpeta
- ✅ **DRY**: Sistema de actualizaciones centralizado
- ✅ **Escalabilidad**: Fácil agregar nuevas aplicaciones
- ✅ **Mantenibilidad**: Código organizado y documentado
- ✅ **UX First**: Splash screen, feedback visual, sistema de ayuda

## 🛠️ Tecnologías

- **Python 3.x**
- **Tkinter** - Interfaz gráfica
- **PIL/Pillow** - Procesamiento de imágenes
- **openpyxl** - Manipulación Excel
- **python-docx** - Documentos Word
- **requests** - Comunicación HTTP
- **PyInstaller** - Generación de ejecutables

## 📄 Licencia

Uso interno - AGROPARTS LTDA

## 👥 Contacto

**Gestión TI - AGROPARTS**
- Repositorio: https://github.com/comeragroparts-lgtm/matriz

---

**Versión:** 1.8.0  
**Última actualización:** 2024-12-01
