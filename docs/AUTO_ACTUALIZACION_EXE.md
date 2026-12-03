# 🔄 Sistema de Auto-actualización del Ejecutable

## 📋 Descripción General

El sistema de auto-actualización permite que el ejecutable `Lector de planos.exe` se actualice automáticamente desde GitHub Releases sin intervención manual del usuario.

---

## 🎯 Componentes del Sistema

### 1. **actualizar_exe.py** (src/)
Script independiente que maneja la descarga y reemplazo del ejecutable.

**Funciones principales:**
- `obtener_ultima_version()` - Consulta GitHub API para obtener último release
- `descargar_nueva_version()` - Descarga el .exe con barra de progreso
- `actualizar_exe()` - Reemplaza el ejecutable y reinicia la app

**Proceso:**
1. Obtiene info del último release en GitHub
2. Busca el asset "Lector de planos.exe"
3. Descarga el archivo a carpeta temporal
4. Crea backup del .exe actual
5. Reemplaza el ejecutable
6. Reinicia la aplicación

---

### 2. **actualizador_matriz.py** (src/)
Sistema centralizado de actualizaciones extendido para detectar y lanzar actualización del .exe.

**Nuevos métodos:**
- `obtener_version_ejecutable_remota()` - Verifica versión en GitHub Releases
- `verificar_actualizaciones()` - Ahora detecta actualizaciones del .exe cuando `sys.frozen == True`

**UI Mejorada:**
- Tarjeta especial para actualización del ejecutable (color dorado/naranja)
- Botón "⚡ Actualizar Sistema Completo"
- Advertencia de reinicio automático

---

### 3. **GENERAR EXE.bat** (scripts/)
Actualizado para incluir `actualizar_exe.py` en el ejecutable empaquetado.

**Cambio:**
```bat
--hidden-import actualizar_exe ^
```

---

## 🚀 Flujo de Actualización

### Usuario Final:

```
1. Usuario abre "Lector de planos.exe"
   ↓
2. Hace clic en "🔄 Actualizar Sistema"
   ↓
3. Sistema detecta:
   - Actualizaciones de módulos (.py internos)
   - Nueva versión del ejecutable (.exe)
   ↓
4. Muestra ventana con opciones:
   • Actualizar módulos seleccionados
   • ⚡ Actualizar Sistema Completo (.exe)
   ↓
5. Usuario hace clic en "⚡ Actualizar Sistema Completo"
   ↓
6. Confirma el diálogo de advertencia
   ↓
7. Sistema automáticamente:
   - Descarga nuevo .exe desde GitHub
   - Crea backup del actual
   - Reemplaza ejecutable
   - Reinicia aplicación
   ↓
8. ✅ Aplicación reinicia con nueva versión
```

---

## 📦 Publicación de Releases en GitHub

### Proceso Completo (Desarrollador):

#### 1. **Actualizar versión**

Editar `config/version_matriz.json`:
```json
{
  "version": "1.9.0",
  "fecha": "2026-12-01",
  "cambios": [
    "Implementado sistema de auto-actualización del ejecutable",
    "Mejorada interfaz de actualizaciones",
    "Corregidos errores menores"
  ]
}
```

#### 2. **Generar nuevo ejecutable**

```bash
cd c:\Users\gestion.ti\Desktop\exiros\exiros\scripts
.\GENERAR EXE.bat
```

Esto genera:
- `dist\Lector de planos.exe`
- Copia en raíz: `Lector de planos.exe`

#### 3. **Commit y push**

```bash
git add -A
git commit -m "v1.9.0 - Sistema de auto-actualización del .exe"
git push origin main
```

#### 4. **Crear Release en GitHub**

**Opción A: Interfaz Web de GitHub**

1. Ir a: https://github.com/comeragroparts-lgtm/matriz/releases
2. Click en "Create a new release"
3. Configurar release:
   - **Tag version:** `v1.9.0`
   - **Release title:** `v1.9.0 - Sistema de Auto-actualización`
   - **Description:**
     ```markdown
     ## 🚀 Novedades v1.9.0
     
     - ✅ Sistema de auto-actualización del ejecutable
     - 🔄 Actualización automática desde GitHub Releases
     - 🎨 Interfaz mejorada de actualizaciones
     - 🐛 Correcciones menores
     
     ## 📥 Instalación
     
     Descarga `Lector de planos.exe` y ejecuta.
     
     ## 🔄 Actualización
     
     Si ya tienes una versión anterior, abre la aplicación y haz clic en "🔄 Actualizar Sistema".
     ```
4. **Adjuntar archivo:**
   - Click en "Attach binaries by dropping them here or selecting them"
   - Seleccionar: `Lector de planos.exe` (el de la raíz del proyecto)
   - **IMPORTANTE:** El nombre DEBE ser exactamente "Lector de planos.exe"
5. Marcar "Set as the latest release"
6. Click en "Publish release"

**Opción B: GitHub CLI (gh)**

```bash
# Crear release con ejecutable
gh release create v1.9.0 "Lector de planos.exe" ^
  --title "v1.9.0 - Sistema de Auto-actualización" ^
  --notes "Sistema de auto-actualización del ejecutable implementado"
```

---

## 🔧 Verificación del Sistema

### Comprobar que funciona:

1. **Desarrollo:**
   ```bash
   python src/actualizar_exe.py "Lector de planos.exe"
   ```

2. **Producción:**
   - Ejecutar `Lector de planos.exe`
   - Ir a "🔄 Actualizar Sistema"
   - Verificar que aparece la tarjeta dorada de actualización del .exe
   - Click en "⚡ Actualizar Sistema Completo"
   - Confirmar y esperar descarga

---

## ⚙️ Configuración de GitHub

### Token Requerido (Para repositorios privados)

Si el repositorio es **privado**, necesitas configurar `config/github_config.py`:

```python
GITHUB_TOKEN = "ghp_tu_token_aqui"

def get_token():
    return GITHUB_TOKEN

def is_configured():
    return GITHUB_TOKEN is not None and len(GITHUB_TOKEN) > 0
```

**Permisos del token:**
- ✅ `repo` (acceso completo a repositorios)
- ✅ `read:packages` (leer releases)

### Generar token:
1. GitHub → Settings → Developer settings
2. Personal access tokens → Tokens (classic)
3. Generate new token
4. Seleccionar permisos: `repo`, `read:packages`
5. Copiar token y pegar en `github_config.py`

---

## 🛡️ Seguridad

### Backup Automático
El sistema crea backup antes de reemplazar:
```
Lector de planos_backup.exe
```

Si algo falla, el backup permite restaurar manualmente.

### Validaciones
- Verifica tamaño del archivo descargado (> 1 MB)
- Comprueba que la descarga sea exitosa
- Intenta restaurar backup si falla el reemplazo

---

## 📝 Logs y Debugging

### Consola de salida:
El sistema imprime logs detallados durante:
- Verificación de versiones
- Descarga del ejecutable
- Reemplazo de archivos
- Reinicio de la aplicación

### Ubicaciones importantes:
- **Temporal de descarga:** `%TEMP%\matriz_update\`
- **Backup:** Mismo directorio que el .exe
- **Logs:** Consola de salida (si se ejecuta desde terminal)

---

## ❓ Troubleshooting

### Problema: "No se encontró ejecutable en release"
**Causa:** El archivo adjunto no se llama exactamente "Lector de planos.exe"
**Solución:** Renombrar el asset en GitHub Release a "Lector de planos.exe"

### Problema: "Error 403 - Acceso denegado"
**Causa:** Repositorio privado sin token configurado
**Solución:** Configurar `config/github_config.py` con token válido

### Problema: "No se pudo reemplazar ejecutable"
**Causa:** Permisos insuficientes o antivirus bloqueando
**Solución:** 
- Ejecutar como administrador
- Agregar excepción en antivirus
- Verificar que el .exe no esté en uso

### Problema: "No se encontró el script de actualización"
**Causa:** `actualizar_exe.py` no fue incluido en el ejecutable
**Solución:** Regenerar .exe con `GENERAR EXE.bat` actualizado

---

## 🎯 Checklist de Publicación

Antes de publicar un release:

- [ ] Actualizada versión en `config/version_matriz.json`
- [ ] Ejecutado `GENERAR EXE.bat` exitosamente
- [ ] Verificado que el .exe funciona localmente
- [ ] Commit y push realizados
- [ ] Release creado en GitHub con tag correcto
- [ ] Ejecutable adjunto con nombre exacto: "Lector de planos.exe"
- [ ] Release marcado como "latest"
- [ ] Probada actualización automática desde versión anterior

---

## 📊 Versionado

### Formato: `MAJOR.MINOR.PATCH`

- **MAJOR:** Cambios incompatibles con versiones anteriores
- **MINOR:** Nuevas funcionalidades compatibles
- **PATCH:** Correcciones de bugs

**Ejemplos:**
- `1.8.0` → `1.9.0` : Nueva funcionalidad (auto-actualización)
- `1.9.0` → `1.9.1` : Corrección de bug
- `1.9.1` → `2.0.0` : Cambio incompatible con v1.x

---

## ✅ Resumen

El sistema de auto-actualización del ejecutable está **100% automatizado** para el usuario final:

1. ✅ Detección automática de nuevas versiones
2. ✅ Descarga automática desde GitHub Releases
3. ✅ Backup automático del ejecutable actual
4. ✅ Reemplazo automático del .exe
5. ✅ Reinicio automático de la aplicación

**Para el desarrollador:**
- Solo necesitas crear el Release en GitHub con el .exe adjunto
- El sistema hace todo lo demás automáticamente

**Sin procesos manuales para el usuario final** ✨
