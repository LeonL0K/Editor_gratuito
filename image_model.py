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
    
def guardar_imagen(imagen, ruta):
    """Guarda la imagen en la ruta especificada."""
    try:
        # Pillow necesita saber el formato por la extensión (ej. .png o .jpg)
        imagen.save(ruta)
        return True
    except Exception as e:
        print(f"Error al guardar: {e}")
        return False

def rotar_imagen(imagen, angulo):
    """Rota la imagen y devuelve una nueva."""
    # expand=True ajusta el lienzo para que la imagen no se corte al rotar
    return imagen.rotate(angulo, expand=True)