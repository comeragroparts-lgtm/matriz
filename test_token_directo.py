# -*- coding: utf-8 -*-
import requests
from github_config import GITHUB_TOKEN

print("=" * 70)
print("PRUEBA DIRECTA DEL TOKEN")
print("=" * 70)

token = GITHUB_TOKEN
print(f"\nToken configurado: {token[:20]}...{token[-10:]}")
print(f"Longitud: {len(token)}")

# Test 1: Verificar token con API de usuario
print("\n--- Test 1: Verificar autenticación ---")
headers = {
    'Authorization': f'token {token}',
    'Accept': 'application/vnd.github.v3+json'
}

try:
    response = requests.get('https://api.github.com/user', headers=headers)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        user_data = response.json()
        print(f"Usuario autenticado: {user_data.get('login')}")
        print(f"Nombre: {user_data.get('name')}")
        print("✅ Token válido!")
    elif response.status_code == 401:
        print("❌ Token inválido o expirado")
        print(f"Mensaje: {response.json().get('message')}")
    else:
        print(f"❌ Error {response.status_code}")
        print(f"Respuesta: {response.text}")
except Exception as e:
    print(f"❌ Excepción: {e}")

# Test 2: Verificar acceso al repositorio
print("\n--- Test 2: Verificar acceso al repositorio ---")
try:
    repo_url = 'https://api.github.com/repos/comeragroparts-lgtm/matriz'
    response = requests.get(repo_url, headers=headers)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        repo_data = response.json()
        print(f"Repositorio: {repo_data.get('full_name')}")
        print(f"Privado: {repo_data.get('private')}")
        print(f"Permisos: {repo_data.get('permissions')}")
        print("✅ Acceso al repositorio OK!")
    elif response.status_code == 404:
        print("❌ Repositorio no encontrado o sin acceso")
    elif response.status_code == 403:
        print("❌ Acceso denegado (Forbidden)")
        print(f"Mensaje: {response.json().get('message')}")
    else:
        print(f"❌ Error {response.status_code}")
        print(f"Respuesta: {response.text[:500]}")
except Exception as e:
    print(f"❌ Excepción: {e}")

# Test 3: Verificar scopes del token
print("\n--- Test 3: Verificar scopes del token ---")
try:
    if 'X-OAuth-Scopes' in response.headers:
        scopes = response.headers['X-OAuth-Scopes']
        print(f"Scopes disponibles: {scopes}")
        
        if 'repo' in scopes:
            print("✅ Tiene scope 'repo'")
        else:
            print("❌ NO tiene scope 'repo' (necesario para repos privados)")
    else:
        print("No se pudieron obtener los scopes")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 70)
print("CONCLUSIÓN")
print("=" * 70)

if response.status_code == 200:
    print("✅ El token funciona correctamente")
    print("   El actualizador debería poder descargar archivos")
elif response.status_code == 401:
    print("❌ Token inválido o expirado")
    print("   Genera un nuevo token en: https://github.com/settings/tokens")
elif response.status_code == 403:
    print("❌ Token válido pero sin permisos suficientes")
    print("   Verifica que el token tenga el scope 'repo'")
    print("   O regenera el token con los permisos correctos")
else:
    print(f"❌ Error inesperado: {response.status_code}")

print("=" * 70)
