# 🔧 Corrección de Rutas - v1.8.1

## 🎯 Problema Detectado

Al ejecutar el `.exe` desde `dist/`, aparecía el error:
```
No se encontró el archivo del generador:
C:\Users\gestion.ti\Desktop\exiros\exiros\dist\EXIROS\interfaz_planos.py
```

**Causa raíz:** El ejecutable buscaba archivos `.py` en rutas incorrectas que ya no existen en la nueva estructura.

---

## ✅ Soluciones Aplicadas

### 1. `src/interfaz_matriz.py`

#### Función `abrir_generador()` (Línea ~263)

**ANTES:**
```python
if EMPAQUETADO:
    if python_sys and script_path.exists():
        comando = [python_sys, str(script_path)]
    else:
        comando = [sys.executable, f"--{programa}"]  # Solo como fallback
```

**DESPUÉS:**
```python
if EMPAQUETADO:
    # Cuando está empaquetado, SIEMPRE usar flags --exiros, --suplos, etc.
    comando = [sys.executable, f"--{programa}"]
```

**Razón:** El `.exe` ya tiene todos los módulos embebidos. No debe buscar archivos `.py` externos.

---

#### Función `main()` (Línea ~1157)

**ANTES:**
```python
elif "--suplos" in sys.argv:
    from interfaz_suplos import App  # ❌ No encuentra el módulo
    App().mainloop()
elif "--sidoc" in sys.argv:
    from interfaz_sidoc import App  # ❌ No encuentra el módulo
    App().mainloop()
```

**DESPUÉS:**
```python
elif "--suplos" in sys.argv:
    suplos_dir = str(CARPETA / "apps" / "app_suplos")
    if suplos_dir not in sys.path:
        sys.path.insert(0, suplos_dir)
    from interfaz_suplos import App
    App().mainloop()
elif "--sidoc" in sys.argv:
    sidoc_dir = str(CARPETA / "apps" / "app_sidoc")
    if sidoc_dir not in sys.path:
        sys.path.insert(0, sidoc_dir)
    from interfaz_sidoc import App
    App().mainloop()
```

**Razón:** Necesita agregar las carpetas al `sys.path` para encontrar los módulos.

---

### 2. `src/actualizador_matriz.py`

#### Variable `BASE_DIR` (Línea ~96)

**ANTES:**
```python
BASE_DIR = Path(__file__).parent.resolve()  # ❌ Apunta a src/
```

**DESPUÉS:**
```python
# BASE_DIR debe apuntar a la raíz del proyecto
if getattr(sys, "frozen", False):
    # Ejecutable: carpeta del .exe
    BASE_DIR = Path(sys.executable).parent.resolve()
else:
    # Desarrollo: estamos en src/, subir un nivel
    BASE_DIR = Path(__file__).parent.parent.resolve()
```

**Razón:** BASE_DIR debe ser la raíz del proyecto, no `src/`.

---

#### Diccionario `MODULOS`

**ANTES:**
```python
"matriz": {
    "path": BASE_DIR,  # ❌ Apunta a src/
    "archivos": [
        "interfaz_matriz.py",  # ❌ No está en raíz
        "version_matriz.json"   # ❌ No está en raíz
    ]
}
```

**DESPUÉS:**
```python
"matriz": {
    "path": BASE_DIR / "src",
    "archivos": [
        "src/interfaz_matriz.py",
        "config/version_matriz.json"
    ]
},
"exiros": {
    "path": BASE_DIR / "apps" / "app_exiros",
    "archivos": [
        "apps/app_exiros/interfaz_planos.py",
        "apps/app_exiros/leer_planos.py",
        "apps/app_exiros/version.json"
    ]
},
"suplos": {
    "path": BASE_DIR / "apps" / "app_suplos",
    "archivos": [
        "apps/app_suplos/interfaz_suplos.py",
        "apps/app_suplos/leer_suplos.py",
        "config/version_suplos.json"
    ]
}
```

**Razón:** Rutas actualizadas para la nueva estructura profesional.

---

### 3. `apps/app_exiros/leer_planos.py`

#### Detección de CARPETA (Línea ~36)

**ANTES:**
```python
if getattr(sys, "frozen", False) and CARPETA.name.lower() == "dist" and (CARPETA.parent / "plantillas").exists():
    CARPETA = CARPETA.parent
elif not getattr(sys, "frozen", False) and CARPETA.name.upper() == "EXIROS" and (CARPETA.parent / "plantillas").exists():
    CARPETA = CARPETA.parent
```

**DESPUÉS:**
```python
if getattr(sys, "frozen", False) and CARPETA.name.lower() == "dist" and (CARPETA.parent / "templates").exists():
    CARPETA = CARPETA.parent
elif not getattr(sys, "frozen", False) and CARPETA.name.upper() == "APP_EXIROS" and (CARPETA.parent.parent / "templates").exists():
    CARPETA = CARPETA.parent.parent  # Subir de apps/app_exiros/ a raíz
```

**Razón:** 
- `plantillas/` ya no existe, ahora es `templates/`
- Desde `apps/app_exiros/` debe subir 2 niveles

---

### 4. `apps/app_suplos/leer_suplos.py`

#### Detección de rutas (Línea ~24)

**ANTES:**
```python
if getattr(sys, "frozen", False):
    CARPETA_BASE = Path(sys.executable).resolve().parent
    if CARPETA_BASE.name == "dist":
        CARPETA_BASE = CARPETA_BASE.parent
else:
    CARPETA_BASE = Path(__file__).resolve().parent

CARPETA = CARPETA_BASE / "SUPLOS"  # ❌ No existe
NOMBRE_FIRMA = CARPETA_BASE / "multimedia" / "FIRMA RONALD.png"  # ❌ No existe
```

**DESPUÉS:**
```python
if getattr(sys, "frozen", False):
    CARPETA_BASE = Path(sys.executable).resolve().parent
    if CARPETA_BASE.name == "dist":
        CARPETA_BASE = CARPETA_BASE.parent
else:
    CARPETA_BASE = Path(__file__).resolve().parent
    # Verificar si estamos en apps/app_suplos/, subir a raíz
    if CARPETA_BASE.name == "app_suplos" and CARPETA_BASE.parent.name == "apps":
        CARPETA_BASE = CARPETA_BASE.parent.parent

CARPETA = CARPETA_BASE / "apps" / "app_suplos"
NOMBRE_FIRMA = CARPETA_BASE / "assets" / "images" / "FIRMA RONALD.png"
```

**Razón:**
- Carpeta ahora en `apps/app_suplos/`
- Firma ahora en `assets/images/`

---

### 5. `apps/app_sidoc/leer_sidoc.py`

#### Detección de rutas (Línea ~24)

**ANTES:**
```python
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
    if BASE_DIR.name == "dist":
        BASE_DIR = BASE_DIR.parent
else:
    BASE_DIR = Path(__file__).resolve().parent

CARPETA = BASE_DIR / "SIDOC"  # ❌ No existe

def asegurar_carpeta_sidoc():
    ...
    origen = BASE_DIR / "SUPLOS" / "Formato comercial..."  # ❌ No existe
```

**DESPUÉS:**
```python
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
    if BASE_DIR.name == "dist":
        BASE_DIR = BASE_DIR.parent
else:
    BASE_DIR = Path(__file__).resolve().parent
    # Verificar si estamos en apps/app_sidoc/, subir a raíz
    if BASE_DIR.name == "app_sidoc" and BASE_DIR.parent.name == "apps":
        BASE_DIR = BASE_DIR.parent.parent

CARPETA = BASE_DIR / "apps" / "app_sidoc"

def asegurar_carpeta_sidoc():
    ...
    origen = BASE_DIR / "apps" / "app_suplos" / "Formato comercial..."
```

**Razón:**
- Carpeta ahora en `apps/app_sidoc/`
- Plantilla origen ahora en `apps/app_suplos/`

---

## 📊 Resumen de Cambios

| Archivo | Cambios | Impacto |
|---------|---------|---------|
| `src/interfaz_matriz.py` | Modo embebido + sys.path | 🔴 CRÍTICO |
| `src/actualizador_matriz.py` | BASE_DIR + rutas MODULOS | 🟡 IMPORTANTE |
| `EXIROS/leer_planos.py` | templates/ + detección | 🟡 IMPORTANTE |
| `apps/app_exiros/leer_planos.py` | APP_EXIROS + templates/ | 🟡 IMPORTANTE |
| `apps/app_suplos/leer_suplos.py` | apps/app_suplos + assets/ | 🟡 IMPORTANTE |
| `apps/app_sidoc/leer_sidoc.py` | apps/app_sidoc + origen | 🟡 IMPORTANTE |

---

## ✅ Verificación

### En Desarrollo (Python)
```bash
# Ejecutar desde raíz
python launcher.py
```

**Esperado:**
- ✅ Interfaz matriz abre
- ✅ Botón EXIROS funciona
- ✅ Botón SUPLOS funciona
- ✅ Botón SIDOC funciona

### En Producción (.exe)

**Paso 1: Generar nuevo ejecutable**
```bash
.\scripts\GENERAR EXE.bat
```

**Paso 2: Ejecutar**
```bash
.\Lector de planos.exe
```

**Esperado:**
- ✅ Interfaz matriz abre
- ✅ Botón EXIROS abre ventana EXIROS
- ✅ Botón SUPLOS abre ventana SUPLOS
- ✅ Botón SIDOC abre ventana SIDOC
- ✅ NO aparece error "Archivo no encontrado"

---

## 🔍 Cómo Funciona Ahora

### Modo Desarrollo
```
launcher.py
  └─> src/interfaz_matriz.py
        └─> Usuario hace clic en EXIROS
              └─> subprocess: python apps/app_exiros/interfaz_planos.py
                    └─> Se ejecuta en proceso separado ✅
```

### Modo Producción (.exe)
```
Lector de planos.exe
  └─> Contiene src/interfaz_matriz.py embebido
        └─> Usuario hace clic en EXIROS
              └─> subprocess: "Lector de planos.exe" --exiros
                    └─> main() detecta --exiros
                          └─> Agrega apps/app_exiros/ al sys.path
                                └─> from interfaz_planos import App
                                      └─> Se ejecuta embebido ✅
```

---

## 📝 Notas Importantes

### Excel de Control
✅ **NO afectado** - El Excel sigue funcionando porque:
- Se busca dinámicamente en la raíz con `glob("*.xlsx")`
- Ya corregimos `plantillas` → `templates` en detección de CARPETA

### Assets
✅ **Rutas actualizadas:**
- `multimedia/` → `assets/images/`
- `multimedia/logo*` → `assets/logos/`
- `multimedia/icono*` → `assets/icons/`

### Templates
✅ **Rutas actualizadas:**
- `plantillas/` → `templates/`

---

## 🚀 Próximos Pasos

1. **Probar en desarrollo:**
   ```bash
   python launcher.py
   ```

2. **Generar nuevo .exe:**
   ```bash
   .\scripts\GENERAR EXE.bat
   ```

3. **Probar .exe:**
   ```bash
   .\Lector de planos.exe
   ```

4. **Verificar cada módulo:**
   - [x] Interfaz Matriz abre
   - [ ] EXIROS funciona
   - [ ] SUPLOS funciona
   - [ ] SIDOC funciona
   - [ ] RIOPAILA funciona
   - [ ] MANUELITA funciona

---

## 🎯 Resultado Esperado

**TODAS las rutas ahora apuntan correctamente a la nueva estructura:**

```
exiros/
├── apps/              ← Todas las apps aquí
├── assets/            ← Recursos multimedia
├── config/            ← Configuraciones
├── src/               ← Código principal
├── templates/         ← Plantillas
└── launcher.py        ← Punto de entrada
```

**El ejecutable funcionará correctamente usando módulos embebidos.**

---

**Versión:** 1.8.1  
**Fecha:** 2024-12-01  
**Commits:** 
- `e4d911d` - fix: Rutas Excel EXIROS
- `86bf1fa` - fix: Corregir TODAS las rutas
