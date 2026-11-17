# Editor de Imágenes Moderno (TPL3)

Aplicación de escritorio desarrollada en Python para la edición de imágenes, implementación de filtros personalizados, gestión de historial (deshacer/rehacer), efectos de sonido y envío de correos electrónicos con la imagen editada adjunta.

## Características Principales

* **Interfaz Gráfica Moderna (Dark Mode)**: Diseñada con Tkinter utilizando una paleta de colores oscuros para una experiencia visual limpia e intuitiva.

* **Transformaciones y Filtros**:
  * Escala de grises y binarización con umbral personalizable.
  * Rotaciones de imagen y volteos espejo (horizontal y vertical).
  * Ajuste dinámico de parámetros de imagen.

* **Sistema de Historial (Undo / Redo)**: Implementación de pilas para retroceder y avanzar entre los cambios aplicados en tiempo real.

* **Efectos de Sonido**: Integración multimedia mediante Pygame para brindar retroalimentación auditiva al interactuar con las herramientas.

* **Módulo de Correo Electrónico (SMTP)**: Envío automático del archivo editado como adjunto hacia cualquier destinatario mediante autenticación segura con contraseñas de aplicación de Google.

## Tecnologías Utilizadas

* **Python 3.12**
* **Tkinter** (Interfaz gráfica de usuario)
* **Pillow (PIL)** (Procesamiento y manipulación de imágenes)
* **Pygame** (Manejo y reproducción de archivos de audio)
* **smtplib & email** (Protocolo de transferencia de correo)
* **PyInstaller** (Empaquetado de la aplicación en ejecutable independiente)

## Instrucciones de Ejecución (Código Fuente)

Si deseas ejecutar el proyecto directamente desde el entorno de desarrollo:

1. Clona el repositorio o descarga el código fuente:
   ```bash
   git clone https://github.com/TU_USUARIO/TU_REPOSITORIO.git
   cd TU_REPOSITORIO
   ```

2. Instala las dependencias requeridas:
   ```bash
   pip install Pillow pygame
   ```

3. Ejecuta la aplicación:
   ```bash
   python editor.py
   ```

## Versión Ejecutable (.exe / Binario)

Para utilizar la aplicación en Windows o Linux sin necesidad de instalar Python:

1. Dirígete a la sección de Releases en este repositorio.
2. Descarga el archivo comprimido `.zip` correspondiente a la última versión.
3. Extrae el contenido y ejecuta la aplicación (`editor.exe` en Windows o el binario ejecutable en Linux).

## Autor

Proyecto escolar / Trabajo Práctico (TPL3) - Desarrollado por Ismael Canevari.