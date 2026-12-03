# 🔐 CONFIGURACIÓN DEL TOKEN DE GITHUB

## ¿Por Qué Necesito Esto?

El repositorio `comeragroparts-lgtm/matriz` es **PRIVADO**. Para que el actualizador automático funcione, necesita permiso para acceder a los archivos.

**Sin token**: ❌ Error 404 - No puede descargar actualizaciones  
**Con token**: ✅ Funciona perfectamente

---

## 📋 PASOS PARA CONFIGURAR (5 MINUTOS)

### Opción 1: Usar el Script Automático (MÁS FÁCIL)

1. **Ejecuta el configurador:**
   ```
   python configurar_token.py
   ```

2. **Se abrirá tu navegador** en GitHub
   - Si no estás logged in, inicia sesión

3. **Llena el formulario de GitHub:**
   - **Note**: AGROPARTS Actualizador (o el que quieras)
   - **Expiration**: Sin vencimiento (o 90 días si prefieres)
   - **Select scopes**: ☑️ Marca **repo** (Full control of private repositories)
   - Scroll hasta abajo y click **"Generate token"**

4. **COPIA EL TOKEN**
   - Aparece una vez, empieza con `ghp_`
   - **IMPORTANTE**: Cópialo ahora, no lo volverás a ver

5. **Pega el token en la consola**
   - El script te pedirá que lo pegues
   - Da ENTER

6. **¡Listo!**
   - El script guardará el token en `github_config.py`
   - Ahora el actualizador funcionará

---

### Opción 2: Configuración Manual

Si prefieres hacerlo manualmente:

1. **Genera el token:**
   - Ve a: https://github.com/settings/tokens
   - Click "Generate new token" → "Generate new token (classic)"
   - **Description**: AGROPARTS Actualizador
   - **Select scopes**: ☑️ repo
   - Click "Generate token"
   - COPIA el token (empieza con `ghp_`)

2. **Edita `github_config.py`:**
   ```python
   GITHUB_TOKEN = "ghp_tu_token_aqui_pegado"
   ```

3. **Guarda el archivo**

---

## 🧪 PROBAR QUE FUNCIONA

### Test Rápido (Consola):

```bash
python test_actualizador.py
```

**Deberías ver:**
```
Status: 200
Tamano: XXXX bytes
Version remota: 1.4.1
```

**Si ves 404**: El token no está configurado o es inválido

---

### Test Completo (Interfaz Gráfica):

1. **Abre `interfaz_matriz.py`**
2. **Click en "🔄 Actualizar Sistema"**
3. **Mira la consola**:
   
   ✅ **Con token configurado:**
   ```
   🔑 Token de GitHub configurado - Acceso habilitado
   📦 Módulo: Interfaz Matriz
      🌐 Intentando descargar: https://...
      🔑 Usando token de autenticación
      📡 Status Code: 200
      ✨ ACTUALIZACIÓN DISPONIBLE: v1.4.0 → v1.4.1
   ```

   ❌ **Sin token:**
   ```
   ⚠️  No se encontró github_config.py
   📡 Status Code: 404
   💡 Sugerencia: El repositorio puede ser privado
   ```

4. **Si hay actualización disponible**:
   - Selecciona módulos
   - Click "⬇ Actualizar Seleccionados"
   - Verás los archivos descargándose
   - Mensaje: "🏢 Interfaz Matriz: v1.4.0 → v1.4.1"

---

## 🔒 SEGURIDAD DEL TOKEN

### ✅ Buenas Prácticas:

- **NO** compartas el archivo `github_config.py`
- **NO** subas el token a git (ya está en `.gitignore`)
- **NO** compartas el token por chat/email
- Si lo expones accidentalmente:
  1. Ve a https://github.com/settings/tokens
  2. Click en el token
  3. Click "Delete" (Regenerate)
  4. Genera uno nuevo
  5. Actualiza `github_config.py`

### ¿Qué permisos tiene el token?

El scope `repo` permite:
- ✅ Leer código del repositorio privado
- ✅ Descargar archivos
- ❌ NO puede modificar código
- ❌ NO puede borrar el repo
- ❌ NO puede cambiar configuración

(Aunque técnicamente puede hacer push, el actualizador SOLO lee)

---

## 🐛 SOLUCIÓN DE PROBLEMAS

### Problema: "Status Code: 404"

**Causa**: Token no configurado o inválido

**Solución**:
```bash
python configurar_token.py
```

---

### Problema: "Status Code: 401"

**Causa**: Token expirado o revocado

**Solución**:
1. Genera un nuevo token en GitHub
2. Actualiza `github_config.py` con el nuevo token

---

### Problema: "No se encontró github_config.py"

**Causa**: El archivo no existe

**Solución**:
```bash
python configurar_token.py
```

O crea el archivo manualmente con el contenido del template

---

### Problema: El actualizador no detecta actualizaciones

**Verificar**:
1. ¿Hay realmente una versión nueva en GitHub?
2. ¿El token está configurado?
3. Mira la consola para ver los logs de debug

**Test**:
```bash
python test_actualizador.py
```

---

## 📊 ARQUITECTURA

```
interfaz_matriz.py
     │
     ├─→ Botón "🔄 Actualizar Sistema"
     │
     └─→ actualizador_matriz.py
            │
            ├─→ Importa github_config.py (tu token)
            │
            ├─→ Verifica versiones:
            │   • Local: lee version_matriz.json
            │   • Remota: GET con token a GitHub
            │
            ├─→ Si hay actualización:
            │   1. Descarga archivos (con token)
            │   2. Crea respaldo
            │   3. Aplica actualización
            │   4. Muestra resultado
            │
            └─→ Resultado: "v1.4.0 → v1.4.1"
```

---

## 📁 ARCHIVOS IMPORTANTES

```
c:\Users\gestion.ti\Desktop\exiros\exiros\
│
├── 🔐 github_config.py          ← Tu token (NO SUBIR A GIT)
├── 🤖 actualizador_matriz.py    ← Sistema de actualización
├── 🎯 configurar_token.py       ← Script de configuración
├── 🧪 test_actualizador.py      ← Script de pruebas
├── 📋 INSTRUCCIONES_TOKEN.md    ← Este archivo
│
├── 🏢 interfaz_matriz.py         ← Interfaz principal
└── 📦 version_matriz.json        ← Versión local
```

---

## ✅ CHECKLIST FINAL

Antes de cerrar este documento, verifica:

- [ ] Token generado en GitHub
- [ ] Token copiado
- [ ] Ejecutado `python configurar_token.py`
- [ ] Token pegado en el prompt
- [ ] Archivo `github_config.py` creado
- [ ] Probado con `python test_actualizador.py`
- [ ] Status Code: 200 ✅
- [ ] Probado desde interfaz matriz
- [ ] Actualización detectada y aplicada

---

## 💡 RESUMEN EN UNA LÍNEA

```bash
python configurar_token.py
# Genera token en GitHub → Pégalo → ¡Listo!
```

---

**Versión**: 1.2.0  
**Fecha**: 2024-12-01  
**Responsable**: Sistema AGROPARTS  
**Repositorio**: https://github.com/comeragroparts-lgtm/matriz (privado)
