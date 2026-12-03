# 🔐 SEGURIDAD Y PRIVACIDAD

## ⚠️ INFORMACIÓN IMPORTANTE ANTES DE SUBIR A GIT

### ✅ Archivos SEGUROS para subir a GitHub:

- ✅ Todo el código fuente (`.py`)
- ✅ `requirements.txt`
- ✅ `README.md`, `INSTRUCCIONES_USO.md`
- ✅ `CREDENCIALES.example.md` (archivo de ejemplo SIN credenciales reales)
- ✅ `.gitignore`
- ✅ Archivos de configuración sin credenciales
- ✅ `version.json`
- ✅ Imágenes de interfaz (`dddddd.PNG`, `dddddd.ico`)

### ❌ Archivos que NUNCA debes subir:

- ❌ `CREDENCIALES.md` - Contiene usuario/contraseña reales
- ❌ `*.db` - Base de datos con datos reales
- ❌ `*.xlsx`, `*.xls` - Archivos Excel con información sensible
- ❌ `CODIGOS_PROCESOS_EXTRAIDOS.txt` - Códigos de procesos reales
- ❌ PDFs con especificaciones del cliente
- ❌ Capturas de pantalla con datos reales
- ❌ Logs con credenciales o datos sensibles
- ❌ `build/`, `dist/`, `__pycache__/`

## 🛡️ VERIFICACIÓN ANTES DE GIT PUSH

### Paso 1: Verificar .gitignore

```bash
# Ver qué archivos se van a subir
git status

# Verificar que archivos sensibles estén ignorados
git check-ignore CREDENCIALES.md
git check-ignore *.db
git check-ignore *.xlsx
```

### Paso 2: Verificar no hay credenciales hardcodeadas

```bash
# Buscar contraseñas en el código (desde Git Bash o PowerShell)
git grep -i "password.*=" -- "*.py"
git grep -i "usuario.*=" -- "*.py"
git grep -i "api_key.*=" -- "*.py"
```

**Resultado esperado**: Solo debe aparecer código como `self.password = tk.StringVar()` (variables vacías)

### Paso 3: Limpiar historial si ya subiste credenciales

Si accidentalmente ya subiste credenciales:

```bash
# OPCIÓN 1: BFG Repo-Cleaner (recomendado)
# Descargar de: https://rtyley.github.io/bfg-repo-cleaner/
bfg --delete-files CREDENCIALES.md
git reflog expire --expire=now --all
git gc --prune=now --aggressive

# OPCIÓN 2: git filter-branch (más manual)
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch CREDENCIALES.md" \
  --prune-empty --tag-name-filter cat -- --all

git push origin --force --all
```

## 📋 CHECKLIST ANTES DE HACER GIT PUSH

- [ ] Verificar que `CREDENCIALES.md` esté en `.gitignore`
- [ ] Confirmar que no hay archivos `.db` ni `.xlsx` en staging
- [ ] Revisar `git status` para ver qué se va a subir
- [ ] Buscar credenciales hardcodeadas con `git grep`
- [ ] Verificar que solo `CREDENCIALES.example.md` se suba (NO `CREDENCIALES.md`)
- [ ] Comprobar que las URLs en el código NO contienen credenciales
- [ ] Revisar que no hay tokens o API keys en el código

## 🔒 BUENAS PRÁCTICAS

### 1. Variables de Entorno (Recomendado para Producción)

Crear archivo `.env` (también en .gitignore):

```bash
RIOPAILA_USERNAME=usuario@example.com
RIOPAILA_PASSWORD=contraseña123
CRM_USERNAME=usuario_crm
CRM_PASSWORD=password_crm
CRM_SECRET_ID=abc123
CRM_API_KEY=xyz789
```

Cargar en Python:

```python
import os
from dotenv import load_dotenv

load_dotenv()

usuario = os.getenv('RIOPAILA_USERNAME')
password = os.getenv('RIOPAILA_PASSWORD')
```

### 2. Archivo de Configuración Local

Crear `config_local.json` (en .gitignore):

```json
{
  "riopaila": {
    "username": "usuario@example.com",
    "password": "contraseña123"
  },
  "crm": {
    "username": "usuario_crm",
    "password": "password_crm",
    "secret_id": "abc123",
    "api_key": "xyz789"
  }
}
```

### 3. Keyring del Sistema (Más seguro)

```python
import keyring

# Guardar
keyring.set_password("riopaila", "username", "usuario@example.com")

# Leer
username = keyring.get_password("riopaila", "username")
```

## 🚨 QUÉ HACER SI SUBISTE CREDENCIALES POR ERROR

### Acción Inmediata:

1. **Cambiar TODAS las contraseñas comprometidas**
2. **Regenerar API keys y tokens**
3. **Limpiar el historial de Git** (ver comandos arriba)
4. **Force push** al repositorio
5. **Notificar al equipo de seguridad**

### Prevención:

- Usar hooks de Git para detectar credenciales:

```bash
# En .git/hooks/pre-commit
#!/bin/sh
if git diff --cached --name-only | grep -q "CREDENCIALES.md"; then
    echo "ERROR: No puedes hacer commit de CREDENCIALES.md"
    exit 1
fi
```

## 📞 CONTACTO DE SEGURIDAD

Si descubres una vulnerabilidad de seguridad:
- **Email**: seguridad@agroparts.com
- **NO** reportes en issues públicos de GitHub

---

## ✅ RESUMEN: Archivo está seguro si...

- ✅ No contiene contraseñas, tokens o API keys en texto plano
- ✅ No tiene datos personales o confidenciales
- ✅ No incluye información de clientes reales
- ✅ Está listado en este README como "seguro para subir"
- ✅ Has verificado con `git grep` que no hay credenciales

---

© 2024 AGROPARTS - Guía de Seguridad
