# 📖 INSTRUCCIONES DE USO - DESCARGA RIOPAILA

## 🚀 INICIO RÁPIDO

### Opción 1: Usar el Ejecutable (Recomendado)

1. **Navegar a la carpeta del ejecutable:**
   ```
   dist/DescargaRiopaila/
   ```

2. **Hacer doble clic en:**
   ```
   DescargaRiopaila.exe
   ```

3. **¡Listo!** La aplicación se abrirá sin necesidad de consola o Python.

### Opción 2: Ejecutar desde código fuente

1. **Abrir terminal en la carpeta del proyecto**

2. **Ejecutar:**
   ```bash
   python main.py
   ```

---

## 📋 REQUISITOS PREVIOS

### Para el Ejecutable:
- ✅ Windows 10 o superior
- ✅ Google Chrome instalado
- ✅ ChromeDriver compatible (se descarga automáticamente con Selenium)

### Para Desarrollo:
- ✅ Python 3.8 o superior
- ✅ Todas las dependencias en `requirements.txt`

---

## 🔐 CONFIGURACIÓN INICIAL

### 1. Credenciales de Riopaila
En la sección **"CREDENCIALES RIOPAILA"** (columna izquierda):
- **Usuario:** Tu usuario de acceso a Riopaila
- **Contraseña:** Tu contraseña de Riopaila

### 2. Credenciales de SIESA CRM
En la sección **"CREDENCIALES SIESA CRM"** (columna derecha):
- **Usuario:** Tu usuario de SIESA CRM
- **Contraseña:** Tu contraseña de SIESA CRM
- **Secret ID:** ID secreto de la API
- **API key:** Clave de la API

---

## 📥 CÓMO EXPORTAR PROCESOS

### Método 1: Procesos Específicos

1. **Ingresar números de proceso** en los campos numerados (1, 2, 3...)
   - Ejemplo: `PN-2024-001`, `PN-2024-002`

2. **Agregar más campos** si es necesario:
   - Clic en **"+ Agregar fila"**

3. **Clic en "📥 Exportar a Excel"**

4. **Esperar** a que se complete la descarga

5. **El archivo se abrirá automáticamente** desde la carpeta `descargas/`

### Método 2: Todos los Procesos

1. **Marcar la casilla:**
   ```
   ☑ Exportar todos los procesos disponibles
   ```

2. **Clic en "📥 Exportar a Excel"**

3. **Esperar** (puede tomar varios minutos dependiendo de la cantidad)

---

## 🔗 CREAR OPORTUNIDAD EN CRM

### Pasos:

1. **Primero exportar procesos** (ver sección anterior)

2. **Esperar** a que se complete la exportación

3. **El botón "🔗 Crear oportunidad en CRM" se habilitará**

4. **Clic en el botón**

5. **Se abrirá Chrome** y verás el proceso automático:
   - Login en SIESA CRM
   - Creación de la oportunidad
   - Llenado de campos
   - Adjunto del archivo Excel

6. **Verificar** la oportunidad creada en el CRM

---

## 📁 HISTORIAL DE DESCARGAS

### Funciones:

- **Ver descargas anteriores** con fecha, tamaño y número de procesos
- **Abrir archivos** directamente haciendo clic en "Abrir"
- **Eliminar registros** con el botón 🗑️

---

## 🛠️ SOLUCIÓN DE PROBLEMAS

### ❌ "Error de credenciales"
**Solución:** Verificar usuario y contraseña de Riopaila

### ❌ "No se encontró Chrome"
**Solución:** Instalar Google Chrome desde https://www.google.com/chrome/

### ❌ "Error de conexión"
**Solución:** Verificar conexión a internet

### ❌ "Proceso no encontrado"
**Solución:** 
- Verificar que el número de proceso sea correcto
- Asegurarse de que el proceso esté activo en Riopaila

### ❌ "Error en CRM"
**Solución:**
- Verificar credenciales de SIESA CRM
- Verificar que tengas permisos para crear oportunidades

---

## 📂 ESTRUCTURA DE ARCHIVOS

```
DescargaRiopaila/
├── DescargaRiopaila.exe    ← EJECUTAR ESTE ARCHIVO
├── descargas/               ← Archivos Excel descargados
│   └── Procesos_Proveedor.xlsx
├── assets/                  ← Logos e iconos
├── _internal/               ← Archivos del sistema (no tocar)
└── ...
```

---

## 💡 CONSEJOS Y TRUCOS

### ✅ Mejores Prácticas:

1. **Cerrar Chrome** antes de usar la aplicación
2. **Mantener credenciales actualizadas**
3. **Revisar el historial** antes de descargar duplicados
4. **Esperar** a que termine cada proceso antes de iniciar otro

### ⚡ Atajos:

- **Placeholder automático:** Los campos muestran "Número de proceso" como guía
- **Limpiar todo:** Botón para borrar todos los campos rápidamente
- **Quitar última:** Eliminar el último campo agregado

---

## 📞 SOPORTE

Para problemas técnicos o nuevas funcionalidades:
- **Contactar:** Equipo de desarrollo AGROPARTS
- **Email:** [Agregar email de soporte]
- **Documentación:** Ver `README.md` para más detalles técnicos

---

## 📝 NOTAS IMPORTANTES

⚠️ **IMPORTANTE:**
- No cerrar la aplicación mientras se está procesando
- No cerrar Chrome durante la integración con CRM
- Los archivos se guardan en `descargas/` dentro de la carpeta del programa
- La base de datos de historial está en `descargas/historial_descargas.db`

---

## 🎯 VERSIÓN

**Versión actual:** 1.0.0  
**Última actualización:** 2025  
**Desarrollado por:** AGROPARTS

---

© 2025 AGROPARTS - Todos los derechos reservados
