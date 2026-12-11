# main.py
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import ImageTk
import image_model

class EditorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Editor de Imágenes - Hito 1")
        self.root.geometry("800x600")
        
        # Esta variable guardará la imagen para que Tkinter no la borre de la memoria
        self.imagen_tk = None 

        self.crear_widgets()

    def crear_widgets(self):
        # 1. Barra superior con botones
        frame_botones = tk.Frame(self.root, padx=10, pady=10)
        frame_botones.pack(side=tk.TOP, fill=tk.X)

        btn_abrir = tk.Button(frame_botones, text="Abrir Imagen", command=self.abrir_imagen)
        btn_abrir.pack(side=tk.LEFT)

        # 2. El Canvas (el lienzo donde se dibuja la imagen)
        # Le damos un fondo gris para saber dónde está el área de la imagen
        self.canvas = tk.Canvas(self.root, bg="#333333")
        self.canvas.pack(fill=tk.BOTH, expand=True)

    def abrir_imagen(self):
        # Abrir el explorador de archivos
        ruta = filedialog.askopenfilename(
            title="Selecciona una imagen",
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.bmp")]
        )
        
        if not ruta:
            return # El usuario canceló

        # Llamamos a nuestro modelo
        imagen_pil = image_model.cargar_imagen(ruta)

        if imagen_pil:
            # Convertir la imagen de Pillow a un formato que Tkinter entienda
            self.imagen_tk = ImageTk.PhotoImage(imagen_pil)
            
            # Limpiar el canvas antes de dibujar
            self.canvas.delete("all")
            
            # Dibujar la imagen en el centro del canvas
            ancho_canvas = self.canvas.winfo_width()
            alto_canvas = self.canvas.winfo_height()
            
            # Si el canvas aún no se ha dibujado en pantalla, usamos valores por defecto
            if ancho_canvas < 10: 
                ancho_canvas, alto_canvas = 800, 500
            
            self.canvas.create_image(
                ancho_canvas//2, alto_canvas//2, 
                image=self.imagen_tk, 
                anchor=tk.CENTER
            )
        else:
            messagebox.showerror("Error", "No se pudo cargar la imagen.")

if __name__ == "__main__":
    root = tk.Tk()
    app = EditorApp(root)
    root.mainloop()