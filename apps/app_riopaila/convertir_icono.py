from PIL import Image

# Cargar el PNG
img = Image.open("dddddd.PNG")

# Convertir a ICO con múltiples tamaños
img.save("dddddd.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

print("✅ Icono convertido exitosamente a dddddd.ico")
