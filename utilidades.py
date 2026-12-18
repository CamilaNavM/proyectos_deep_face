# Aqui van las funciones que usan los 3 proyectos 
# El reconocimiento facial se logra con la libreria DeepFace y el movimiento de la camara se logra con OpenCV (cv2)

import os
import cv2
import numpy as np
from deepface import DeepFace

# Lineas de configuracion

MODELO = "Facenet512" #Este es el modelo de DeepFace que usaremos
DETECTOR = "opencv" 

CARPETA_BASE = os.path.dirname(os.path.abspath(__file__))
CARPETA_ROSTROS = os.path.join(CARPETA_BASE, "rostros")

# Colores para OpenCv
VERDE = (0, 200, 0)
AMARILLO = (0, 215, 255)
AZUL = (255, 150, 0)
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
TECLA_ESPACIO = 32
TECLA_ESC = 27

# Lineas de codigo para la camara y ventana

def abrir_camara():
    camara = cv2.VideoCapture(0)
    if not camara.isOpened():
        raise RuntimeError("La camara no se pudo abrir")
    return camara

def leer_frame(camara):
    ok, frame = camara.read()
    if not ok:
        return None
    return cv2.flip(frame, 1)

def cerrar_camara(camara):
    camara.release()
    cv2.destroyAllWindows()
    cv2.waitKey(1) 

def tecla_salir(tecla):
    return tecla in (TECLA_ESC, ord("q"), ord("Q"))

def escribir(frame, texto, x, y, color=BLANCO, escala=0.6):
    cv2.putText(frame, texto, (x, y), cv2.FONT_HERSHEY_SIMPLEX, escala, NEGRO, 4)
    cv2.putText(frame, texto, (x, y), cv2.FONT_HERSHEY_COMPLEX, escala, color, 2)

def dibujar_rostro(frame, x, y, w, h, etiqueta, color):
    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
    escribir(frame, etiqueta, x, max(y - 10, 20), color)

# Lineas de codigo DeepFace

def preparar_modelos(edad=False):
    print("Descargando modelo de reconocimiento facial")
    DeepFace.build_model(MODELO)
    if edad:
        print("Cargando modelo")
        DeepFace.build_model_model("Age", task="facial_attribute")

def detectar_rostros(imagen, anti_spoofing=False):
    try:
        return DeepFace.extract_faces(
            img_path=imagen,
            detector_backend=DETECTOR,
            anti_spoofing=anti_spoofing=,
        )
    except ValueError:
        return[]

def personas_registradas():
    if not os.path.isdir(CARPETA_ROSTROS):
        return []
    nombres = []
    for nombre in os.listdir(CARPETA_ROSTROS):
        if os.path.isdir(os.path.join(CARPETA_ROSTROS, nombre)):
                nombres.append(nombre)
    return sorted(nombres)

def reconocer_personas(frame):
    try:
        resultados = DeepFace.find(
            img_path=frame,
            db_path=CARPETA_ROSTROS,
            model_name=MODELO,
            detector_backend=DETECTOR,
            silent=TRUE,
            return_type="dict",
        )
    except ValueError:
        return [] #Si no detecta rostros en la imagen
    personas = []
    for coincidencias in resultados:
        if len(coincidencias) == 0:
            continue
        mejor = coincidencias[0]
        nombre = os.path.basename(os.path.dirname(mejor["identity"]))
        personas.append({
            "nombre": nombre,
            "x": int(mejor["source_x"]),
            "y": int(mejor["source_y"]),
            "w": int(mejor["source_w"]),
            "h": int(mejor["source_h"]),
        })
    return personas

def preparar_base():
    print("Alistando base de datos")
    reconocer_personas(np.zeros((100, 100, 3), dtype=np.uint8))