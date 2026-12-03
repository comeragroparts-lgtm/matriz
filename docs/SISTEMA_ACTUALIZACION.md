# 🔄 SISTEMA DE ACTUALIZACIÓN CENTRALIZADO

## 📋 Descripción

Sistema de actualización automática para todo el ecosistema AGROPARTS:
- **Interfaz Matriz** (macro principal)
- **EXIROS** (microservicio)
- **SUPLOS** (microservicio)
- **SIDOC** (microservicio)
- **RIOPAILA** (microservicio)
- **MANUELITA** (microservicio)

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────┐
│      INTERFAZ MATRIZ (MACRO)            │
│  ┌────────────────────────────────────┐ │
│  │  🔄 Botón "Actualizar Sistema"     │ │
│  └────────────────────────────────────┘ │
│               ↓                          │
│    actualizador_matriz.py                │
│               ↓                          │
│  ┌────────────────────────────────────┐ │
│  │  Verifica versiones en GitHub       │ │
│  │  Compara con versiones locales      │ │
│  │  Descarga actualizaciones           │ │
│  │  Aplica cambios automáticamente     │ │
│  └────────────────────────────────────┘ │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│         MICROSERVICIOS                   │
│  ┌──────┐  ┌──────┐  ┌──────┐          │
│  │EXIROS│  │SUPLOS│  │SIDOC │          │
│  └──────┘  └──────┘  └──────┘          │
│  ┌────────┐  ┌──────────┐              │
│  │RIOPAILA│  │MANUELITA │              │
│  └────────┘  └──────────┘              │
└─────────────────────────────────────────┘
```

## 📁 Estructura de Archivos

### Archivos Principales

```
exiros/
├── interfaz_matriz.py          # Interfaz principal con botón de actualización
├── actualizador_matriz.py      # Motor de actualización centralizado
├── version_matriz.json         # Control de versión de la matriz
│
├── EXIROS/
│   ├── interfaz_planos.py
│   ├── leer_planos.py
│   └── version.json           # v1.0.0
│
├── SUPLOS/
│   ├── interfaz_suplos.py
│   └── version_suplos.json    # v1.0.0
│
├── SIDOC/
│   ├── interfaz_sidoc.py
│   └── version_sidoc.json     # v1.0.0
│
├── PROYECTO DESCARGAS RIOPAILAa/
│   ├── main.py
│   ├── src/
│   │   ├── interfaz_procesos.py
│   │   └── actualizador.py    # Actualizador individual (legacy)
│   └── version.json           # v1.0.0
│
└── [externa] MANUELITA AUTOMATITACION/
    ├── interfaz_manuelita_azul_blanco.py
    └── version.json           # v1.0.0
```

### Archivos de Configuración

Cada módulo tiene su archivo `version.json`:

```json
{
  "version": "1.0.0",
  "fecha": "2024-12-01",
  "modulo": "NOMBRE_MODULO",
  "cambios": [
    "Lista de cambios en esta versión"
  ]
}
```

## 🚀 Cómo Funciona

### 1. Usuario hace clic en "Actualizar Sistema"

El botón verde en la barra superior de la **Interfaz Matriz**.

### 2. Verificación de Versiones

```python
actualizador_matriz.verificar_y_actualizar(parent)
```

- Lee `version.json` local de cada módulo
- Consulta `version.json` remoto en GitHub
- Compara versiones (formato X.Y.Z)

### 3. Muestra Ventana de Actualizaciones

Si hay actualizaciones disponibles:
- ✅ Lista todos los módulos con actualizaciones
- 📝 Muestra versión actual → versión nueva
- 📋 Lista de cambios de cada módulo
- ☑️ Checkboxes para seleccionar qué actualizar

### 4. Descarga y Aplicación

Para cada módulo seleccionado:
1. **Descarga** archivos desde GitHub a carpeta temporal
2. **Crea respaldo** de archivos actuales
3. **Aplica actualización** copiando nuevos archivos
4. **Limpia** archivos temporales

### 5. Confirmación

Mensaje de éxito con recomendación de reiniciar la aplicación.

## ⚙️ Configuración

### Configurar URL de GitHub

Editar en `actualizador_matriz.py` línea 18:

```python
GITHUB_RAW_URL = "https://raw.githubusercontent.com/TU_USUARIO/TU_REPO/main/"
```

**Ejemplo:**
```python
GITHUB_RAW_URL = "https://raw.githubusercontent.com/agroparts/sistema-planos/main/"
```

### Formato de URLs

GitHub Raw URLs siguen este formato:
```
https://raw.githubusercontent.com/[usuario]/[repositorio]/[branch]/[archivo]
```

**Ejemplos:**
- `https://raw.githubusercontent.com/agroparts/sistema-planos/main/interfaz_matriz.py`
- `https://raw.githubusercontent.com/agroparts/sistema-planos/main/EXIROS/version.json`

## 🔐 Seguridad

### Respaldos Automáticos

Antes de actualizar, se crean respaldos:
```
respaldo_exiros_1.0.0/
respaldo_suplos_1.0.0/
respaldo_riopaila_1.0.0/
```

### Verificación de Archivos

- Solo descarga archivos especificados en `MODULOS` (líneas 24-74)
- Verifica código de estado HTTP 200
- Maneja errores de red y timeout

### Rollback Manual

Si algo falla, restaurar desde respaldo:
```bash
# Ejemplo: restaurar EXIROS
xcopy /E /Y respaldo_exiros_1.0.0\* EXIROS\
```

## 📊 Versionado Semántico

Formato: `MAJOR.MINOR.PATCH` (X.Y.Z)

- **MAJOR** (X): Cambios incompatibles con versión anterior
- **MINOR** (Y): Nuevas funcionalidades compatibles
- **PATCH** (Z): Corrección de bugs

**Ejemplos:**
- `1.0.0` → `1.0.1` : Bug fix menor
- `1.0.1` → `1.1.0` : Nueva funcionalidad
- `1.5.3` → `2.0.0` : Cambio incompatible (breaking change)

## 📝 Proceso de Publicación

### 1. Actualizar version.json

```json
{
  "version": "1.1.0",  // Incrementar
  "fecha": "2024-12-05",  // Fecha actual
  "modulo": "EXIROS",
  "cambios": [
    "Nuevo validador de planos",
    "Mejoras de interfaz",
    "Corrección de bug en exportación"
  ]
}
```

### 2. Subir a GitHub

```bash
git add .
git commit -m "v1.1.0 - Mejoras EXIROS"
git push origin main
```

### 3. Los Usuarios Actualizan

Los usuarios solo hacen clic en **"🔄 Actualizar Sistema"** en la Interfaz Matriz.

## 🎯 Ventajas del Sistema

✅ **Centralizado**: Un solo botón actualiza todo
✅ **Selectivo**: Usuario elige qué módulos actualizar
✅ **Seguro**: Respaldos automáticos antes de actualizar
✅ **Transparente**: Muestra cambios y versiones
✅ **Offline-safe**: Funciona incluso si algunos módulos no tienen actualización
✅ **Independiente**: Cada módulo puede actualizarse por separado

## 🛠️ Troubleshooting

### "No se encontró el módulo de actualización"

**Causa**: Falta `actualizador_matriz.py`

**Solución**:
```bash
# Verificar que existe
dir actualizador_matriz.py

# Si no existe, descargar manualmente desde GitHub
```

### "Error al verificar actualizaciones"

**Causa**: Sin conexión a internet o URL incorrecta

**Solución**:
1. Verificar conexión a internet
2. Verificar `GITHUB_RAW_URL` en `actualizador_matriz.py`
3. Verificar que el repositorio es público

### "Error al descargar archivo X"

**Causa**: Archivo no existe en GitHub o ruta incorrecta

**Solución**:
1. Verificar que el archivo existe en GitHub
2. Verificar ruta en `MODULOS` (líneas 24-74)
3. Verificar nombre exacto (case-sensitive)

### Restaurar desde Respaldo

```bash
# Windows PowerShell
xcopy /E /Y respaldo_[modulo]_[version]\* [carpeta_destino]\

# Ejemplo: Restaurar EXIROS a versión 1.0.0
xcopy /E /Y respaldo_exiros_1.0.0\* EXIROS\
```

## 📞 Soporte

Para problemas de actualización:
- Revisar logs en consola
- Verificar respaldos en carpeta raíz
- Contactar: soporte@agroparts.com

## 🔄 Historial de Versiones

### v1.0.0 (2024-12-01)
- ✨ Sistema de actualización centralizado
- ✨ Integración de 6 módulos
- ✨ Interfaz gráfica para actualizaciones
- ✨ Respaldos automáticos
- ✨ Versionado semántico

---

© 2024 AGROPARTS - Sistema de Actualización Centralizado
