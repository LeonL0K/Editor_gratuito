# image_model.py
from PIL import Image
from PIL import ImageEnhance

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

from PIL import ImageOps  # Puedes ponerlo arriba con el otro import

def voltear_horizontal(imagen):
    return ImageOps.mirror(imagen)

def voltear_vertical(imagen):
    return ImageOps.flip(imagen)

def aplicar_escala_grises(imagen):
    return imagen.convert("L")

def preparar_para_mostrar(imagen, ancho_max, alto_max):
    """Devuelve una COPIA reducida para mostrar en pantalla, sin tocar la original."""
    copia = imagen.copy()
    copia.thumbnail((ancho_max, alto_max), Image.Resampling.LANCZOS)
    return copia

def ajustar_brillo(imagen, factor):
    """factor: 1.0 = original, <1.0 oscurece, >1.0 aclara."""
    return ImageEnhance.Brightness(imagen).enhance(factor)

def ajustar_contraste(imagen, factor):
    """factor: 1.0 = original, <1.0 reduce contraste, >1.0 lo aumenta."""
    return ImageEnhance.Contrast(imagen).enhance(factor)