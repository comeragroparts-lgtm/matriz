# 📄 Configuración de Plantilla de Word - EXIROS

## 🎯 ¿Para qué sirve?

La plantilla de Word define el formato y estructura de las solicitudes que se generan automáticamente cuando actualizas el Excel. Ahora puedes personalizarla fácilmente desde la interfaz.

## 📍 Ubicación en la Interfaz

Al abrir la aplicación de EXIROS, verás **DOS barras de configuración** en la parte superior:

### 🔵 Barra Azul - Excel de Control
```
Excel de control    Estándar configurado
[Configurar Excel...] [Abrir Excel]
```

### 🟢 Barra Verde - Plantilla de Word (NUEVA)
```
Plantilla Word    Plantilla solicitud.docx
[Configurar Plantilla Word...] [Abrir Plantilla]
```

## 🚀 Cómo Usar

### 1️⃣ Cambiar la Plantilla

1. Click en **"Configurar Plantilla Word..."**
2. Navega a la carpeta `templates/`
3. Selecciona tu plantilla personalizada (`.docx`)
4. Click en **"Abrir"**
5. ✅ Verás un mensaje: "Plantilla configurada"

### 2️⃣ Ver/Editar la Plantilla Actual

1. Click en **"Abrir Plantilla"**
2. Se abrirá el archivo Word en Microsoft Word
3. Puedes revisar o modificar el formato
4. **Importante**: Guarda los cambios en el mismo archivo

### 3️⃣ Usar la Plantilla

Una vez configurada, la plantilla se usa automáticamente cuando:
- Cargas planos de EXIROS
- Click en **"Actualizar Excel"**
- Se genera el Word de solicitud

## 📋 Requisitos de la Plantilla

Tu plantilla de Word debe contener:

✅ **Texto con marcadores de posición**:
- `{{nombre_proceso}}` - Nombre de la licitación
- `{{numero_proceso}}` - Número de solicitud
- `{{cliente}}` - Nombre del cliente
- `{{comprador}}` - Nombre del comprador
- `{{fecha_cierre}}` - Fecha límite
- `{{hora_cierre}}` - Hora límite

✅ **Espacio para imágenes** (opcional)
- Las capturas de pantalla se agregan automáticamente

✅ **Formato profesional**
- Logo de la empresa
- Encabezados y pies de página
- Estilos consistentes

## 📁 Ubicación de Plantillas

```
exiros/
├── templates/
│   ├── Plantilla solicitud.docx    ← Plantilla estándar
│   ├── Plantilla EXIROS.xlsx
│   └── correos_compradores.json
```

## 🔧 Crear una Plantilla Personalizada

1. **Duplica la plantilla estándar**
   ```
   Copia: Plantilla solicitud.docx
   Nombre: Mi Plantilla Personalizada.docx
   ```

2. **Edita en Word**
   - Cambia colores, fuentes, logos
   - Mantén los marcadores `{{variable}}`
   - Ajusta márgenes y espacios

3. **Guarda en templates/**

4. **Configúrala en EXIROS**
   - Click "Configurar Plantilla Word..."
   - Selecciona tu archivo
   - ✅ Listo

## ⚠️ Solución de Problemas

### ❌ "Plantilla no encontrada - Configurar"

**Causa**: No existe `templates/Plantilla solicitud.docx`

**Solución**:
1. Verifica que el archivo existe
2. Click en "Configurar Plantilla Word..."
3. Selecciona manualmente la plantilla

### ❌ "No se pudo abrir el archivo como plantilla"

**Causa**: El archivo está corrupto o no es un Word válido

**Solución**:
1. Abre el archivo directamente en Word
2. Verifica que se abra sin errores
3. Guárdalo nuevamente
4. Intenta configurarlo otra vez

### ❌ El Word generado no tiene el formato

**Causa**: Los marcadores de posición fueron eliminados

**Solución**:
1. Restaura la plantilla desde respaldos
2. O vuelve a agregar los marcadores:
   ```
   {{nombre_proceso}}
   {{numero_proceso}}
   {{cliente}}
   {{comprador}}
   {{fecha_cierre}}
   {{hora_cierre}}
   ```

## 💡 Tips

✅ **Respaldo**: Siempre ten una copia de la plantilla original

✅ **Prueba**: Genera una solicitud de prueba después de cambiar la plantilla

✅ **Consistencia**: Usa la misma plantilla para todas las solicitudes

✅ **Versionado**: Nombra las plantillas con fecha: `Plantilla 2024-12.docx`

## 📞 Soporte

Si tienes problemas:
1. Verifica los logs en `logs/interfaz.log`
2. Consulta con Gestión TI
3. Restaura la plantilla estándar desde el repositorio

---

**Versión**: 1.0  
**Fecha**: 2024-12-30  
**Autor**: Sistema AGROPARTS
