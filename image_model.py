# image_model.py
from PIL import Image

def cargar_imagen(ruta):
    """Abre una imagen desde la ruta y la devuelve. Si falla, devuelve None."""
    try:
        imagen = Image.open(ruta)
        return imagen
    except Exception as e:
        print(f"Error al cargar la imagen: {e}")
        return None