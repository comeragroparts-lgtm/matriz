# 📊 Gestión del Excel de Control EXIROS

## 📄 Archivo: `Copia de EXIROS (005).xlsx`

### 🎯 Propósito

Este archivo Excel contiene el control de todas las licitaciones de EXIROS procesadas. Es el archivo maestro que se actualiza automáticamente cada vez que se genera una solicitud.

---

## 📍 Ubicación

```
exiros/
└── Copia de EXIROS (005).xlsx    ← RAÍZ del proyecto
```

**IMPORTANTE:** El Excel debe estar en la **raíz del proyecto**, NO dentro de carpetas.

---

## 🔍 Cómo Funciona la Detección

### Búsqueda Automática

El sistema `EXIROS/leer_planos.py` busca automáticamente el Excel usando:

```python
def buscar_excel():
    candidatos = [p for p in CARPETA.glob("*.xlsx")
                  if not p.name.startswith("~$") 
                  and "Control actual Exiros" in workbook.sheetnames]
```

**Criterios de búsqueda:**
1. Busca en la **raíz del proyecto** (variable `CARPETA`)
2. Encuentra **cualquier archivo .xlsx**
3. Verifica que tenga la hoja **"Control actual Exiros"**
4. Debe haber **uno y solo uno** que cumpla las condiciones

### Detección de CARPETA

El código detecta automáticamente la carpeta raíz:

```python
CARPETA = Path(sys.executable if frozen else __file__).resolve().parent

# Si está en EXIROS/ o app_exiros/, sube a la raíz
if CARPETA.name.upper() in ["EXIROS", "APP_EXIROS"]:
    if (CARPETA.parent / "templates").exists():
        CARPETA = CARPETA.parent  # o CARPETA.parent.parent
```

**Resultado:**
- En desarrollo: `c:\Users\...\exiros\exiros\`
- En producción (.exe): Donde esté el .exe

---

## ✅ Validación

### ¿El Excel será encontrado?

✅ **SÍ**, porque:
1. Está en la raíz: `c:\Users\gestion.ti\Desktop\exiros\exiros\`
2. Tiene la hoja requerida: `"Control actual Exiros"`
3. Es el único .xlsx en la raíz con esa hoja
4. El código actualizado busca en `CARPETA` (raíz)

### ¿Qué pasa si cambio el nombre?

El sistema seguirá funcionando siempre que:
- ✅ Esté en la raíz
- ✅ Sea el **único .xlsx** con la hoja `"Control actual Exiros"`
- ✅ No empiece con `~$` (archivos temporales de Excel)

**Ejemplos que funcionan:**
- `Copia de EXIROS (005).xlsx` ← Actual
- `Control EXIROS.xlsx`
- `EXIROS Master.xlsx`
- `cualquier_nombre.xlsx`

---

## 🚫 Git Ignore

### El Excel NO se sube a GitHub

En `.gitignore` está configurado:

```gitignore
# Excel con datos reales
*.xlsx
*.xls
```

**Esto significa:**
- ✅ El Excel es **local** de cada usuario
- ✅ NO se sube a GitHub (protege datos confidenciales)
- ✅ Las actualizaciones del sistema NO afectarán tu Excel
- ✅ Cada instalación mantiene su propio Excel

### Respaldos Automáticos

Cada vez que se actualiza el Excel, se crea un respaldo en:

```
apps/app_exiros/respaldos/
└── Copia de EXIROS (005) - respaldo YYYYMMDD-HHMMSS.xlsx
```

---

## 🔧 Uso Manual

### Especificar Excel Personalizado

```bash
python EXIROS/leer_planos.py --excel "otro_excel.xlsx"
```

### Cambiar Excel desde la Interfaz

En la interfaz gráfica:
1. Botón **"Cambiar Excel"**
2. Seleccionar archivo
3. Se usará ese Excel específico

---

## ⚠️ Problemas Comunes

### Error: "Debe haber un solo Excel con la hoja..."

**Causas:**
1. **Ningún Excel encontrado**
   - Verifica que el Excel esté en la raíz
   - Verifica que tenga la hoja "Control actual Exiros"

2. **Múltiples Excel encontrados**
   - Mueve los Excel adicionales a otra carpeta
   - O usa `--excel` para especificar cuál usar

### Error: "No se encuentra el Excel"

**Solución:**
1. Verifica que esté en la **raíz** del proyecto
2. No debe estar en `apps/`, `EXIROS/`, u otra subcarpeta
3. El nombre puede ser cualquiera (no importa)

---

## 📋 Hoja Requerida

El Excel DEBE tener una hoja llamada exactamente:

```
"Control actual Exiros"
```

Esta hoja es la **plantilla** que se copia para cada nueva licitación.

---

## 🔄 Actualización del Sistema

### ¿Qué pasa cuando actualizo el sistema?

✅ **Tu Excel NO se toca**

Porque:
1. Está en `.gitignore` → No se descarga de GitHub
2. Es archivo local → Permanece en tu máquina
3. Los respaldos están en `apps/app_exiros/respaldos/` → También locales

### ¿Qué SÍ se actualiza?

Los archivos del sistema:
- `src/interfaz_matriz.py`
- `EXIROS/leer_planos.py`
- `EXIROS/interfaz_planos.py`
- Otros `.py` del proyecto

**Tu Excel y tus solicitudes quedan intactos** ✅

---

## 🎯 Resumen

| Aspecto | Estado |
|---------|--------|
| **Ubicación** | ✅ Raíz del proyecto |
| **Detección** | ✅ Automática (busca cualquier .xlsx con hoja correcta) |
| **Git** | ✅ Ignorado (NO se sube) |
| **Actualizaciones** | ✅ NO afectan el Excel local |
| **Respaldos** | ✅ Automáticos en cada actualización |
| **Nombre** | ✅ Puede ser cualquiera |

---

## ✅ Validación Final

### Archivo Actual:
```
📄 c:\Users\gestion.ti\Desktop\exiros\exiros\Copia de EXIROS (005).xlsx
```

### Será encontrado:
✅ **SÍ**

### Razones:
1. ✅ Está en la raíz del proyecto
2. ✅ Es .xlsx
3. ✅ Tiene la hoja "Control actual Exiros"
4. ✅ El código actualizado busca correctamente en CARPETA (raíz)
5. ✅ Rutas actualizadas: `plantillas` → `templates`

### Git Ignore:
✅ **Correcto** - No se subirá a GitHub

### Actualizaciones:
✅ **Seguro** - Tu Excel permanecerá local

---

**¡Todo está configurado correctamente!** 🎉

El Excel será encontrado y funcionará perfectamente en la nueva estructura profesional.

---

**Versión:** 1.8.0  
**Última actualización:** 2024-12-01
