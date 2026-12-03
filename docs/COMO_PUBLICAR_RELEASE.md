# 📦 Cómo Publicar un Release en GitHub

## ✅ Sistema Listo

El sistema de auto-actualización está **100% implementado y funcionando**. Solo necesitas publicar el primer release para activarlo.

---

## 🎯 Proceso Rápido (5 pasos)

### 1️⃣ Generar el Ejecutable

```bash
cd scripts
.\GENERAR EXE.bat
```

Esto crea: `Lector de planos.exe` (en la raíz del proyecto)

---

### 2️⃣ Ir a GitHub Releases

Abre tu navegador y ve a:

```
https://github.com/comeragroparts-lgtm/matriz/releases
```

---

### 3️⃣ Crear Nuevo Release

1. Click en **"Create a new release"** (botón verde arriba derecha)

2. **Configurar el Release:**

   - **Tag version:** `v1.9.0`
     - ⚠️ IMPORTANTE: El tag debe empezar con "v" seguido del número de versión

   - **Release title:** `v1.9.0 - Sistema de Auto-actualización`

   - **Description:** (copiar y pegar esto)
     ```markdown
     ## 🚀 Novedades v1.9.0
     
     ### ⚡ Sistema de Auto-actualización
     - ✅ El ejecutable ahora se actualiza automáticamente desde GitHub
     - 🔄 Detecta nuevas versiones al abrir la aplicación
     - 📥 Descarga e instala actualizaciones con un solo clic
     - 🔒 Sistema de backup automático antes de actualizar
     
     ### 🏗️ Mejoras de Arquitectura
     - Estructura profesional: `apps/`, `assets/`, `config/`, `src/`
     - Todas las rutas corregidas y optimizadas
     - Sistema modular con aplicaciones independientes
     
     ### 📦 Aplicaciones Incluidas
     - 🏢 **Matriz:** Interfaz central de gestión
     - 📋 **EXIROS:** Lector de planos y generador de solicitudes
     - 🌱 **SUPLOS:** Gestión de suplementos
     - 📦 **SIDOC:** Sistema de documentación
     - 🍬 **RIOPAILA:** Procesos específicos Riopaila
     - 🌾 **MANUELITA:** Procesos específicos Manuelita
     
     ---
     
     ## 📥 Instalación
     
     1. Descarga **Lector de planos.exe**
     2. Ejecuta el archivo
     3. ¡Listo! El sistema está configurado
     
     ---
     
     ## 🔄 Actualización Automática
     
     Si ya tienes una versión anterior instalada:
     
     1. Abre la aplicación
     2. Click en "🔄 Actualizar Sistema"
     3. Click en "⚡ Actualizar Sistema Completo"
     4. Confirma y espera
     5. La aplicación se reiniciará automáticamente con la nueva versión
     
     ---
     
     ## ⚙️ Requisitos
     
     - Windows 10 o superior
     - .NET Framework (incluido en Windows)
     - 500 MB de espacio en disco
     
     ---
     
     ## 📝 Versión Completa
     
     **Tag:** v1.9.0  
     **Fecha:** Diciembre 2026  
     **Tamaño:** ~245 MB  
     **Arquitectura:** 64-bit  
     ```

---

### 4️⃣ Adjuntar el Ejecutable

1. En la sección **"Attach binaries"**, haz clic en el área o arrastra el archivo

2. Selecciona: `Lector de planos.exe` (el que está en la raíz del proyecto)

3. ⚠️ **CRÍTICO:** El nombre del archivo DEBE ser exactamente:
   ```
   Lector de planos.exe
   ```
   (Con espacio, sin mayúsculas extra, sin modificar)

4. Espera a que termine de subir (puede tardar varios minutos, es ~245 MB)

---

### 5️⃣ Publicar

1. ✅ Marca la casilla: **"Set as the latest release"**

2. Click en **"Publish release"** (botón verde)

3. ✅ ¡Listo! El release está publicado

---

## 🎉 Resultado

Una vez publicado:

- ✅ El release aparecerá en: https://github.com/comeragroparts-lgtm/matriz/releases
- ✅ Los usuarios verán la actualización disponible automáticamente
- ✅ Podrán actualizar con un solo clic desde la interfaz
- ✅ El sistema descargará, instalará y reiniciará automáticamente

---

## 📱 Verificar que Funcionó

### Método 1: Desde la web
1. Ve a: https://github.com/comeragroparts-lgtm/matriz/releases
2. Debes ver "v1.9.0" como "Latest"
3. El asset "Lector de planos.exe" debe aparecer listado

### Método 2: Desde el ejecutable
1. Abre `Lector de planos.exe`
2. Click en "🔄 Actualizar Sistema"
3. Si el release está bien configurado, NO debería aparecer actualización (ya estás en la última versión)

---

## 🔄 Publicar Futuras Actualizaciones

Para publicar v1.9.1, v1.9.2, etc:

1. **Actualizar versión en código:**
   - Editar `config/version_matriz.json`
   - Cambiar "version" a "1.9.1"

2. **Generar nuevo .exe:**
   ```bash
   cd scripts
   .\GENERAR EXE.bat
   ```

3. **Commit y push:**
   ```bash
   git add -A
   git commit -m "v1.9.1 - Descripción de cambios"
   git push origin main
   ```

4. **Crear nuevo release:**
   - Repetir pasos 2-5 de arriba
   - Cambiar tag a `v1.9.1`
   - Adjuntar el nuevo `Lector de planos.exe`

5. **¡Automático!**
   - Los usuarios verán la actualización
   - Un click y se actualiza todo

---

## 🛡️ Notas Importantes

### ✅ Hacer SIEMPRE:
- Tag con formato `v1.9.0` (con "v" al inicio)
- Archivo con nombre exacto: `Lector de planos.exe`
- Marcar como "latest release"
- Verificar que el archivo se subió completo (~245 MB)

### ❌ NO hacer:
- NO cambiar el nombre del archivo adjunto
- NO olvidar la "v" en el tag
- NO publicar sin marcar "latest"
- NO subir ejecutables sin probar localmente primero

---

## 🔐 Repositorio Privado

Si tu repositorio es **privado**, necesitas:

1. **Generar Personal Access Token:**
   - GitHub → Settings → Developer settings
   - Personal access tokens → Tokens (classic)
   - Generate new token
   - Permisos: `repo` (full)

2. **Configurar en el proyecto:**
   - Crear: `config/github_config.py`
   - Contenido:
     ```python
     GITHUB_TOKEN = "ghp_tu_token_aqui"
     
     def get_token():
         return GITHUB_TOKEN
     
     def is_configured():
         return GITHUB_TOKEN is not None and len(GITHUB_TOKEN) > 0
     ```

3. **⚠️ NUNCA subir este archivo al repo:**
   - Ya está en `.gitignore`
   - Es solo para uso local

---

## 📞 Soporte

Si algo no funciona:

1. Verifica que el release esté marcado como "latest"
2. Verifica que el archivo se llame exactamente "Lector de planos.exe"
3. Verifica que el tag empiece con "v"
4. Revisa la consola de la aplicación para ver mensajes de error

---

## ✨ Resumen

```
1. Generar .exe → scripts\GENERAR EXE.bat
2. Ir a GitHub Releases
3. Create new release
4. Tag: v1.9.0
5. Adjuntar: Lector de planos.exe
6. Marcar "latest"
7. Publish
8. ✅ ¡Listo!
```

**Todo lo demás es automático para el usuario** 🚀
