# -*- coding: utf-8 -*-
"""
Configuración de GitHub para el actualizador
Para repositorios PRIVADOS, necesitas un Personal Access Token de GitHub

Cómo generar el token:
1. Ve a: https://github.com/settings/tokens
2. Click en "Generate new token" > "Generate new token (classic)"
3. Dale un nombre descriptivo (ej: "AGROPARTS Actualizador")
4. Selecciona permisos: ☑ repo (Full control of private repositories)
5. Click "Generate token"
6. COPIA el token (solo se muestra una vez)
7. Pégalo abajo en GITHUB_TOKEN

IMPORTANTE:
- NO compartas este archivo en repositorios públicos
- El token es como una contraseña
- Si lo compartes, regenera uno nuevo en GitHub
"""

# Pega tu token aquí (entre las comillas)
# Ejemplo: GITHUB_TOKEN = "ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
GITHUB_TOKEN = None  # Cambiar a tu token o dejar None para repos públicos

# No modificar estas líneas
def get_token():
    """Obtener el token configurado"""
    return GITHUB_TOKEN

def is_configured():
    """Verificar si hay token configurado"""
    return GITHUB_TOKEN is not None and len(GITHUB_TOKEN) > 0
