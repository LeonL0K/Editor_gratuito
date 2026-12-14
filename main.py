# main.py
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import ImageTk
import image_model

class EditorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Editor de Imágenes - Hito 3")
        self.root.geometry("800x600")
        
        self.imagen_tk = None 
        self.imagen_actual = None
        self.ruta_actual = None

        self.crear_widgets()

    def crear_widgets(self):
        frame_botones = tk.Frame(self.root, padx=10, pady=10)
        frame_botones.pack(side=tk.TOP, fill=tk.X)

        botones = [
            ("Abrir Imagen", self.abrir_imagen),
            ("Rotar 90°", self.rotar),
            ("Voltear H", self.voltear_h),
            ("Voltear V", self.voltear_v),
            ("Grises", self.escala_grises),
            ("Guardar Como...", self.guardar_como),
        ]

        for texto, comando in botones:
            btn = tk.Button(frame_botones, text=texto, command=comando)
            btn.pack(side=tk.LEFT, padx=4)

        self.canvas = tk.Canvas(self.root, bg="#333333")
        self.canvas.pack(fill=tk.BOTH, expand=True)

    def dibujar_en_canvas(self):
        if not self.imagen_actual:
            return
            
        ancho_canvas = self.canvas.winfo_width()
        alto_canvas = self.canvas.winfo_height()
        
        if ancho_canvas < 10 or alto_canvas < 10: 
            ancho_canvas, alto_canvas = 800, 500

        # Dejamos un margen de 20 px para que respire
        imagen_mostrar = image_model.preparar_para_mostrar(
            self.imagen_actual, ancho_canvas - 20, alto_canvas - 20
        )

        self.imagen_tk = ImageTk.PhotoImage(imagen_mostrar)
        
        self.canvas.delete("all")
        self.canvas.create_image(
            ancho_canvas // 2, alto_canvas // 2, 
            image=self.imagen_tk, 
            anchor=tk.CENTER
        )

    def abrir_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Selecciona una imagen",
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.bmp")]
        )
        
        if not ruta:
            return 

        imagen_pil = image_model.cargar_imagen(ruta)

        if imagen_pil:
            self.imagen_actual = imagen_pil
            self.ruta_actual = ruta
            self.dibujar_en_canvas()
        else:
            messagebox.showerror("Error", "No se pudo cargar la imagen.")

    def rotar(self):
        if self._comprobar_imagen():
            self.imagen_actual = image_model.rotar_imagen(self.imagen_actual, 90)
            self.dibujar_en_canvas()

    def voltear_h(self):
        if self._comprobar_imagen():
            self.imagen_actual = image_model.voltear_horizontal(self.imagen_actual)
            self.dibujar_en_canvas()

    def voltear_v(self):
        if self._comprobar_imagen():
            self.imagen_actual = image_model.voltear_vertical(self.imagen_actual)
            self.dibujar_en_canvas()

    def escala_grises(self):
        if self._comprobar_imagen():
            self.imagen_actual = image_model.aplicar_escala_grises(self.imagen_actual)
            self.dibujar_en_canvas()

    def guardar_como(self):
        if not self._comprobar_imagen():
            return

        ruta = filedialog.asksaveasfilename(
            title="Guardar imagen como...",
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("Todos", "*.*")]
        )

        if ruta:
            exito = image_model.guardar_imagen(self.imagen_actual, ruta)
            if exito:
                messagebox.showinfo("Éxito", "Imagen guardada correctamente.")
            else:
                messagebox.showerror("Error", "No se pudo guardar la imagen.")

    def _comprobar_imagen(self):
        """Evita repetir el mismo if en cada botón."""
        if not self.imagen_actual:
            messagebox.showwarning("Aviso", "Primero abre una imagen.")
            return False
        return True

if __name__ == "__main__":
    root = tk.Tk()
    app = EditorApp(root)
    root.mainloop()