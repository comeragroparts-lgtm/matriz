#!/usr/bin/env python3
"""
Sistema de Historial de Descargas - Manuelita Automatitación
Registra y gestiona el historial de archivos Excel descargados del portal
"""

import json
import os
from datetime import datetime
from pathlib import Path

class HistorialDescargas:
    def __init__(self):
        self.archivo_historial = os.path.join(
            os.path.dirname(__file__), 
            "historial_descargas.json"
        )
        self.historial = self.cargar_historial()
    
    def cargar_historial(self):
        """Cargar historial desde archivo JSON"""
        if os.path.exists(self.archivo_historial):
            try:
                with open(self.archivo_historial, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {"descargas": [], "total_descargas": 0}
        return {"descargas": [], "total_descargas": 0}
    
    def guardar_historial(self):
        """Guardar historial a archivo JSON"""
        try:
            with open(self.archivo_historial, 'w', encoding='utf-8') as f:
                json.dump(self.historial, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error guardando historial: {e}")
            return False
    
    def registrar_descarga(self, nombre_archivo, ruta_completa, estado="exitoso", detalles=""):
        """Registrar una nueva descarga en el historial"""
        
        descarga = {
            "id": self.historial["total_descargas"] + 1,
            "fecha": datetime.now().strftime("%Y-%m-%d"),
            "hora": datetime.now().strftime("%H:%M:%S"),
            "timestamp": datetime.now().isoformat(),
            "nombre_archivo": nombre_archivo,
            "ruta_completa": ruta_completa,
            "estado": estado,  # exitoso, fallido, parcial
            "detalles": detalles,
            "tamaño_bytes": 0
        }
        
        # Intentar obtener tamaño del archivo
        try:
            if os.path.exists(ruta_completa):
                descarga["tamaño_bytes"] = os.path.getsize(ruta_completa)
        except:
            pass
        
        # Agregar al historial
        self.historial["descargas"].append(descarga)
        self.historial["total_descargas"] = len(self.historial["descargas"])
        
        # Guardar
        self.guardar_historial()
        
        print(f"📥 Descarga registrada: {nombre_archivo} ({descarga['fecha']} {descarga['hora']})")
        return descarga["id"]
    
    def obtener_ultimas_descargas(self, cantidad=5):
        """Obtener las últimas N descargas"""
        descargas = self.historial.get("descargas", [])
        return descargas[-cantidad:] if descargas else []
    
    def obtener_descargas_por_fecha(self, fecha):
        """Obtener descargas de una fecha específica (YYYY-MM-DD)"""
        descargas = self.historial.get("descargas", [])
        return [d for d in descargas if d["fecha"] == fecha]
    
    def obtener_descargas_exitosas(self):
        """Obtener solo descargas exitosas"""
        descargas = self.historial.get("descargas", [])
        return [d for d in descargas if d["estado"] == "exitoso"]
    
    def obtener_estadisticas(self):
        """Obtener estadísticas del historial"""
        descargas = self.historial.get("descargas", [])
        
        if not descargas:
            return {
                "total": 0,
                "exitosas": 0,
                "fallidas": 0,
                "ultima_descarga": None,
                "primera_descarga": None
            }
        
        exitosas = len([d for d in descargas if d["estado"] == "exitoso"])
        fallidas = len([d for d in descargas if d["estado"] == "fallido"])
        
        return {
            "total": len(descargas),
            "exitosas": exitosas,
            "fallidas": fallidas,
            "ultima_descarga": descargas[-1]["fecha"] + " " + descargas[-1]["hora"],
            "primera_descarga": descargas[0]["fecha"] + " " + descargas[0]["hora"],
            "archivo_historial": self.archivo_historial
        }
    
    def mostrar_historial(self, cantidad=10):
        """Mostrar el historial de descargas de forma legible"""
        print("\n" + "=" * 70)
        print("📜 HISTORIAL DE DESCARGAS - MANUELITA AUTOMATITACIÓN")
        print("=" * 70)
        
        estadisticas = self.obtener_estadisticas()
        print(f"\n📊 ESTADÍSTICAS:")
        print(f"   Total descargas: {estadisticas['total']}")
        print(f"   Exitosas: {estadisticas['exitosas']} ✅")
        print(f"   Fallidas: {estadisticas['fallidas']} ❌")
        if estadisticas['ultima_descarga']:
            print(f"   Última descarga: {estadisticas['ultima_descarga']}")
        
        descargas = self.obtener_ultimas_descargas(cantidad)
        
        if not descargas:
            print("\n   No hay descargas registradas.")
            return
        
        print(f"\n📋 ÚLTIMAS {len(descargas)} DESCARGAS:")
        print("-" * 70)
        
        for descarga in reversed(descargas):  # Más reciente primero
            estado_icono = "✅" if descarga["estado"] == "exitoso" else "❌"
            print(f"\n{estado_icono} #{descarga['id']}: {descarga['nombre_archivo']}")
            print(f"   📅 Fecha: {descarga['fecha']} {descarga['hora']}")
            print(f"   📁 Ubicación: {descarga['ruta_completa']}")
            if descarga['tamaño_bytes'] > 0:
                tamaño_mb = descarga['tamaño_bytes'] / 1024 / 1024
                print(f"   💾 Tamaño: {tamaño_mb:.2f} MB")
            if descarga['detalles']:
                print(f"   📝 Detalles: {descarga['detalles']}")
        
        print("\n" + "=" * 70)
    
    def exportar_a_excel(self, ruta_salida=None):
        """Exportar el historial a un archivo Excel"""
        try:
            import pandas as pd
            
            if not ruta_salida:
                ruta_salida = os.path.join(
                    os.path.dirname(__file__),
                    f"historial_descargas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                )
            
            descargas = self.historial.get("descargas", [])
            
            if not descargas:
                print("No hay descargas para exportar.")
                return None
            
            df = pd.DataFrame(descargas)
            df.to_excel(ruta_salida, index=False, engine='openpyxl')
            
            print(f"✅ Historial exportado a: {ruta_salida}")
            return ruta_salida
            
        except Exception as e:
            print(f"Error exportando a Excel: {e}")
            return None
    
    def limpiar_historial(self, dias_retencion=30):
        """Limpiar descargas antiguas (mantener últimos N días)"""
        descargas = self.historial.get("descargas", [])
        
        if not descargas:
            return 0
        
        fecha_limite = datetime.now() - __import__('datetime').timedelta(days=dias_retencion)
        
        descargas_nuevas = []
        eliminadas = 0
        
        for descarga in descargas:
            fecha_descarga = datetime.fromisoformat(descarga["timestamp"])
            if fecha_descarga >= fecha_limite:
                descargas_nuevas.append(descarga)
            else:
                eliminadas += 1
        
        self.historial["descargas"] = descargas_nuevas
        self.historial["total_descargas"] = len(descargas_nuevas)
        
        self.guardar_historial()
        
        if eliminadas > 0:
            print(f"🧹 {eliminadas} descargas antiguas eliminadas (más de {dias_retencion} días)")
        
        return eliminadas

# Funciones de utilidad para integración con el extractor
def registrar_descarga_extractor(nombre_archivo, ruta_completa, estado="exitoso", detalles=""):
    """Función simple para registrar descarga desde el extractor"""
    historial = HistorialDescargas()
    return historial.registrar_descarga(nombre_archivo, ruta_completa, estado, detalles)

def mostrar_historial_simple():
    """Mostrar historial de forma simple"""
    historial = HistorialDescargas()
    historial.mostrar_historial()

def main():
    """Función principal para pruebas"""
    historial = HistorialDescargas()
    
    # Menú interactivo
    while True:
        print("\n" + "=" * 50)
        print("📜 SISTEMA DE HISTORIAL DE DESCARGAS")
        print("=" * 50)
        print("1. Ver historial de descargas")
        print("2. Ver estadísticas")
        print("3. Exportar a Excel")
        print("4. Limpiar historial antiguo")
        print("5. Salir")
        
        opcion = input("\nSeleccione una opción: ").strip()
        
        if opcion == "1":
            cantidad = input("¿Cuántas descargas mostrar? (default: 10): ").strip()
            cantidad = int(cantidad) if cantidad.isdigit() else 10
            historial.mostrar_historial(cantidad)
            
        elif opcion == "2":
            stats = historial.obtener_estadisticas()
            print("\n📊 ESTADÍSTICAS:")
            for key, value in stats.items():
                print(f"   {key}: {value}")
                
        elif opcion == "3":
            ruta = historial.exportar_a_excel()
            if ruta:
                print(f"✅ Exportado a: {ruta}")
                
        elif opcion == "4":
            dias = input("¿Mantener descargas de cuántos días? (default: 30): ").strip()
            dias = int(dias) if dias.isdigit() else 30
            eliminadas = historial.limpiar_historial(dias)
            print(f"🧹 {eliminadas} descargas eliminadas")
            
        elif opcion == "5":
            print("👋 Saliendo...")
            break
        else:
            print("❌ Opción no válida")

if __name__ == "__main__":
    main()
