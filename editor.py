import os
import re
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from PIL import Image, ImageTk, ImageOps, ImageFilter, ImageEnhance
import pygame

# Inicialización segura de audio para Linux
try:
    pygame.mixer.init()
except Exception as e:
    print(f"Aviso de audio: {e}")

# --- CONFIGURACIÓN DE CORREO Y CREDENCIALES ---
REMITENTE_EMAIL = "@gmail.com"
# Ingresa aquí tu contraseña de aplicación de Google de 16 caracteres:
CLAVE_GOOGLE = "escribi tu contraseña de aplicacion"
DESTINATARIO_PREDETERMINADO = "fjcoronati@gmail.com"

class EditorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("2026-Canevari-Editor-Moderno")
        self.root.geometry("1150x800")
        
        # Paleta de Colores Moderna (Estilo Oscuro Minimalista con Celeste y Rojo Suave)
        self.BG_OSCURO = "#121212"
        self.BG_PANEL = "#1e1e1e"
        self.COLOR_BLANCO = "#f5f5f5"
        self.COLOR_CELESTE = "#4fc3f7"
        self.COLOR_ROJO = "#e57373"
        self.COLOR_BORDE = "#2c2c2c"
        
        self.root.configure(bg=self.BG_OSCURO)
        
        # Sonido de bienvenida
        self.reproducir_sonido("_cronica_tv_musica.mp3")
        
        self.ruta_imagen_actual = None
        self.imagen_original = None
        self.imagen_trabajo = None
        self.ruta_guardado_actual = None
        self.correo_desplegado = False
        
        # Sistema de Historial (Deshacer / Rehacer)
        self.historial = []
        self.indice_historial = -1
        
        self.crear_interfaz()

    def reproducir_sonido(self, archivo):
        """Reproduce efectos de audio buscando siempre en la carpeta del script."""
        try:
            carpeta_script = os.path.dirname(os.path.abspath(__file__))
            ruta_completa = os.path.join(carpeta_script, archivo)
            
            if os.path.exists(ruta_completa):
                sonido = pygame.mixer.Sound(ruta_completa)
                sonido.play()
            else:
                print(f"❌ ARCHIVO DE AUDIO NO ENCONTRADO en: {ruta_completa}")
        except Exception as e:
            print(f"❌ Error con el audio {archivo}: {e}")

    def click_boton(self):
        self.reproducir_sonido("vine-boom.mp3")

    def guardar_en_historial(self):
        """Guarda un estado de la imagen en el historial para Deshacer/Rehacer."""
        if self.imagen_trabajo:
            # Si estábamos en medio del historial y hacemos un cambio, cortamos el futuro
            self.historial = self.historial[:self.indice_historial + 1]
            self.historial.append(self.imagen_trabajo.copy())
            self.indice_historial = len(self.historial) - 1

    def deshacer(self):
        self.click_boton()
        if self.indice_historial > 0:
            self.indice_historial -= 1
            self.imagen_trabajo = self.historial[self.indice_historial].copy()
            self.actualizar_vista_previa()
            messagebox.showinfo("Historial", "Acción deshecha con éxito.")
        else:
            messagebox.showwarning("Aviso", "No hay más acciones anteriores en el historial.")

    def rehacer(self):
        self.click_boton()
        if self.indice_historial < len(self.historial) - 1:
            self.indice_historial += 1
            self.imagen_trabajo = self.historial[self.indice_historial].copy()
            self.actualizar_vista_previa()
            messagebox.showinfo("Historial", "Acción rehecha con éxito.")
        else:
            messagebox.showwarning("Aviso", "No hay más acciones posteriores en el historial.")

    def crear_interfaz(self):
        # 1. Menú Superior Moderno (Cumpliendo con Archivo, Editar, Imagen, Filtros, Ayuda)
        barra_menu = tk.Menu(self.root, bg=self.BG_PANEL, fg=self.COLOR_BLANCO, activebackground=self.COLOR_CELESTE, activeforeground=self.BG_OSCURO)
        
        # Menú Archivo
        menu_archivo = tk.Menu(barra_menu, tearoff=0, bg=self.BG_PANEL, fg=self.COLOR_BLANCO)
        menu_archivo.add_command(label="Abrir Imagen", command=lambda: [self.click_boton(), self.abrir_imagen()])
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Guardar", command=lambda: [self.click_boton(), self.guardar_imagen()])
        menu_archivo.add_command(label="Guardar Como...", command=lambda: [self.click_boton(), self.guardar_imagen_como()])
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Salir", command=self.root.quit)
        barra_menu.add_cascade(label="Archivo", menu=menu_archivo)
        
        # Menú Editar (Deshacer y Rehacer)
        menu_editar = tk.Menu(barra_menu, tearoff=0, bg=self.BG_PANEL, fg=self.COLOR_BLANCO)
        menu_editar.add_command(label="Deshacer (Undo)", command=self.deshacer)
        menu_editar.add_command(label="Rehacer (Redo)", command=self.rehacer)
        barra_menu.add_cascade(label="Editar", menu=menu_editar)

        # Menú Imagen (Rotaciones, Redimensionar, Binarizar)
        menu_imagen = tk.Menu(barra_menu, tearoff=0, bg=self.BG_PANEL, fg=self.COLOR_BLANCO)
        menu_imagen.add_command(label="Ajustar Tamaño", command=self.ajustar_tamano)
        menu_imagen.add_separator()
        menu_imagen.add_command(label="Rotar 90° Izquierda", command=lambda: self.rotar_imagen(90))
        menu_imagen.add_command(label="Rotar 90° Derecha", command=lambda: self.rotar_imagen(-90))
        menu_imagen.add_command(label="Rotar 180°", command=lambda: self.rotar_imagen(180))
        menu_imagen.add_separator()
        menu_imagen.add_command(label="Voltear Horizontal (Espejo)", command=self.voltear_horizontal)
        menu_imagen.add_command(label="Voltear Vertical", command=self.voltear_vertical)
        menu_imagen.add_separator()
        menu_imagen.add_command(label="Binarizar (Blanco y Negro)", command=self.binarizar_imagen)
        barra_menu.add_cascade(label="Imagen", menu=menu_imagen)

        # Menú Filtros
        menu_filtros = tk.Menu(barra_menu, tearoff=0, bg=self.BG_PANEL, fg=self.COLOR_BLANCO)
        menu_filtros.add_command(label="Panel de Filtros Avanzados", command=self.abrir_panel_filtros)
        menu_filtros.add_command(label="Escala de Grises", command=lambda: self.aplicar_filtro("gris"))
        menu_filtros.add_command(label="Inversión de Colores (Negativo)", command=self.invertir_colores)
        barra_menu.add_cascade(label="Filtros", menu=menu_filtros)
        
        # Menú Ayuda
        menu_ayuda = tk.Menu(barra_menu, tearoff=0, bg=self.BG_PANEL, fg=self.COLOR_BLANCO)
        menu_ayuda.add_command(label="Acerca de...", command=self.mostrar_ayuda)
        barra_menu.add_cascade(label="Ayuda", menu=menu_ayuda)

        self.root.config(menu=barra_menu)

        # 2. Contenedor Principal (Panel Izquierdo + Área Central)
        contenedor_principal = tk.Frame(self.root, bg=self.BG_OSCURO)
        contenedor_principal.pack(expand=True, fill=tk.BOTH, padx=15, pady=15)

        # Panel Lateral Izquierdo Moderno
        self.frame_izq = tk.Frame(contenedor_principal, bg=self.BG_PANEL, width=320, highlightbackground=self.COLOR_BORDE, highlightthickness=1)
        self.frame_izq.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15), pady=0)
        self.frame_izq.pack_propagate(False)

        lbl_panel = tk.Label(self.frame_izq, text="CONTROLES DE EDICIÓN", bg=self.BG_PANEL, fg=self.COLOR_BLANCO, font=("Segoe UI", 11, "bold"))
        lbl_panel.pack(pady=(20, 15))

        btn_panel_filtros = tk.Button(self.frame_izq, text="✨ Panel de Filtros Avanzados", bg="#2c2c2c", fg=self.COLOR_BLANCO, font=("Segoe UI", 10), relief=tk.FLAT, anchor="w", padx=15, pady=8, cursor="hand2", command=self.abrir_panel_filtros)
        btn_panel_filtros.pack(fill=tk.X, padx=15, pady=5)

        btn_tamano = tk.Button(self.frame_izq, text="📐 Ajustar Tamaño", bg="#2c2c2c", fg=self.COLOR_BLANCO, font=("Segoe UI", 10), relief=tk.FLAT, anchor="w", padx=15, pady=8, cursor="hand2", command=self.ajustar_tamano)
        btn_tamano.pack(fill=tk.X, padx=15, pady=5)

        btn_binarizar = tk.Button(self.frame_izq, text="⬛ Binarizar (B&N)", bg="#2c2c2c", fg=self.COLOR_BLANCO, font=("Segoe UI", 10), relief=tk.FLAT, anchor="w", padx=15, pady=8, cursor="hand2", command=self.binarizar_imagen)
        btn_binarizar.pack(fill=tk.X, padx=15, pady=5)

        btn_invertir = tk.Button(self.frame_izq, text="🔄 Inversión de Colores", bg="#2c2c2c", fg=self.COLOR_BLANCO, font=("Segoe UI", 10), relief=tk.FLAT, anchor="w", padx=15, pady=8, cursor="hand2", command=self.invertir_colores)
        btn_invertir.pack(fill=tk.X, padx=15, pady=5)

        tk.Frame(self.frame_izq, bg=self.COLOR_BORDE, height=1).pack(fill=tk.X, padx=15, pady=20)

        # --- MENÚ DESPLEGABLE DE CORREO MODERNIZADO ---
        self.btn_toggle_correo = tk.Button(self.frame_izq, text="✉️ Opciones de Correo  ▼", bg="#2c2c2c", fg=self.COLOR_CELESTE, font=("Segoe UI", 10, "bold"), relief=tk.FLAT, anchor="w", padx=15, pady=10, cursor="hand2", command=self.toggle_menu_correo)
        self.btn_toggle_correo.pack(fill=tk.X, padx=15, pady=5)

        # Contenedor desplegable de correo
        self.frame_correo_desplegable = tk.Frame(self.frame_izq, bg="#161616", highlightbackground=self.COLOR_BORDE, highlightthickness=1)
        
        self.enviar_correo_var = tk.BooleanVar(value=True)
        chk_enviar = tk.Checkbutton(self.frame_correo_desplegable, text="¿Enviar correo con foto?", variable=self.enviar_correo_var, bg="#161616", fg=self.COLOR_BLANCO, selectcolor="#161616", activebackground="#161616", activeforeground=self.COLOR_CELESTE, font=("Segoe UI", 9), command=self.click_boton)
        chk_enviar.pack(anchor=tk.W, padx=10, pady=5)

        lbl_dest = tk.Label(self.frame_correo_desplegable, text="Destinatario:", bg="#161616", fg=self.COLOR_BLANCO, font=("Segoe UI", 9))
        lbl_dest.pack(anchor=tk.W, padx=10, pady=(5, 0))

        self.entry_correo = tk.Entry(self.frame_correo_desplegable, bg="#2c2c2c", fg=self.COLOR_BLANCO, insertbackground=self.COLOR_BLANCO, font=("Segoe UI", 9), relief=tk.FLAT)
        self.entry_correo.insert(0, DESTINATARIO_PREDETERMINADO)
        self.entry_correo.pack(fill=tk.X, padx=10, pady=5, ipady=3)

        lbl_msg = tk.Label(self.frame_correo_desplegable, text="Mensaje personalizado:", bg="#161616", fg=self.COLOR_BLANCO, font=("Segoe UI", 9))
        lbl_msg.pack(anchor=tk.W, padx=10, pady=(5, 0))

        self.text_mensaje = tk.Text(self.frame_correo_desplegable, height=3, bg="#2c2c2c", fg=self.COLOR_BLANCO, insertbackground=self.COLOR_BLANCO, font=("Segoe UI", 9), relief=tk.FLAT)
        self.text_mensaje.insert("1.0", "Hola, te comparto la imagen procesada.")
        self.text_mensaje.pack(fill=tk.X, padx=10, pady=5)

        btn_enviar_accion = tk.Button(self.frame_correo_desplegable, text="Enviar Correo Ahora", bg=self.COLOR_CELESTE, fg=self.BG_OSCURO, font=("Segoe UI", 9, "bold"), relief=tk.FLAT, pady=6, cursor="hand2", command=self.procesar_envio_correo)
        btn_enviar_accion.pack(fill=tk.X, padx=10, pady=10)

        # 3. Área Central / Lienzo Moderno con soporte para foto de fondo
        self.frame_centro = tk.Frame(contenedor_principal, bg=self.BG_PANEL, highlightbackground=self.COLOR_BORDE, highlightthickness=1)
        self.frame_centro.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH, pady=0)
        
        self.lbl_imagen = tk.Label(self.frame_centro, bg=self.BG_PANEL)
        self.lbl_imagen.pack(expand=True)

        # Cargar la imagen de fondo predeterminada ("fondo.jpg") si existe
        self.cargar_fondo_predeterminado()

    def cargar_fondo_predeterminado(self):
        """Carga una foto de fondo predeterminada si se encuentra en la carpeta del script."""
        try:
            carpeta_script = os.path.dirname(os.path.abspath(__file__))
            ruta_fondo = os.path.join(carpeta_script, "fondo.jpg")
            if os.path.exists(ruta_fondo):
                img_fondo = Image.open(ruta_fondo)
                img_fondo.thumbnail((750, 600))
                self.img_fondo_tk = ImageTk.PhotoImage(img_fondo)
                self.lbl_imagen.config(image=self.img_fondo_tk)
            else:
                self.lbl_imagen.config(text="📂 Ninguna imagen cargada.\nVe a Archivo > Abrir Imagen para comenzar.", fg="#888888", font=("Segoe UI", 11))
        except Exception:
            self.lbl_imagen.config(text="📂 Ninguna imagen cargada.\nVe a Archivo > Abrir Imagen para comenzar.", fg="#888888", font=("Segoe UI", 11))

    def mostrar_ayuda(self):
        self.click_boton()
        messagebox.showinfo("Acerca de", "Editor de Imágenes Moderno - TPL3\nProgramación II - 5.º año\nIPETYM N° 246 'Dr. Amadeo Sabattini'\n\nDesarrollado con Python, Tkinter, Pillow y Pygame.")

    def toggle_menu_correo(self):
        self.click_boton()
        if self.correo_desplegado:
            self.frame_correo_desplegable.pack_forget()
            self.btn_toggle_correo.config(text="✉️ Opciones de Correo  ▼")
            self.correo_desplegado = False
        else:
            self.frame_correo_desplegable.pack(fill=tk.X, padx=15, pady=5)
            self.btn_toggle_correo.config(text="✉️ Opciones de Correo  ▲")
            self.correo_desplegado = True

    def abrir_imagen(self):
        ruta = filedialog.askopenfilename(filetypes=[("Imágenes", "*.jpg *.png *.jpeg *.bmp")])
        if ruta:
            self.ruta_imagen_actual = ruta
            self.ruta_guardado_actual = ruta
            try:
                self.imagen_original = Image.open(ruta)
                self.imagen_trabajo = self.imagen_original.copy()
                # Inicializar historial con la imagen recién abierta
                self.historial = [self.imagen_trabajo.copy()]
                self.indice_historial = 0
                self.actualizar_vista_previa()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")

    def actualizar_vista_previa(self):
        if self.imagen_trabajo:
            img_temp = self.imagen_trabajo.copy()
            img_temp.thumbnail((750, 600))
            self.img_tk = ImageTk.PhotoImage(img_temp)
            self.lbl_imagen.config(image=self.img_tk, text="")

    def abrir_panel_filtros(self):
        self.click_boton()
        self.reproducir_sonido("auraa.mp3")
        
        top_filtros = tk.Toplevel(self.root)
        top_filtros.title("Panel de Filtros Avanzados")
        top_filtros.geometry("340x480")
        top_filtros.configure(bg=self.BG_PANEL)
        top_filtros.resizable(False, False)

        lbl = tk.Label(top_filtros, text="GALERÍA DE FILTROS Y EFECTOS", bg=self.BG_PANEL, fg=self.COLOR_CELESTE, font=("Segoe UI", 10, "bold"))
        lbl.pack(pady=12)

        filtros_data = [
            ("Escala de Grises", lambda: self.aplicar_filtro("gris")),
            ("Desenfoque (Blur)", lambda: self.aplicar_filtro("blur")),
            ("Enfoque (Sharpen)", lambda: self.aplicar_filtro("sharpen")),
            ("Relieve (Emboss)", lambda: self.aplicar_filtro("emboss")),
            ("Contorno", lambda: self.aplicar_filtro("contour")),
            ("Realzar Bordes", lambda: self.aplicar_filtro("edges")),
            ("Aumentar Brillo", lambda: self.aplicar_filtro("brillo")),
            ("Aumentar Contraste", lambda: self.aplicar_filtro("contraste")),
            ("Inversión de Colores", self.invertir_colores)
        ]

        for texto, comando in filtros_data:
            btn = tk.Button(top_filtros, text=texto, bg="#2c2c2c", fg=self.COLOR_BLANCO, font=("Segoe UI", 9), relief=tk.FLAT, width=28, pady=4, cursor="hand2", command=lambda cmd=comando: [cmd(), top_filtros.destroy()])
            btn.pack(pady=3)

    def aplicar_filtro(self, tipo):
        if not self.imagen_trabajo:
            messagebox.showwarning("Aviso", "Primero carga una imagen.")
            return
        
        if tipo == "gris":
            self.imagen_trabajo = self.imagen_trabajo.convert("L").convert("RGB")
        elif tipo == "blur":
            self.imagen_trabajo = self.imagen_trabajo.filter(ImageFilter.BLUR)
        elif tipo == "sharpen":
            self.imagen_trabajo = self.imagen_trabajo.filter(ImageFilter.SHARPEN)
        elif tipo == "emboss":
            self.imagen_trabajo = self.imagen_trabajo.filter(ImageFilter.EMBOSS)
        elif tipo == "contour":
            self.imagen_trabajo = self.imagen_trabajo.filter(ImageFilter.CONTOUR)
        elif tipo == "edges":
            self.imagen_trabajo = self.imagen_trabajo.filter(ImageFilter.EDGE_ENHANCE)
        elif tipo == "brillo":
            enhancer = ImageEnhance.Brightness(self.imagen_trabajo)
            self.imagen_trabajo = enhancer.enhance(1.3)
        elif tipo == "contraste":
            enhancer = ImageEnhance.Contrast(self.imagen_trabajo)
            self.imagen_trabajo = enhancer.enhance(1.4)
            
        self.guardar_en_historial()
        self.actualizar_vista_previa()
        messagebox.showinfo("Filtro Aplicado", f"Efecto '{tipo}' aplicado correctamente.")

    def invertir_colores(self):
        self.click_boton()
        if not self.imagen_trabajo:
            messagebox.showwarning("Aviso", "Primero carga una imagen.")
            return
        
        if self.imagen_trabajo.mode == "RGBA":
            r, g, b, a = self.imagen_trabajo.split()
            rgb_invertido = ImageOps.invert(Image.merge("RGB", (r, g, b)))
            r2, g2, b2 = rgb_invertido.split()
            self.imagen_trabajo = Image.merge("RGBA", (r2, g2, b2, a))
        else:
            self.imagen_trabajo = ImageOps.invert(self.imagen_trabajo.convert("RGB"))
            
        self.guardar_en_historial()
        self.actualizar_vista_previa()
        messagebox.showinfo("Inversión", "Colores invertidos (Negativo) con éxito.")

    def binarizar_imagen(self):
        self.click_boton()
        if not self.imagen_trabajo:
            messagebox.showwarning("Aviso", "Primero carga una imagen.")
            return
        
        umbral = simpledialog.askinteger("Binarizar", "Ingrese el umbral de binarización (0 a 255):", initialvalue=128, minvalue=0, maxvalue=255)
        if umbral is not None:
            img_gris = self.imagen_trabajo.convert("L")
            self.imagen_trabajo = img_gris.point(lambda p: 255 if p > umbral else 0).convert("RGB")
            self.guardar_en_historial()
            self.actualizar_vista_previa()
            messagebox.showinfo("Binarización", f"Imagen binarizada con umbral {umbral}.")

    def ajustar_tamano(self):
        self.click_boton()
        if not self.imagen_trabajo:
            messagebox.showwarning("Aviso", "Primero carga una imagen para cambiar su tamaño.")
            return
            
        ancho_actual, alto_actual = self.imagen_trabajo.size
        
        nuevo_ancho = simpledialog.askinteger("Ajustar Tamaño", f"Ancho actual: {ancho_actual}px\nIngresa el nuevo ancho (px):", initialvalue=ancho_actual, minvalue=10, maxvalue=10000)
        if not nuevo_ancho:
            return
            
        nuevo_alto = simpledialog.askinteger("Ajustar Tamaño", f"Alto actual: {alto_actual}px\nIngresa el nuevo alto (px):", initialvalue=alto_actual, minvalue=10, maxvalue=10000)
        if not nuevo_alto:
            return

        try:
            self.imagen_trabajo = self.imagen_trabajo.resize((nuevo_ancho, nuevo_alto), Image.Resampling.LANCZOS)
            self.guardar_en_historial()
            self.actualizar_vista_previa()
            messagebox.showinfo("Tamaño Modificado", f"Imagen redimensionada con éxito a {nuevo_ancho}x{nuevo_alto}px.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo ajustar el tamaño: {e}")

    def rotar_imagen(self, angulo):
        self.click_boton()
        if not self.imagen_trabajo:
            messagebox.showwarning("Aviso", "Primero carga una imagen.")
            return
        # Pillow rota en sentido antihorario, por lo que adaptamos los grados del menú
        self.imagen_trabajo = self.imagen_trabajo.rotate(angulo, expand=True)
        self.guardar_en_historial()
        self.actualizar_vista_previa()
        messagebox.showinfo("Rotación", f"Imagen rotada {abs(angulo)}° con éxito.")

    def voltear_horizontal(self):
        self.click_boton()
        if not self.imagen_trabajo:
            messagebox.showwarning("Aviso", "Primero carga una imagen.")
            return
        self.imagen_trabajo = self.imagen_trabajo.transpose(Image.FLIP_LEFT_RIGHT)
        self.guardar_en_historial()
        self.actualizar_vista_previa()
        messagebox.showinfo("Voltear", "Imagen volteada horizontalmente.")

    def voltear_vertical(self):
        self.click_boton()
        if not self.imagen_trabajo:
            messagebox.showwarning("Aviso", "Primero carga una imagen.")
            return
        self.imagen_trabajo = self.imagen_trabajo.transpose(Image.FLIP_TOP_BOTTOM)
        self.guardar_en_historial()
        self.actualizar_vista_previa()
        messagebox.showinfo("Voltear", "Imagen volteada verticalmente.")

    def guardar_imagen(self):
        if not self.imagen_trabajo:
            messagebox.showwarning("Aviso", "Primero debes cargar una imagen para guardar.")
            return
        
        if self.ruta_guardado_actual:
            try:
                self.imagen_trabajo.save(self.ruta_guardado_actual)
                messagebox.showinfo("Guardado Exitoso", f"Imagen guardada en:\n{self.ruta_guardado_actual}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar: {e}")
        else:
            self.guardar_imagen_como()

    def guardar_imagen_como(self):
        if not self.imagen_trabajo:
            messagebox.showwarning("Aviso", "Primero debes cargar una imagen para guardar.")
            return
            
        ruta_guardar = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPG", "*.jpg")])
        if ruta_guardar:
            try:
                self.imagen_trabajo.save(ruta_guardar)
                self.ruta_guardado_actual = ruta_guardar
                messagebox.showinfo("Guardado Exitoso", f"Imagen guardada en:\n{ruta_guardar}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar: {e}")

    def procesar_envio_correo(self):
        self.click_boton()
        if not self.enviar_correo_var.get():
            messagebox.showwarning("Aviso", "La casilla de envío de correo está desmarcada.")
            return
            
        destino = self.entry_correo.get().strip()
        patron_email = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not re.match(patron_email, destino):
            messagebox.showerror("Error", "La dirección de correo ingresada no tiene un formato válido.")
            return

        if not self.imagen_trabajo:
            messagebox.showerror("Error", "No hay ninguna imagen procesada para enviar.")
            return

        ruta_temp = "temp_imagen_procesada.png"
        self.imagen_trabajo.save(ruta_temp)

        cuerpo_mensaje = self.text_mensaje.get("1.0", tk.END).strip()

        try:
            msg = MIMEMultipart()
            msg['From'] = REMITENTE_EMAIL
            msg['To'] = destino
            msg['Subject'] = "Imagen Procesada - Proyecto TPL3"

            msg.attach(MIMEText(cuerpo_mensaje, 'plain'))

            with open(ruta_temp, "rb") as adjunto:
                parte = MIMEBase("application", "octet-stream")
                parte.set_payload(adjunto.read())
                encoders.encode_base64(parte)
                parte.add_header("Content-Disposition", f"attachment; filename=imagen_editada.png")
                msg.attach(parte)

            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(REMITENTE_EMAIL, CLAVE_GOOGLE)
            server.sendmail(REMITENTE_EMAIL, destino, msg.as_string())
            server.quit()

            messagebox.showinfo("Éxito", f"Correo enviado exitosamente a {destino}.")

        except Exception as e:
            messagebox.showerror("Error de Envío", f"No se pudo enviar el correo:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = EditorApp(root)
    root.mainloop()