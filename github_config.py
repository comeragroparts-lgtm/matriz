# -*- coding: utf-8 -*-
"""
Configuración de GitHub para el actualizador
IMPORTANTE: NO compartas este archivo - contiene tu token de acceso
"""

# Token de acceso personal de GitHub
GITHUB_TOKEN = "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"

# No modificar estas líneas
def get_token():
    """Obtener el token configurado"""
    return GITHUB_TOKEN

def is_configured():
    """Verificar si hay token configurado"""
    return GITHUB_TOKEN is not None and len(GITHUB_TOKEN) > 0
