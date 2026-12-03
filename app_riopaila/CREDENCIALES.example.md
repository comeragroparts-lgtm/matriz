# CREDENCIALES Y CONFIGURACIÓN - EJEMPLO

# ⚠️  IMPORTANTE: Este es solo un archivo de ejemplo
# ⚠️  Copia este archivo como CREDENCIALES.md y llena tus datos reales

## RIOPAILA (Portal Avanti-Lean)

| Campo       | Valor                                                      |
| ----------- | ---------------------------------------------------------- |
| Usuario     | TU_USUARIO@agroparts.co                                    |
| Contraseña | TU_CONTRASEÑA                                              |
| URL Login   | https://rioaliados.avanti-lean.com/usuario/proveedor/login |
| Base URL    | https://rioaliados.avanti-lean.com                         |

---

## SIESA CRM (agroparts.siesacrm.com)

| Campo       | Valor                                                        |
| ----------- | ------------------------------------------------------------ |
| Usuario     | TU_USUARIO_CRM                                               |
| Contraseña | TU_CONTRASEÑA_CRM                                            |
| URL Login   | https://agroparts.siesacrm.com/login/?next=/home/            |
| URL Crear   | https://agroparts.siesacrm.com/opportunities/create/?bc=true |

### API SIESA — Datos de integración

| Campo        | Valor                              |
| ------------ | ---------------------------------- |
| Secret ID    | TU_SECRET_ID                       |
| API Key      | TU_API_KEY                         |
| Endpoint API | URL_DEL_API (si aplica)            |
| Environment  | PRODUCTION / DEVELOPMENT           |

**Equivalencia con OAuth2:**

- **Secret ID** = Client ID (identificador público de la aplicación)
- **API Key** = Client Secret (clave privada de la aplicación)

> Estos valores se ingresan en los campos **Secret ID** y **API Key** de la interfaz
> al abrir la aplicación. No están ni deben estar en el código fuente.

---

## CÓMO USAR ESTE ARCHIVO

1. **Copiar este archivo:**
   ```bash
   copy CREDENCIALES.example.md CREDENCIALES.md
   ```

2. **Editar CREDENCIALES.md** con tus datos reales

3. **NUNCA subir CREDENCIALES.md a Git**
   - El archivo está en .gitignore
   - Solo CREDENCIALES.example.md debe subirse a GitHub

---

## CÓMO INGRESAR LAS CREDENCIALES

El código **no** tiene credenciales hardcodeadas. Al abrir la aplicación,
aparecen dos secciones en la parte superior:

- **Credenciales Riopaila** → Usuario + Contraseña
- **Credenciales SIESA CRM** → Usuario + Contraseña + Secret ID + API Key

Ingresa tus valores antes de usar **EXPORTAR A EXCEL** o **CREAR OPORTUNIDAD EN CRM**.

---

## MEDIDAS DE SEGURIDAD

- Las contraseñas se ocultan con `*` en la interfaz
- Ningún valor se guarda en disco automáticamente
- Cambiar contraseñas periódicamente
- No compartir credenciales por correo ni canales inseguros
- Usar autenticación de dos factores cuando esté disponible

