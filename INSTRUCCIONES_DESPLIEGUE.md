# Instrucciones de Despliegue - Sistema EXIROS v1.9.11

## 🎯 Problema Resuelto

En versiones anteriores, cuando el sistema se copiaba a otro PC, **no cargaba automáticamente el Excel/Plantillas por defecto**, mostrando solo "Estándar configurado" sin ruta real. Esto impedía generar formatos hasta configurar manualmente.

## ✅ Solución Implementada

### 1. **Carga automática al inicio**
Ahora las 3 aplicaciones buscan y cargan automáticamente sus archivos de trabajo:

- **EXIROS**: Busca `Copia de EXIROS (control).xlsx`
- **SUPLOS**: Busca `Formato comercial.docx`
- **SIDOC**: Busca `Plantilla SIDOC.docx`

Si no existen, **se copian automáticamente** desde la carpeta `templates/`.

### 2. **Botón "Configurar Excel" agregado**
En EXIROS se agregó un nuevo botón `"Configurar Excel..."` que permite:
- Seleccionar manualmente un Excel diferente
- Cambiar la ruta si el automático falla
- Ver qué Excel está actualmente configurado

### 3. **Mensajes de advertencia claros**
Si no se encuentra el archivo de trabajo, se muestra:
```
⚠️ Excel no encontrado - Configurar manualmente
⚠️ Plantilla no encontrada - Configurar
```

---

## 📦 Pasos para Despliegue en Otro PC

### Opción A: Usando el Instalador (RECOMENDADO)

1. **Compilar el instalador** (en este PC):
   ```bash
   # Abrir: installer/setup.iss en Inno Setup Compiler
   # Presionar F9 o hacer clic en "Compile"
   ```

2. **Ejecutar instalador en el PC destino**:
   - Ubicación: `installer\output\Sistema_Matriz_AGROPARTS_v1.9.11_Setup.exe`
   - El instalador copia automáticamente:
     - Ejecutable y dependencias (`dist\Lector de planos\`)
     - Plantillas (`templates\*.xlsx`, `templates\*.docx`)
     - Recursos de ayuda (`assets\images\instructivo*\`)
   - Crea accesos directos en Escritorio y Menú Inicio

3. **Verificar funcionamiento**:
   - Abrir "Sistema Matriz AGROPARTS" desde el acceso directo
   - Verificar que muestre ruta del Excel/Plantilla en la barra superior
   - Si aparece advertencia, usar botón "Configurar Excel..."

### Opción B: Copia Manual

1. **Copiar carpeta completa** a PC destino:
   ```
   exiros/
   ├── dist/Lector de planos/
   │   ├── Lector de planos.exe
   │   └── _internal/
   ├── templates/
   │   ├── Plantilla EXIROS.xlsx
   │   ├── Plantilla SUPLOS.docx
   │   ├── Plantilla SIDOC.docx
   │   └── ...
   └── assets/images/instructivo*/
   ```

2. **Primera ejecución**:
   - Ejecutar `dist\Lector de planos\Lector de planos.exe`
   - Sistema creará automáticamente:
     - `Copia de EXIROS (control).xlsx` (desde templates)
     - `Formato comercial.docx` (desde templates)
     - `Plantilla SIDOC.docx` (desde templates)

3. **Verificar plantillas**:
   - EXIROS → Debe mostrar: `Copia de EXIROS (control).xlsx (estándar)`
   - SUPLOS → Debe mostrar ruta de `Formato comercial.docx`
   - SIDOC → Debe mostrar ruta de `Plantilla SIDOC.docx`

---

## 🔧 Solución de Problemas

### Problema: "⚠️ Excel no encontrado"

**Causas posibles:**
1. No existe la carpeta `templates/`
2. No existe `templates/Plantilla EXIROS.xlsx`
3. Permisos de escritura insuficientes

**Soluciones:**
1. Verificar que existe `templates/Plantilla EXIROS.xlsx`
2. Usar botón **"Configurar Excel..."** para seleccionar manualmente
3. Copiar manualmente desde otro PC que funcione

### Problema: "No se activa el botón Generar formato"

**Causa:** No hay Excel/Plantilla configurado

**Solución:**
1. Verificar barra superior (debe mostrar ruta del archivo)
2. Si muestra advertencia, hacer clic en **"Configurar Excel..."**
3. Seleccionar el archivo correcto:
   - EXIROS: `Copia de EXIROS (control).xlsx`
   - SUPLOS: `Formato comercial.docx`
   - SIDOC: `Plantilla SIDOC.docx`

### Problema: Botón "Actualizar Excel" deshabilitado

**Causa:** Falta cargar planos/datos primero

**Pasos:**
1. Cargar plano (Word) o pegar texto
2. Verificar que aparezcan datos en la tabla
3. El botón se habilitará automáticamente

---

## 📋 Checklist de Despliegue

Antes de entregar el sistema al usuario:

- [ ] Generar ejecutable con `scripts\GENERAR EXE.bat`
- [ ] Compilar instalador con Inno Setup (F9)
- [ ] Probar instalador en PC limpio (virtual o real)
- [ ] Verificar que EXIROS abra y muestre Excel por defecto
- [ ] Verificar que SUPLOS abra y muestre Plantilla por defecto
- [ ] Verificar que SIDOC abra y muestre Plantilla por defecto
- [ ] Probar generar un formato en cada aplicación
- [ ] Verificar sistema de ayuda con botón "? Modo Ayuda"
- [ ] Documentar cualquier configuración especial del cliente

---

## 📝 Notas Técnicas

### Lógica de Búsqueda Automática

**EXIROS (`buscar_excel()`):**
```python
# 1. Busca: Copia de EXIROS (control).xlsx
# 2. Si no existe, copia desde: templates/Plantilla EXIROS.xlsx
# 3. Si falla, muestra advertencia
```

**SUPLOS (`_buscar_plantilla()`):**
```python
# 1. Busca: Formato comercial.docx
# 2. Si no existe, copia desde: templates/Plantilla SUPLOS.docx
# 3. Si falla, muestra advertencia
```

**SIDOC (`_buscar_plantilla()`):**
```python
# 1. Busca: Plantilla SIDOC.docx
# 2. Si no existe, copia desde: templates/Plantilla SIDOC.docx
# 3. Si falla, muestra advertencia
```

### Archivos Críticos para Funcionamiento

```
templates/
├── Plantilla EXIROS.xlsx    ← Obligatorio para EXIROS
├── Plantilla SUPLOS.docx    ← Obligatorio para SUPLOS
└── Plantilla SIDOC.docx     ← Obligatorio para SIDOC
```

**Importante:** Estos archivos DEBEN estar en la carpeta `templates/` para que el sistema funcione en un PC nuevo.

---

## 🚀 Mejoras en v1.9.11

1. ✅ Carga automática de Excel/Plantillas al iniciar
2. ✅ Botón "Configurar Excel..." para selección manual
3. ✅ Mensajes de advertencia claros cuando faltan archivos
4. ✅ Sistema de ayuda integrado en SUPLOS
5. ✅ Pantallas de carga eliminadas (apertura más rápida)
6. ✅ Tamaño mínimo de ventana Manuelita ajustado
7. ✅ Correcciones en SIDOC (uso de Plantilla SIDOC correcta)

---

## 📞 Soporte

Si encuentras problemas durante el despliegue:

1. Revisar logs en: `apps/app_[nombre]/logs/interfaz.log`
2. Verificar que existan todos los archivos en `templates/`
3. Probar configuración manual con botón "Configurar Excel..."
4. Contactar a Gestión TI para soporte adicional

---

**Versión:** 1.9.11  
**Fecha:** Diciembre 2026  
**Responsable:** Gestión TI - AGROPARTS
