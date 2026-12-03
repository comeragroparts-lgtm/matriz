# 🔄 Sistema de Actualización Automática - Riopaila

## 📋 Descripción

El sistema de actualización permite a los usuarios actualizar la aplicación sin tener que reinstalar manualmente. Solo hacen clic en el botón "🔄" y la aplicación se actualiza automáticamente.

## 🚀 Cómo Funciona

### Para el Usuario Final:
1. Hacer clic en el botón **🔄** en la esquina superior derecha
2. Si hay actualizaciones, aparecerá un diálogo mostrando:
   - Versión actual
   - Nueva versión disponible
   - Lista de cambios
3. Hacer clic en "⬇ Actualizar Ahora"
4. La aplicación descarga e instala la actualización
5. Se reinicia automáticamente con la nueva versión

### Para el Desarrollador:

## 📦 Configuración del Sistema

### 1. Subir Código a GitHub

```bash
# Crear repositorio en GitHub
# Luego ejecutar:
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/riopaila-app.git
git push -u origin main
```

### 2. Configurar URLs en `actualizador.py`

Editar el archivo `src/actualizador.py` y cambiar:

```python
GITHUB_RAW_URL = "https://raw.githubusercontent.com/TU_USUARIO/riopaila-app/main/"
GITHUB_API_URL = "https://api.github.com/repos/TU_USUARIO/riopaila-app/contents/"
```

### 3. Crear una Nueva Versión

1. **Actualizar `version.json`:**
```json
{
  "version": "1.1.0",
  "fecha": "2024-12-15",
  "cambios": [
    "Nueva funcionalidad X",
    "Corrección de bug Y",
    "Mejora de rendimiento Z"
  ]
}
```

2. **Hacer cambios en el código**

3. **Subir a GitHub:**
```bash
git add .
git commit -m "v1.1.0 - Nuevas mejoras"
git push
```

4. **Crear Release (opcional pero recomendado):**
   - Ir a GitHub → Releases → New Release
   - Tag version: `v1.1.0`
   - Title: `Versión 1.1.0`
   - Description: Lista de cambios
   - Publish release

### 4. Los Usuarios Actualizan Automáticamente

Los usuarios ahora pueden:
1. Abrir la aplicación
2. Hacer clic en 🔄
3. Ver los cambios y actualizar

## 🔐 Alternativa: Servidor Propio

Si no quieres usar GitHub público, puedes usar:

### Opción A: GitHub Privado
- Crear un **Personal Access Token**
- Agregar al código:
```python
headers = {"Authorization": f"token {GITHUB_TOKEN}"}
response = requests.get(url, headers=headers)
```

### Opción B: Servidor Web Propio
1. Subir archivos a tu servidor web
2. Cambiar URLs en `actualizador.py`:
```python
SERVIDOR_URL = "https://tuservidor.com/actualizaciones/"
```

### Opción C: Google Drive / Dropbox
1. Subir archivos a Drive/Dropbox
2. Obtener enlaces públicos
3. Usar esos enlaces en el actualizador

## 📁 Estructura de Archivos

```
PROYECTO DESCARGAS RIOPAILAa/
├── version.json           # Versión actual
├── src/
│   ├── interfaz_procesos.py
│   └── actualizador.py    # Módulo de actualización
├── actualizaciones/       # Carpeta temporal (auto-creada)
└── respaldo_X.X.X/       # Respaldos automáticos
```

## 🛡️ Seguridad

- Se crea respaldo automático antes de actualizar
- Si falla, se puede revertir manualmente
- Solo se descargan archivos específicos (no todo el proyecto)

## ⚙️ Personalización

### Cambiar archivos que se actualizan:

En `actualizador.py`, modificar la lista:
```python
archivos = [
    "src/interfaz_procesos.py",
    "src/controller.py",
    "version.json",
    "requirements.txt"
]
```

### Cambiar frecuencia de verificación:

Agregar verificación automática al iniciar:
```python
def __init__(self):
    # ... código existente ...
    
    # Verificar actualizaciones al iniciar (opcional)
    if ACTUALIZADOR_DISPONIBLE:
        self.after(2000, self._verificar_actualizacion_silenciosa)
```

## 📝 Notas Importantes

1. **Internet Requerido**: El sistema necesita conexión a internet
2. **Permisos**: En algunos casos Windows puede pedir permisos de administrador
3. **Antivirus**: Algunos antivirus pueden bloquear la descarga (agregar excepción)
4. **Versionado Semántico**: Usar formato `X.Y.Z` (Major.Minor.Patch)

## 🐛 Solución de Problemas

### "No se puede conectar al servidor"
- Verificar conexión a internet
- Verificar que las URLs estén correctas
- Verificar que el repositorio sea público

### "Error al aplicar actualización"
- Verificar permisos de escritura en la carpeta
- Cerrar otros programas que usen los archivos
- Ejecutar como administrador

### "Versión no compatible"
- Asegurar formato X.Y.Z en version.json
- No usar letras o caracteres especiales

## 📞 Soporte

Para problemas técnicos:
- Email: soporte@agroparts.com
- GitHub Issues: https://github.com/TU_USUARIO/riopaila-app/issues

---

© 2024 AGROPARTS - Sistema de Actualización Automática
