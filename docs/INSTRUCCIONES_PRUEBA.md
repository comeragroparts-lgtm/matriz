# 🚀 INSTRUCCIONES DE PRUEBA - v1.8.1

## ✅ Estado Actual

**Versión:** 1.8.1  
**Fecha:** 2024-12-01  
**Estado:** ✅ TODAS LAS RUTAS CORREGIDAS

---

## 📋 Rutas Corregidas

### ✅ EXIROS
- Script: `apps/app_exiros/interfaz_planos.py`
- Carpeta salida: `apps/app_exiros/solicitudes/`
- Rutas actualizadas: `templates/`, `assets/`

### ✅ SUPLOS
- Script: `apps/app_suplos/interfaz_suplos.py`
- Carpeta salida: `apps/app_suplos/formatos/`
- Rutas actualizadas: `assets/images/FIRMA RONALD.png`

### ✅ SIDOC
- Script: `apps/app_sidoc/interfaz_sidoc.py`
- Carpeta salida: `apps/app_sidoc/formatos/`
- Plantilla origen: `apps/app_suplos/`

### ✅ RIOPAILA
- Script: `apps/app_riopaila/main.py`
- Carpeta salida: `apps/app_riopaila/descargas/`

### ✅ MANUELITA
- Script: `apps/app_manuelita/interfaz_manuelita_azul_blanco.py`
- Carpeta salida: `apps/app_manuelita/descargas/`

---

## 🧪 Pruebas a Realizar

### 1. Prueba en Desarrollo

**Ejecutar:**
```bash
python launcher.py
```

**Verificar:**
- [ ] Interfaz matriz abre correctamente
- [ ] NO hay errores en consola
- [ ] Splash screen aparece y desaparece

**Probar cada botón:**
- [ ] **EXIROS** - Abre ventana EXIROS
- [ ] **SUPLOS** - Abre ventana SUPLOS
- [ ] **SIDOC** - Abre ventana SIDOC
- [ ] **RIOPAILA** - Abre ventana RIOPAILA
- [ ] **MANUELITA** - Abre ventana MANUELITA

**Probar botones de carpetas:**
- [ ] "Abrir Carpeta Solicitudes" (EXIROS)
- [ ] "Abrir Carpeta Formatos" (SUPLOS)
- [ ] "Abrir Carpeta Formatos" (SIDOC)
- [ ] "Abrir Carpeta Descargas" (RIOPAILA)
- [ ] "Abrir Carpeta Descargas" (MANUELITA)

---

### 2. Prueba del Excel de Control (EXIROS)

**Verificar:**
- [ ] Excel "Copia de EXIROS (005).xlsx" está en la raíz
- [ ] EXIROS lo encuentra automáticamente
- [ ] NO aparece error "No se encontró Excel"

**Ubicación esperada:**
```
c:\Users\gestion.ti\Desktop\exiros\exiros\Copia de EXIROS (005).xlsx
```

---

### 3. Generar Nuevo Ejecutable

**Paso 1: Generar .exe**
```bash
.\scripts\GENERAR EXE.bat
```

**Verificar durante generación:**
- [ ] NO hay errores de compilación
- [ ] PyInstaller encuentra todos los módulos
- [ ] Se genera `dist\Lector de planos.exe`
- [ ] Se copia a raíz `Lector de planos.exe`

**Paso 2: Ejecutar .exe**
```bash
.\Lector de planos.exe
```

**Verificar:**
- [ ] Interfaz matriz abre correctamente
- [ ] NO aparece error "Archivo no encontrado"
- [ ] Todos los botones funcionan

---

### 4. Prueba Completa de un Módulo

**Ejemplo con EXIROS:**

1. [ ] Abrir EXIROS desde interfaz matriz
2. [ ] Pegar texto de plano o seleccionar Word
3. [ ] Generar solicitud
4. [ ] Verificar que se crea en `apps/app_exiros/solicitudes/`
5. [ ] Verificar que actualiza el Excel en raíz
6. [ ] Verificar que crea respaldo en `apps/app_exiros/respaldos/`
7. [ ] Verificar que crea reporte en `apps/app_exiros/reportes/`

---

## ⚠️ Problemas Conocidos (Resueltos)

### ❌ Error Anterior
```
No se encontró el archivo del generador:
C:\Users\gestion.ti\Desktop\exiros\exiros\dist\EXIROS\interfaz_planos.py
```

### ✅ Solución Aplicada
- El .exe ahora usa módulos embebidos (flags `--exiros`, etc.)
- No busca archivos `.py` externos
- Las rutas son dinámicas basadas en CARPETA

---

## 📊 Checklist Final

### Código
- [x] Todas las rutas actualizadas
- [x] `plantillas/` → `templates/`
- [x] `multimedia/` → `assets/`
- [x] Rutas hardcodeadas eliminadas
- [x] BASE_DIR corregido en actualizador

### Desarrollo
- [ ] `python launcher.py` funciona
- [ ] Todos los módulos abren
- [ ] Excel de control encontrado
- [ ] Carpetas de salida funcionan

### Producción
- [ ] `.exe` se genera sin errores
- [ ] `.exe` ejecuta correctamente
- [ ] Módulos embebidos funcionan
- [ ] No hay errores de rutas

---

## 🐛 Si Encuentras Problemas

### Error: "No se encontró el archivo"
**Revisar:**
1. ¿El archivo existe en la ruta indicada?
2. ¿La ruta es relativa a CARPETA?
3. ¿CARPETA apunta a la raíz correcta?

### Error: "No se puede importar módulo"
**Revisar:**
1. ¿El módulo está en `apps/app_*/`?
2. ¿Se agregó al `sys.path` en `main()`?
3. ¿El archivo se llama igual que el import?

### Error: "Excel no encontrado"
**Revisar:**
1. ¿El Excel está en la raíz del proyecto?
2. ¿Tiene la hoja "Control actual Exiros"?
3. ¿No hay otros .xlsx en la raíz?

---

## 📝 Reportar Resultados

Después de probar, reporta:

✅ **Si todo funciona:**
```
✅ Desarrollo: OK
✅ Ejecutable: OK
✅ EXIROS: OK
✅ SUPLOS: OK
✅ SIDOC: OK
✅ RIOPAILA: OK
✅ MANUELITA: OK
```

❌ **Si hay errores:**
```
Módulo: [EXIROS/SUPLOS/etc]
Error: [mensaje de error completo]
Acción: [qué estabas haciendo]
```

---

## 🎯 Resultado Esperado

Al finalizar todas las pruebas:

✅ **Interfaz Matriz**
- Abre sin errores
- Todos los botones funcionan
- Carpetas se abren correctamente

✅ **Módulos**
- Cada uno abre en ventana independiente
- Procesan archivos correctamente
- Guardan en carpetas correctas

✅ **Ejecutable**
- Se genera sin errores
- Funciona igual que desarrollo
- No busca archivos externos

---

**¡Listo para probar!** 🚀

---

**Versión:** 1.8.1  
**Última actualización:** 2024-12-01  
**Commits aplicados:** 4 (e4d911d, 86bf1fa, de626e1, f34b109)
