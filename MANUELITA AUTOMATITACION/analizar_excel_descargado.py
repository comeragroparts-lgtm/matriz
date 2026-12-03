import pandas as pd
import os

def analizar_excel_descargado():
    """Analizar el Excel descargado para entender su estructura"""
    try:
        excel_path = "c:\\Users\\gestion.ti\\Desktop\\MANUELITA AUTOMATITACION\\descargas\\ExportOfertasProveedor-297.xlsx"
        
        print("=== ANÁLISIS DEL EXCEL DESCARGADO ===")
        
        # Leer el Excel
        df = pd.read_excel(excel_path)
        print(f"Total de registros: {len(df)}")
        print(f"Columnas: {list(df.columns)}")
        print()
        
        # Mostrar primeros registros
        print("=== PRIMEROS 5 REGISTROS ===")
        print(df.head().to_string())
        print()
        
        # Analizar valores únicos en columnas relevantes
        print("=== ANÁLISIS DE COLUMNAS ===")
        
        for col in df.columns:
            print(f"\n--- Columna: {col} ---")
            valores_unicos = df[col].dropna().unique()
            print(f"Total de valores únicos: {len(valores_unicos)}")
            
            if len(valores_unicos) <= 10:
                print("Valores únicos:")
                for val in valores_unicos:
                    print(f"  - {val}")
            else:
                print(f"Primeros 10 valores:")
                for val in valores_unicos[:10]:
                    print(f"  - {val}")
                print(f"... y {len(valores_unicos) - 10} más")
        
        # Buscar específicamente "Leído" y "Abierto a proveedores"
        print("\n=== BÚSQUEDA DE 'LEÍDO' Y 'ABIERTO A PROVEEDORES' ===")
        
        registros_leidos = []
        registros_abiertos = []
        
        for index, row in df.iterrows():
            # Buscar "Leído" en cualquier columna
            for col in df.columns:
                valor = str(row[col]).upper()
                if 'LEÍDO' in valor or 'LEIDO' in valor:
                    registros_leidos.append({
                        'index': index,
                        'columna': col,
                        'valor': row[col],
                        'datos_completos': row.to_dict()
                    })
                    break
            
            # Buscar "Abierto a proveedores" en cualquier columna
            for col in df.columns:
                valor = str(row[col]).upper()
                if 'ABIERTO' in valor and 'PROVEEDOR' in valor:
                    registros_abiertos.append({
                        'index': index,
                        'columna': col,
                        'valor': row[col],
                        'datos_completos': row.to_dict()
                    })
                    break
        
        print(f"Registros con 'Leído': {len(registros_leidos)}")
        if registros_leidos:
            print("Ejemplos:")
            for i, reg in enumerate(registros_leidos[:3]):
                print(f"  {i+1}. Fila {reg['index']} - Columna '{reg['columna']}': {reg['valor']}")
        
        print(f"\nRegistros con 'Abierto a proveedores': {len(registros_abiertos)}")
        if registros_abiertos:
            print("Ejemplos:")
            for i, reg in enumerate(registros_abiertos[:3]):
                print(f"  {i+1}. Fila {reg['index']} - Columna '{reg['columna']}': {reg['valor']}")
        
        # Buscar registros que cumplan ambas condiciones
        print("\n=== REGISTROS QUE CUMPLEN AMBAS CONDICIONES ===")
        registros_validos = []
        
        for index, row in df.iterrows():
            tiene_leido = False
            tiene_abierto = False
            
            for col in df.columns:
                valor = str(row[col]).upper()
                if 'LEÍDO' in valor or 'LEIDO' in valor:
                    tiene_leido = True
                if 'ABIERTO' in valor and 'PROVEEDOR' in valor:
                    tiene_abierto = True
            
            if tiene_leido and tiene_abierto:
                registros_validos.append({
                    'index': index,
                    'datos_completos': row.to_dict()
                })
        
        print(f"Registros válidos (ambas condiciones): {len(registros_validos)}")
        
        if registros_validos:
            print("\nEjemplos de registros válidos:")
            for i, reg in enumerate(registros_validos[:5]):
                print(f"\n--- Registro {i+1} (Fila {reg['index']}) ---")
                for key, value in reg['datos_completos'].items():
                    print(f"  {key}: {value}")
        else:
            print("\nNo se encontraron registros que cumplan ambas condiciones.")
            print("Posibles razones:")
            print("1. Los términos pueden estar escritos diferente")
            print("2. Puede que no haya registros con ambas condiciones")
            print("3. Puede que estén en columnas diferentes")
        
        return df, registros_validos
        
    except Exception as e:
        print(f"Error analizando Excel: {str(e)}")
        return None, []

if __name__ == "__main__":
    df, registros_validos = analizar_excel_descargado()
