# Crear Instalador Profesional - Sistema Matriz AGROPARTS

Este directorio contiene los archivos necesarios para crear un instalador profesional `.exe` del Sistema Matriz.

## 📋 Requisitos

### 1. Inno Setup (Requerido)
Para crear el instalador necesitas instalar **Inno Setup**:

- **Descargar**: https://jrsoftware.org/isdl.php
- **Versión recomendada**: Inno Setup 6
- **Instalación**: Ejecutar el instalador y seguir el asistente

### 2. Ejecutable generado (Requerido)
Antes de crear el instalador, debes generar el `.exe`:

```bash
cd ../scripts
./GENERAR EXE.bat
```

## 🚀 Crear el Instalador

### Opción 1: Script automático (Recomendado)
```bash
./CREAR_INSTALADOR.bat
```

### Opción 2: Manual con Inno Setup
1. Abre Inno Setup Compiler
2. Archivo → Abrir → Selecciona `setup.iss`
3. Build → Compile

## 📦 Resultado

El instalador se generará en:
```
installer/output/Sistema_Matriz_AGROPARTS_v1.9.1_Setup.exe
```

## 💿 Instalar en otro PC

1. **Copiar el instalador** al PC destino
2. **Ejecutar como Administrador** (clic derecho → Ejecutar como administrador)
3. **Seguir el asistente**:
   - Aceptar licencia
   - Elegir carpeta de instalación (por defecto: `C:\Program Files\Sistema Matriz AGROPARTS`)
   - Crear iconos en Escritorio/Menú Inicio
   - Instalar

## ✅ Características del Instalador

- ✅ Interfaz profesional moderna
- ✅ Acceso directo en Escritorio
- ✅ Acceso directo en Menú Inicio
- ✅ Desinstalador desde Panel de Control
- ✅ Verifica si Python está instalado
- ✅ Instalación limpia en `C:\Program Files`
- ✅ Funciona en cualquier PC Windows 10/11

## ⚠️ Dependencias

### Módulos que funcionan sin dependencias:
- ✅ **EXIROS** - Funciona inmediatamente
- ✅ **SUPLOS** - Funciona inmediatamente
- ✅ **SIDOC** - Funciona inmediatamente

### Módulos que requieren Python:
- ⚠️ **RIOPAILA** - Requiere Python 3.8+
- ⚠️ **MANUELITA** - Requiere Python 3.8+

Si Python no está instalado, el instalador mostrará una advertencia, pero igual instalará la aplicación.

## 🔧 Personalización

Para personalizar el instalador, edita `setup.iss`:

- **Versión**: Cambiar `#define MyAppVersion "1.9.1"`
- **Nombre**: Cambiar `#define MyAppName "Sistema Matriz AGROPARTS"`
- **Icono**: Cambiar `SetupIconFile=..\assets\images\dddddd.ico`
- **Carpeta default**: Cambiar `DefaultDirName={autopf}\{#MyAppName}`

## 📄 Archivos

```
installer/
├── setup.iss                 # Script de Inno Setup
├── CREAR_INSTALADOR.bat      # Script para compilar
├── README.md                 # Esta documentación
└── output/                   # Carpeta de salida (se crea automáticamente)
    └── Sistema_Matriz_AGROPARTS_v1.9.1_Setup.exe
```

## 🆘 Solución de Problemas

### Error: "Inno Setup no está instalado"
**Solución**: Instala Inno Setup desde https://jrsoftware.org/isdl.php

### Error: "No se encuentra el ejecutable"
**Solución**: Genera primero el .exe con `scripts\GENERAR EXE.bat`

### Error: "Access Denied" al instalar
**Solución**: Ejecuta el instalador como Administrador (clic derecho → Ejecutar como administrador)

## 📝 Notas

- El instalador es **portable**: una vez instalado, funciona sin dependencias (excepto Python para Riopaila/Manuelita)
- El instalador tiene **firma digital opcional**: para agregar, necesitas un certificado de firma de código
- El instalador es **compatible con Windows 10 y 11** (64-bit)
