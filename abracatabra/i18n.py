from __future__ import annotations

LANGUAGES = ("en", "es")

SPANISH = {
    "Ready": "Listo",
    "Drop image here": "Arrastra tu imagen",
    "Browse": "Explorar",
    "No image selected": "Ninguna imagen seleccionada",
    "Loading image…": "Cargando imagen…",
    "Fit": "Ajustar",
    "Crop": "Recortar",
    "Fit the entire image with transparent padding": "Ajustar la imagen completa con bordes transparentes",
    "Select a square area by moving and zooming the image": "Selecciona un área cuadrada moviendo y acercando la imagen",
    "Wizard cat": "Gato mago",
    "ICO preview": "Vista previa ICO",
    "Convert to ICO": "Convertir a ICO",
    "Casting spell…": "Conjurando…",
    "Select at least one size": "Selecciona al menos un tamaño",
    "{count} size  ·  1 ICO file": "{count} tamaño  ·  1 archivo ICO",
    "{count} sizes  ·  1 ICO file": "{count} tamaños  ·  1 archivo ICO",
    "Minimize": "Minimizar",
    "Close": "Cerrar",
    "Choose an image": "Seleccionar imagen",
    "Images (*.png *.jpg *.jpeg *.webp *.bmp);;All files (*)": "Imágenes (*.png *.jpg *.jpeg *.webp *.bmp);;Todos los archivos (*)",
    "Save ICO": "Guardar ICO",
    "Windows icon (*.ico)": "Icono de Windows (*.ico)",
    "Replace file?": "¿Reemplazar archivo?",
    "Replace {name}?": "¿Reemplazar {name}?",
    "Yes": "Sí",
    "No": "No",
    "Choose a different output file.": "Selecciona otro archivo de destino.",
    "Casting a spell…": "Lanzando un hechizo…",
    "Saved: {name}": "Guardado: {name}",
    "Image loaded": "Imagen cargada",
    "Original image dimensions": "Dimensiones de la imagen original",
    "Fit: full image preserved": "Ajuste: imagen completa conservada",
    "Preparing crop…": "Preparando recorte…",
    "{side} × {side} px crop": "Recorte de {side} × {side} px",
    "Original: {width} × {height} px": "Original: {width} × {height} px",
    "Crop applied": "Recorte aplicado",
    "Please wait until the current task finishes.": "Espera a que termine la tarea actual.",
    "Crop image": "Recortar imagen",
    "Close crop editor": "Cerrar editor de recorte",
    "Drag to position · Scroll to zoom": "Arrastra para mover · Rueda para acercar",
    "Zoom": "Zoom",
    "Crop zoom": "Zoom del recorte",
    "Square crop. Drag to reposition; scroll to zoom.": "Recorte cuadrado. Arrastra para mover; usa la rueda para acercar.",
    "Reset": "Restablecer",
    "Cancel": "Cancelar",
    "Apply crop": "Aplicar recorte",
    "Awaiting ingredients.": "Esperando ingredientes.",
    "Let's see what we have...": "Veamos qué tenemos...",
    "A worthy ingredient.": "Un ingrediente digno.",
    "Abracatabra!": "¡Abracatabra!",
    "Purrfect. Another masterpiece.": "¡Miauravilloso! Otra obra maestra.",
    "I meant to do that.": "Lo hice a propósito.",
    "Unexpected error.": "Error inesperado.",
    "Image exceeds the 64 MB limit.": "La imagen supera el límite de 64 MB.",
    "Choose a PNG, JPG, WEBP or BMP image.": "Selecciona una imagen PNG, JPG, WEBP o BMP.",
    "Image exceeds the 32 megapixel limit.": "La imagen supera el límite de 32 megapíxeles.",
    "Unable to open this image.": "No se pudo abrir la imagen.",
    "Invalid image size.": "Tamaño de imagen no válido.",
    "Select at least one supported ICO size.": "Selecciona al menos un tamaño ICO compatible.",
    "Unable to save the ICO file. Check the destination and permissions.": "No se pudo guardar el ICO. Revisa el destino y los permisos.",
    "Invalid source dimensions.": "Dimensiones de origen no válidas.",
    "Invalid crop coordinates.": "Coordenadas de recorte no válidas.",
    "Crop dimensions do not match the source image.": "El recorte no coincide con las dimensiones de la imagen original.",
    "Invalid preview size.": "Tamaño de vista previa no válido.",
}


def normalize_language(language):
    code = str(language or "").strip().lower()
    return code if code in LANGUAGES else "en"


def translate(language, source, **values):
    template = SPANISH.get(source, source) if normalize_language(language) == "es" else source
    return template.format(**values) if values else template


def size_summary(language, count):
    if count == 0:
        return translate(language, "Select at least one size")
    template = "{count} size  ·  1 ICO file" if count == 1 else "{count} sizes  ·  1 ICO file"
    return translate(language, template, count=count)


def error_text(language, detail):
    if detail in SPANISH:
        return translate(language, detail)
    return translate(language, "Unexpected error.")
