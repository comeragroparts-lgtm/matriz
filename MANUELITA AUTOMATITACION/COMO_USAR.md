# 📖 CÓMO USAR EL EXTRACTOR

## 🚀 FORMAS DE USO

### Opción 1: Acceso Directo (Más Fácil)
1. **Doble clic** en `INICIAR_SIMPLE.bat`
2. **Seleccionar opción**:
   - `1` = Interfaz gráfica (recomendado)
   - `2` = Modo consola
   - `3` = Ejecución directa

### Opción 2: Interfaz Gráfica Simple
```bash
python interfaz_simple.py
```
- ✅ Fácil de usar
- ✅ Botones intuitivos
- ✅ Progreso visible
- ✅ Logs en tiempo real

### Opción 3: Modo Consola
```bash
python extraer_consola.py
```
- ✅ Para usuarios avanzados
- ✅ Configuración paso a paso
- ✅ Sin interfaz gráfica

### Opción 4: Ejecución Directa
```bash
python extractor_deepseek_api.py
```
- ✅ Automático sin preguntas
- ✅ Usa configuración por defecto

## ⚙️ CONFIGURACIÓN

### Opciones Disponibles:
- 📥 **Descargar Excel del portal**: Obtiene el archivo actualizado
- 🤖 **Usar DeepSeek API**: Análisis con inteligencia artificial
- 🔢 **Limitar procesos**: Restringe la cantidad a procesar

### Configuración por Defecto:
- Descargar Excel: ✅ Sí
- Usar DeepSeek: ✅ Sí
- Límite de procesos: Sin límite

## 📊 RESULTADOS

### Archivos Generados:
- `resultado_deepseek_YYYYMMDD_HHMMSS.xlsx` - Resultados principales
- `reporte_extraccion_YYYYMMDD_HHMMSS.html` - Reporte web (opcional)

### Datos Extraídos:
- ✅ Número de proceso
- ✅ Cantidad (sin placeholders incorrectos)
- ✅ Código de producto
- ✅ Descripción corta (del Excel original)
- ✅ Descripción larga (específica del producto)
- ✅ Fecha de entrega
- ✅ Lugar de entrega
- ✅ Unidad de medida

## 🛠️ SOLUCIÓN DE PROBLEMAS

### Si no funciona la interfaz gráfica:
1. Use `INICIAR_SIMPLE.bat` y seleccione opción 2 (consola)
2. O ejecute directamente: `python extraer_consola.py`

### Si hay errores de dependencias:
```bash
python -m pip install pandas openpyxl selenium requests
```

### Si no encuentra Chrome:
1. Instale Google Chrome
2. Reinicie el extractor

### Si falla la descarga del Excel:
- El sistema usará el último archivo descargado
- Es normal que algunos procesos no estén disponibles

## 📁 ARCHIVOS IMPORTANTES

- `interfaz_simple.py` - Interfaz gráfica funcional
- `extraer_consola.py` - Modo consola interactivo
- `extractor_deepseek_api.py` - Motor principal
- `INICIAR_SIMPLE.bat` - Acceso directo fácil
- `configuracion.json` - Configuración del sistema

## 🎯 RECOMENDACIONES

### Para usuarios no técnicos:
- Use `INICIAR_SIMPLE.bat` → Opción 1 (Interfaz gráfica)

### Para usuarios avanzados:
- Use `extraer_consola.py` para control total

### Para automatización:
- Use `python extractor_deepseek_api.py` directamente

## 📞 SOPORTE

Si tiene problemas:
1. Revise los logs que muestra el sistema
2. Verifique que tenga Python 3.8+ instalado
3. Asegúrese de tener conexión a internet
4. Compruebe que Chrome esté instalado

---

**🏭 Manuelita Automatitación - Sistema Automatizado**
