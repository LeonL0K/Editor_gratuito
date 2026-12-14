# main.py
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import ImageTk
import image_model

MAX_HISTORIAL = 10  # cuántos pasos hacia atrás guardamos


class EditorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Editor de Imágenes - Hito 4")
        self.root.geometry("800x600")

        self.imagen_tk = None
        self.imagen_actual = None
        self.ruta_actual = None

        # --- Estado del historial ---
        self.historial = []      # lista de imágenes (copias)
        self.indice = -1         # posición actual dentro del historial

        self.crear_widgets()
        self._configurar_atajos()

    def crear_widgets(self):
        frame_botones = tk.Frame(self.root, padx=10, pady=10)
        frame_botones.pack(side=tk.TOP, fill=tk.X)

        self.btn_deshacer = tk.Button(frame_botones, text="Deshacer", command=self.deshacer, state=tk.DISABLED)
        self.btn_deshacer.pack(side=tk.LEFT, padx=4)

        self.btn_rehacer = tk.Button(frame_botones, text="Rehacer", command=self.rehacer, state=tk.DISABLED)
        self.btn_rehacer.pack(side=tk.LEFT, padx=4)

        tk.Frame(frame_botones, width=20).pack(side=tk.LEFT)  # separador visual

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

    def _configurar_atajos(self):
        self.root.bind("<Control-z>", lambda e: self.deshacer())
        self.root.bind("<Control-y>", lambda e: self.rehacer())

    # ---------- Historial ----------

    def _registrar_estado(self, imagen):
        """Guarda una copia de la imagen como nuevo estado."""
        # Si habíamos deshecho, descartamos la rama de rehacer
        if self.indice < len(self.historial) - 1:
            self.historial = self.historial[:self.indice + 1]

        # Guardamos una COPIA, no la referencia, para que no se nos mute después
        self.historial.append(imagen.copy())

        # Si nos pasamos del límite, quitamos el más viejo
        if len(self.historial) > MAX_HISTORIAL:
            self.historial.pop(0)

        self.indice = len(self.historial) - 1
        self._actualizar_botones_historial()

    def _actualizar_botones_historial(self):
        self.btn_deshacer.config(state=tk.NORMAL if self.indice > 0 else tk.DISABLED)
        self.btn_rehacer.config(state=tk.NORMAL if self.indice < len(self.historial) - 1 else tk.DISABLED)

    def deshacer(self):
        if self.indice > 0:
            self.indice -= 1
            self.imagen_actual = self.historial[self.indice].copy()
            self.dibujar_en_canvas()
            self._actualizar_botones_historial()

    def rehacer(self):
        if self.indice < len(self.historial) - 1:
            self.indice += 1
            self.imagen_actual = self.historial[self.indice].copy()
            self.dibujar_en_canvas()
            self._actualizar_botones_historial()

    # ---------- Dibujo ----------

    def dibujar_en_canvas(self):
        if not self.imagen_actual:
            return

        ancho_canvas = self.canvas.winfo_width()
        alto_canvas = self.canvas.winfo_height()

        if ancho_canvas < 10 or alto_canvas < 10:
            ancho_canvas, alto_canvas = 800, 500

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

    # ---------- Acciones ----------

    def _aplicar_transformacion(self, funcion_modelo):
        if not self._comprobar_imagen():
            return
        nueva = funcion_modelo(self.imagen_actual)
        self.imagen_actual = nueva
        self._registrar_estado(nueva)
        self.dibujar_en_canvas()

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

            # Reiniciamos el historial con la imagen recién abierta
            self.historial = []
            self.indice = -1
            self._registrar_estado(imagen_pil)

            self.dibujar_en_canvas()
        else:
            messagebox.showerror("Error", "No se pudo cargar la imagen.")

    def rotar(self):
        self._aplicar_transformacion(lambda img: image_model.rotar_imagen(img, 90))

    def voltear_h(self):
        self._aplicar_transformacion(image_model.voltear_horizontal)

    def voltear_v(self):
        self._aplicar_transformacion(image_model.voltear_vertical)

    def escala_grises(self):
        self._aplicar_transformacion(image_model.aplicar_escala_grises)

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
        if not self.imagen_actual:
            messagebox.showwarning("Aviso", "Primero abre una imagen.")
            return False
        return True


if __name__ == "__main__":
    root = tk.Tk()
    app = EditorApp(root)
    root.mainloop()