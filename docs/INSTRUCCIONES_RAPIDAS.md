# ⚡ INSTRUCCIONES RÁPIDAS - SISTEMA DE ACTUALIZACIÓN

## 🎯 ¿Qué se implementó?

✅ **Botón de actualización automática en la Interfaz Matriz**
- Actualiza TODOS los módulos (EXIROS, SUPLOS, SIDOC, RIOPAILA, MANUELITA)
- Desde un solo clic
- Con interfaz gráfica moderna
- Respaldos automáticos

## 🚀 Cómo Probarlo AHORA (Sin GitHub)

1. **Abrir la Interfaz Matriz**:
```bash
python interfaz_matriz.py
```

2. **Hacer clic en el botón verde** "🔄 Actualizar Sistema" (arriba a la izquierda)

3. **Verás un mensaje**: "Verificando actualizaciones..."

4. **Resultado esperado SIN GitHub**:
   - Mensaje: "Todos los módulos están actualizados" ✓
   - (Porque todavía no hay URL de GitHub configurada)

## 📝 Configurar GitHub (3 Pasos)

### PASO 1: Crear Repositorio

1. Ir a https://github.com
2. Clic en "New Repository"
3. Nombre: `agroparts-planos` (o el que prefieras)
4. ✅ Public
5. ❌ NO agregar README, .gitignore ni license
6. Clic en "Create repository"

### PASO 2: Subir Código

```bash
cd "c:\Users\gestion.ti\Desktop\exiros\exiros"

# Verificar que CREDENCIALES.md está bloqueado
git check-ignore CREDENCIALES.md
# Debe mostrar: .gitignore:XX:CREDENCIALES.md

# Inicializar (si no existe)
git init

# Agregar archivos
git add .

# Ver qué se va a subir
git status
# VERIFICAR que NO aparezca CREDENCIALES.md

# Commit
git commit -m "v1.0.0 - Sistema con actualización automática"

# Conectar con GitHub (usar TU URL del paso 1)
git branch -M main
git remote add origin https://github.com/TU_USUARIO/TU_REPO.git

# Subir
git push -u origin main
```

### PASO 3: Configurar URL en el Código

Editar `actualizador_matriz.py` línea 18:

```python
# CAMBIAR ESTO:
GITHUB_RAW_URL = "https://raw.githubusercontent.com/USUARIO/REPO/main/"

# POR TU URL REAL (ejemplo):
GITHUB_RAW_URL = "https://raw.githubusercontent.com/agroparts/agroparts-planos/main/"
```

**¡IMPORTANTE!** Usar `raw.githubusercontent.com`, NO `github.com`

## ✅ Probar con GitHub

1. **Abrir Interfaz Matriz**
2. **Clic en "🔄 Actualizar Sistema"**
3. **Resultado esperado**:
   - ✓ Se conecta a GitHub
   - ✓ Muestra: "Todos los módulos están actualizados" (porque subiste v1.0.0)

## 📦 Publicar Una Actualización (Ejemplo)

### 1. Modificar Algo

Ejemplo: Mejorar EXIROS

### 2. Actualizar version.json

Editar `EXIROS/version.json`:

```json
{
  "version": "1.0.1",  ← Cambiar de 1.0.0 a 1.0.1
  "fecha": "2024-12-05",  ← Fecha actual
  "modulo": "EXIROS",
  "cambios": [
    "Corrección de bug en validación",
    "Mejora de rendimiento"
  ]
}
```

### 3. Subir a GitHub

```bash
git add EXIROS/version.json
git add EXIROS/interfaz_planos.py  # Si modificaste código
git commit -m "v1.0.1 - Correcciones EXIROS"
git push
```

### 4. Los Usuarios Actualizan

Los usuarios:
1. Abren Interfaz Matriz
2. Clic en "🔄 Actualizar Sistema"
3. ✓ Ven que EXIROS tiene actualización disponible
4. ☑ Seleccionan EXIROS
5. Clic en "Actualizar"
6. ✓ Se actualiza automáticamente

## 🔐 Seguridad - VERIFICAR ANTES DE GIT PUSH

```bash
# 1. Ver qué se va a subir
git status

# 2. Verificar que CREDENCIALES.md está ignorado
git check-ignore -v CREDENCIALES.md

# 3. Buscar contraseñas hardcodeadas (no debe encontrar nada malo)
git grep -i "password.*=" -- "*.py" | Select-String -Pattern "=['\"]" -NotMatch

# 4. Si TODO está bien, hacer push
git push
```

### ⚠️ SI ves CREDENCIALES.md en `git status`:

```bash
# NO HACER PUSH - Primero quitar del staging:
git reset HEAD CREDENCIALES.md

# Verificar .gitignore
cat .gitignore | Select-String "CREDENCIALES"
```

## 🎨 Interfaz de Usuario

### Botón en Header
El botón verde "🔄 Actualizar Sistema" está arriba a la izquierda, al lado de "? Modo Ayuda"

### Ventana de Actualización
Muestra cada módulo con:
- ✅ Checkbox para seleccionar
- 🎨 Color distintivo por empresa
- 📊 Versión actual → Nueva versión
- 📝 Lista de cambios

### Barra de Progreso
Durante la actualización muestra:
- Nombre del módulo que se está actualizando
- Progreso visual
- Mensajes de estado

## 📂 Estructura de Archivos

```
exiros/
│
├── interfaz_matriz.py ✅ (modificado con botón)
├── actualizador_matriz.py ✅ (nuevo - 600 líneas)
├── version_matriz.json ✅ (nuevo)
│
├── EXIROS/
│   └── version.json ✅ (nuevo)
│
├── version_suplos.json ✅ (nuevo)
├── version_sidoc.json ✅ (nuevo)
│
├── PROYECTO DESCARGAS RIOPAILAa/
│   ├── version.json ✅ (ya existía)
│   ├── CREDENCIALES.example.md ✅ (nuevo)
│   ├── SEGURIDAD.md ✅ (nuevo)
│   └── PRE_GIT_CHECKLIST.md ✅ (nuevo)
│
└── [externa] MANUELITA AUTOMATITACION/
    └── version.json ✅ (nuevo)
```

## 🆘 Problemas Comunes

### "No se encontró el módulo de actualización"
- Verificar que `actualizador_matriz.py` existe
- Reiniciar la aplicación

### "Error al verificar actualizaciones"
- Sin internet → Normal, seguir trabajando offline
- URL incorrecta → Verificar `GITHUB_RAW_URL` en línea 18

### "Error 404" al actualizar
- El repositorio no es público → Hacerlo público en GitHub
- La URL está mal → Usar `raw.githubusercontent.com`

### Restaurar Versión Anterior
```bash
# Se creó respaldo automático
# Ejemplo: restaurar EXIROS
xcopy /E /Y respaldo_exiros_1.0.0\* EXIROS\
```

## 📞 Contacto

¿Dudas? Revisar:
- `SISTEMA_ACTUALIZACION.md` - Documentación completa
- `RESUMEN_IMPLEMENTACION.md` - Detalles técnicos
- `SEGURIDAD.md` - Guía de seguridad

---

## 🎉 ¡Todo Listo!

El sistema está **100% funcional**. Solo falta:
1. Crear repositorio en GitHub
2. Configurar URL en `actualizador_matriz.py`
3. Hacer push inicial

Después de eso, **todo funciona automáticamente** 🚀

