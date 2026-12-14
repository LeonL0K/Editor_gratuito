# main.py
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import ImageTk
import image_model
from tkinter import filedialog, messagebox, ttk

MAX_HISTORIAL = 10


class EditorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Editor de Imágenes - Hito 5")
        self.root.geometry("800x620")

        self.imagen_tk = None
        self.imagen_actual = None          # lo que se muestra ahora (puede ser borrador)
        self.imagen_confirmada = None      # último estado válido en el historial
        self.ruta_actual = None

        self.historial = []
        self.indice = -1

        # Evita que resetear sliders dispare otra vez el preview
        self._ignorar_cambio_slider = False

        self.crear_widgets()
        self._configurar_atajos()

    def crear_widgets(self):
        # Fila 1: botones principales
        frame_botones = tk.Frame(self.root, padx=10, pady=6)
        frame_botones.pack(side=tk.TOP, fill=tk.X)

        self.btn_deshacer = tk.Button(frame_botones, text="Deshacer", command=self.deshacer, state=tk.DISABLED)
        self.btn_deshacer.pack(side=tk.LEFT, padx=3)

        self.btn_rehacer = tk.Button(frame_botones, text="Rehacer", command=self.rehacer, state=tk.DISABLED)
        self.btn_rehacer.pack(side=tk.LEFT, padx=3)

        tk.Frame(frame_botones, width=15).pack(side=tk.LEFT)

        botones = [
            ("Abrir Imagen", self.abrir_imagen),
            ("Rotar 90°", self.rotar),
            ("Voltear H", self.voltear_h),
            ("Voltear V", self.voltear_v),
            ("Grises", self.escala_grises),
            ("Guardar Como...", self.guardar_como),
        ]
        for texto, comando in botones:
            tk.Button(frame_botones, text=texto, command=comando).pack(side=tk.LEFT, padx=3)

        # Fila 2: sliders de ajuste en vivo
        frame_sliders = tk.Frame(self.root, padx=10, pady=6)
        frame_sliders.pack(side=tk.TOP, fill=tk.X)

        tk.Label(frame_sliders, text="Brillo:").pack(side=tk.LEFT)
        self.var_brillo = tk.DoubleVar(value=1.0)
        self.scale_brillo = tk.Scale(
            frame_sliders, variable=self.var_brillo,
            from_=0.2, to=2.0, resolution=0.05,
            orient=tk.HORIZONTAL, length=220,
            command=self._preview_ajustes
        )
        self.scale_brillo.pack(side=tk.LEFT, padx=(4, 20))
        self.scale_brillo.bind("<ButtonRelease-1>", self._confirmar_ajuste)
        self.scale_brillo.bind("<KeyRelease>", self._confirmar_ajuste)

        tk.Label(frame_sliders, text="Contraste:").pack(side=tk.LEFT)
        self.var_contraste = tk.DoubleVar(value=1.0)
        self.scale_contraste = tk.Scale(
            frame_sliders, variable=self.var_contraste,
            from_=0.2, to=2.0, resolution=0.05,
            orient=tk.HORIZONTAL, length=220,
            command=self._preview_ajustes
        )
        self.scale_contraste.pack(side=tk.LEFT, padx=4)
        self.scale_contraste.bind("<ButtonRelease-1>", self._confirmar_ajuste)
        self.scale_contraste.bind("<KeyRelease>", self._confirmar_ajuste)

        self.canvas = tk.Canvas(self.root, bg="#333333")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
                # Fila 3: filtros con Combobox
        frame_filtros = tk.Frame(self.root, padx=10, pady=6)
        frame_filtros.pack(side=tk.TOP, fill=tk.X)

        tk.Label(frame_filtros, text="Filtro:").pack(side=tk.LEFT)

        self.var_filtro = tk.StringVar(value="Desenfoque")
        self.combo_filtros = ttk.Combobox(
            frame_filtros,
            textvariable=self.var_filtro,
            state="readonly",
            width=18,
            values=[
                "Desenfoque",
                "Nitidez",
                "Relieve",
                "Contorno",
                "Invertir colores",
                "Sepia",
            ]
        )
        self.combo_filtros.pack(side=tk.LEFT, padx=6)

        tk.Button(frame_filtros, text="Aplicar filtro", command=self.aplicar_filtro).pack(side=tk.LEFT, padx=4)

    def _configurar_atajos(self):
        self.root.bind("<Control-z>", lambda e: self.deshacer())
        self.root.bind("<Control-y>", lambda e: self.rehacer())

    # ---------- Historial ----------

    def _registrar_estado(self, imagen):
        if self.indice < len(self.historial) - 1:
            self.historial = self.historial[:self.indice + 1]

        self.historial.append(imagen.copy())
        if len(self.historial) > MAX_HISTORIAL:
            self.historial.pop(0)

        self.indice = len(self.historial) - 1
        self.imagen_confirmada = imagen.copy()
        self._actualizar_botones_historial()

    def _actualizar_botones_historial(self):
        self.btn_deshacer.config(state=tk.NORMAL if self.indice > 0 else tk.DISABLED)
        self.btn_rehacer.config(state=tk.NORMAL if self.indice < len(self.historial) - 1 else tk.DISABLED)

    def _restaurar_desde_historial(self):
        self.imagen_actual = self.historial[self.indice].copy()
        self.imagen_confirmada = self.imagen_actual.copy()
        self._reset_sliders()
        self.dibujar_en_canvas()
        self._actualizar_botones_historial()

    def deshacer(self):
        if self.indice > 0:
            self.indice -= 1
            self._restaurar_desde_historial()

    def rehacer(self):
        if self.indice < len(self.historial) - 1:
            self.indice += 1
            self._restaurar_desde_historial()

    # ---------- Sliders ----------

    def _reset_sliders(self):
        self._ignorar_cambio_slider = True
        self.var_brillo.set(1.0)
        self.var_contraste.set(1.0)
        self._ignorar_cambio_slider = False

    def _preview_ajustes(self, _valor=None):
        """Se ejecuta en cada movimiento del slider. NO toca el historial."""
        if self._ignorar_cambio_slider or not self.imagen_confirmada:
            return

        # Siempre partimos de la imagen confirmada, nunca del borrador anterior
        img = self.imagen_confirmada
        img = image_model.ajustar_brillo(img, self.var_brillo.get())
        img = image_model.ajustar_contraste(img, self.var_contraste.get())

        self.imagen_actual = img
        self.dibujar_en_canvas()

    def _confirmar_ajuste(self, _event=None):
        """Al soltar el slider, guardamos el resultado en el historial."""
        if not self.imagen_confirmada or not self.imagen_actual:
            return

        factor_b = self.var_brillo.get()
        factor_c = self.var_contraste.get()

        # Si no se movió nada, no ensuciamos el historial
        if abs(factor_b - 1.0) < 0.001 and abs(factor_c - 1.0) < 0.001:
            self._reset_sliders()
            return

        self._registrar_estado(self.imagen_actual)
        # Los sliders vuelven a 1.0 porque el ajuste ya quedó "horneado" en la imagen
        self._reset_sliders()
        self.dibujar_en_canvas()

    # ---------- Dibujo ----------

    def dibujar_en_canvas(self):
        if not self.imagen_actual:
            return

        ancho_canvas = self.canvas.winfo_width()
        alto_canvas = self.canvas.winfo_height()
        if ancho_canvas < 10 or alto_canvas < 10:
            ancho_canvas, alto_canvas = 800, 520

        imagen_mostrar = image_model.preparar_para_mostrar(
            self.imagen_actual, ancho_canvas - 20, alto_canvas - 20
        )
        self.imagen_tk = ImageTk.PhotoImage(imagen_mostrar)
        self.canvas.delete("all")
        self.canvas.create_image(
            ancho_canvas // 2, alto_canvas // 2,
            image=self.imagen_tk, anchor=tk.CENTER
        )

    # ---------- Acciones ----------

    def _aplicar_transformacion(self, funcion_modelo):
        if not self._comprobar_imagen():
            return
        nueva = funcion_modelo(self.imagen_actual)
        self.imagen_actual = nueva
        self._registrar_estado(nueva)
        self._reset_sliders()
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
            self.historial = []
            self.indice = -1
            self._registrar_estado(imagen_pil)
            self._reset_sliders()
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
            if image_model.guardar_imagen(self.imagen_actual, ruta):
                messagebox.showinfo("Éxito", "Imagen guardada correctamente.")
            else:
                messagebox.showerror("Error", "No se pudo guardar la imagen.")

    def _comprobar_imagen(self):
        if not self.imagen_actual:
            messagebox.showwarning("Aviso", "Primero abre una imagen.")
            return False
        return True

    def aplicar_filtro(self):
        if not self._comprobar_imagen():
            return

        nombre = self.var_filtro.get()

        mapa = {
            "Desenfoque": image_model.aplicar_desenfoque,
            "Nitidez": image_model.aplicar_nitidez,
            "Relieve": image_model.aplicar_relieve,
            "Contorno": image_model.aplicar_contorno,
            "Invertir colores": image_model.invertir_colores,
            "Sepia": image_model.aplicar_sepia,
        }

        funcion = mapa.get(nombre)
        if funcion:
            # Reutiliza tu método existente: aplica, registra en historial y redibuja
            self._aplicar_transformacion(funcion)

if __name__ == "__main__":
    root = tk.Tk()
    app = EditorApp(root)
    root.mainloop()