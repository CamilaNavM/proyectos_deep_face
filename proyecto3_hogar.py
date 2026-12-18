# Sistema de reconocimiento facial para hogares inteligentes

import json
import os
import time

import cv2
from deepface import DeepFace

import utilidades as u

VENTANA = "Hogar inteligente"
ARCHIVO_PREFERENCIAS = os.path.join(u.CARPETA_BASE, "preferencias.json")
INTERVALO = 1.5
EDAD_ADULTO = 18

def cargar_preferencias():
    if not os.path.exists(ARCHIVO_PREFERENCIAS):
        return {}
    with open(ARCHIVO_PREFERENCIAS, encoding="utf-8") as archivo:
        return json.load(archivo)

def analizar_rostros(frame):
    try:
        return DeepFace.analyze(
            img_path=frame,
            actions=["age"],
            detector_backend=u.DETECTOR,
            silent=True,
        )
    except ValueError:
        return []

def buscar_nombre(region, conocidos):
    centro_x = region["x"] + region["w"] / 2
    centro_y = region["y"] + region["h"] / 2
    for persona in conocidos:
        dentro_x = persona["x"] <= centro_x <= persona["x"] + persona["w"]
        dentro_y = persona["y"] <= centro_y <= persona["y"] + persona["h"]
        if dentro_x and dentro_y:
            return persona["nombre"]
        return None

def decidir_modo(nombre, edad, preferencias):
    if nombre in preferencias:
        if preferencias[nombre].get("tipo") == "nino":
            return "infantil"
        return "adulto"
    if edad >= EDAD_ADULTO:
        return "adulto"
    return "infantil"

def main():
    print("=== Hogar inteligente con reconocimiento facial ===")
    u.preparar_modelos(edad=True)

    hay_registrados = len(u.personas_registradas()) > 0
    if hay_registrados:
        u.preparar_base()
    else:
        print("No hay integrantes registrados")

    preferencias = cargar_preferencias()
    ya_avisados = set()
    personas = []
    ultimo_analisis = 0 

    camara = u.abrir_camara()
    print("Camara encendida y lista. Presiona Q o ESC para salir. \n")

    while True:
        frame = u.leer_frame(camara)
        if frame is None:
            print("No se pudo leer la camara")
            break

        if time.time() - ultimo_analisis >= INTERVALO:
            ultimo_analisis = time.time()
            rostros = analizar_rostros(frame)
            conocidos = u.reconocer_personas(frame) if (rostros and hay_registrados) else []

            personas = []
            for rostro in rostros:
                region = rostro["region"]
                edad = int(rostro["age"])
                nombre = buscar_nombre(region, conocidos)
                modo = decidir_modo(nombre, edad, preferencias)

                if nombre:
                    etiqueta = f"{nombre} ({modo})"
                    clave = nombre
                else:
                    etiqueta = f"Visitante, edad {edad} ({modo})"
                    clave = f"visitante_{modo}"
                if clave not in ya_avisados:
                    ya_avisados.add(clave)
                    print(f"[HPGAR] Detectado: {etiqueta}")

                personas.append({"region": region, "modo" : modo,
                                 "etiqueta": etiqueta, "conocido": nombre is not None})

        # Para infantiles
        if len(personas) == 0:
            estado = "Esperando a alguien..."
        elif any(p["modo"] == "infantil" for p in personas):
            estado = "Modo del hogar: infantil"
        else:
            estado = "Modo del hogar: adulto"

        for persona in personas:
            if persona["modo"] == "infantil":
                color = u.AZUL
            elif persona["conocido"]:
                color = u.VERDE
            else:
                color = u.AMARILLO
            r = persona["region"]
            u.dibujar_rostro(frame, r["x"], r["y"], r["w"], r["h"], persona["etiqueta"], color)

        u.escribir(frame, estado, 10, 30)
        cv2.imshow(VENTANA, frame)

        if u.tecla_salir(cv2.waitKey(2) & 0xFF):
            break
    
    u.cerrar_camara(camara)
    print("\nPrograma terminado.")

if __name__ == "__main__":
    main()