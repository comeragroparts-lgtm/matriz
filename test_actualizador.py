# -*- coding: utf-8 -*-
import sys
import os

# Configurar encoding para Windows
if sys.platform == 'win32':
    os.system('chcp 65001 > nul')

import requests
from actualizador_matriz import _download_file_content, _get_headers

print("=" * 60)
print("TEST: GitHub API con Token")
print("=" * 60)

# Test 1: Descargar version_matriz.json
print("\nTest 1: Descargando version_matriz.json...")
content, status = _download_file_content("version_matriz.json")

print(f"Status: {status}")
if status == 200:
    print(f"Contenido recibido: {len(content)} caracteres")
    print(f"Primeros 200 chars:\n{content[:200]}")
    
    import json
    data = json.loads(content)
    print(f"\nVersion: {data.get('version')}")
    print(f"Fecha: {data.get('fecha')}")
    print("OK - Token funciona!")
else:
    print(f"ERROR - Status {status}")

# Test 2: Verificar actualizador completo
print("\n" + "=" * 60)
print("Test 2: Actualizador completo")
print("=" * 60)

try:
    from actualizador_matriz import ActualizadorMatriz
    
    act = ActualizadorMatriz()
    print("\nVerificando actualizaciones...")
    
    hay_actualizaciones = act.verificar_actualizaciones()
    
    print(f"\nResultado: {hay_actualizaciones}")
    print(f"Actualizaciones disponibles: {len(act.actualizaciones_disponibles)}")
    
    if act.actualizaciones_disponibles:
        for upd in act.actualizaciones_disponibles:
            print(f"  - {upd['nombre']}: v{upd['v_actual']} -> v{upd['v_nueva']}")
    
except Exception as e:
    import traceback
    print(f"\nERROR:")
    traceback.print_exc()

print("\n" + "=" * 60)
