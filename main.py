# main.py
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import ImageTk
import image_model

class EditorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Editor de Imágenes - Hito 2")
        self.root.geometry("800x600")
        
        self.imagen_tk = None 
        self.imagen_actual = None # ¡NUEVO! Aquí guardamos el objeto de Pillow real
        self.ruta_actual = None   # Para recordar de dónde salió

        self.crear_widgets()

    def crear_widgets(self):
        frame_botones = tk.Frame(self.root, padx=10, pady=10)
        frame_botones.pack(side=tk.TOP, fill=tk.X)

        btn_abrir = tk.Button(frame_botones, text="Abrir Imagen", command=self.abrir_imagen)
        btn_abrir.pack(side=tk.LEFT, padx=5)

        # ¡NUEVOS BOTONES!
        btn_rotar = tk.Button(frame_botones, text="Rotar 90°", command=self.rotar)
        btn_rotar.pack(side=tk.LEFT, padx=5)

        btn_guardar = tk.Button(frame_botones, text="Guardar Como...", command=self.guardar_como)
        btn_guardar.pack(side=tk.LEFT, padx=5)

        self.canvas = tk.Canvas(self.root, bg="#333333")
        self.canvas.pack(fill=tk.BOTH, expand=True)

    def dibujar_en_canvas(self):
        """Función auxiliar para actualizar la imagen en pantalla."""
        if not self.imagen_actual:
            return
            
        # Convertir la imagen real a formato Tkinter
        self.imagen_tk = ImageTk.PhotoImage(self.imagen_actual)
        
        self.canvas.delete("all")
        
        ancho_canvas = self.canvas.winfo_width()
        alto_canvas = self.canvas.winfo_height()
        
        if ancho_canvas < 10: 
            ancho_canvas, alto_canvas = 800, 500
        
        self.canvas.create_image(
            ancho_canvas//2, alto_canvas//2, 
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
            self.imagen_actual = imagen_pil # Guardamos la original en memoria
            self.ruta_actual = ruta
            self.dibujar_en_canvas()
        else:
            messagebox.showerror("Error", "No se pudo cargar la imagen.")

    def rotar(self):
        if not self.imagen_actual:
            messagebox.showwarning("Aviso", "Primero abre una imagen.")
            return
        
        # Llamamos al modelo para rotar y reemplazamos la imagen actual
        self.imagen_actual = image_model.rotar_imagen(self.imagen_actual, 90)
        self.dibujar_en_canvas()

    def guardar_como(self):
        if not self.imagen_actual:
            messagebox.showwarning("Aviso", "No hay imagen para guardar.")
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

if __name__ == "__main__":
    root = tk.Tk()
    app = EditorApp(root)
    root.mainloop()