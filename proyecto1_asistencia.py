import csv
import os
import time
from datetime import datetime

import cv2
import utilidades as u

VENTANA = "Asistencia con reconocimiento facial"
CARPETA_ASISTENCIA = os.path.join(u.CARPETA_BASE, "asistencia")
INTERVALO_RECONOCIMIENTO = 1.0
CONFIRMACIONES = 2

def ruta_csv(fecha):
    return os.path.join(CARPETA_ASISTENCIA, f"asistencia_{fecha}.csv")

def cargar_asistencia(ruta):
    presentes = {}
    if os.path.exists(ruta):
        with open(ruta, newline="", encoding="utf-8-sig") as archivo:
            for fila in csv.DictReader(archivo):
                presentes[fila["nombre"]] = fila["hora"]
    return presentes

def guardar_asistencia(ruta, nombre, fecha, hora):
    archivo_nuevo = not os.path.exists(ruta)
    with open(ruta, "a", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo)
        if archivo_nuevo:
            escritor.writerow(["nombre", "fecha", "hora"])
        escritor.writerow([nombre, fecha, hora])

def mostrar_resumen(registradas, presentes, fecha):
    print("\n" + "=" * 50)
    print(f"RESUMEN DE ASISTENCIA - {fecha}")
    print("=" * 50)
    faltantes = 0
    for nombre in registradas:
        if nombre in presentes:
            print(f"[PRESENTE] {nombre:<20} llego a las {presentes[nombre]}")
        else:
            print(f"[FALTA] {nombre:<20} no asistio")
            faltantes += 1
        if faltantes == 0:
            print("\n Asistencia completa")
        else:
            print(f"\n Faltaron {faltantes} persona(s)")

def main():
    print("=== Asistencia con reconocimiento facial ===")
    registradas = u.personas_registradas()
    if len(registradas) == 0:
        print("No hay personas registradas. Por favor, primero ejecutar python registrar_rostro.py")
        return

    u.preparar_modelos() #Carga el modelo de reconocimiento facial deep_face
    u.preparar_base() #Llama a deep_face
    os.makedirs(CARPETA_ASISTENCIA, exist_ok=True) #Se asegura de que exista la carpeta para guardar archivos

    fecha = datetime.now().strftime("%Y-%m-%d")
    ruta = os.path.join(CARPETA_ASISTENCIA, f"asistencia_{fecha}.csv")
    presentes = cargar_asistencia(ruta)
    conteo = {} #Cuantos registros hay
    personas = [] #Cuantas personas reconocidas hubo en el ultimo analisis
    ultimo_analisis = 0

    camara = u.abrir_camara()
    print("Camara lista. Presiona Q o ESC para terminar. \n")

    while True:
        frame = u.leer_frame(camara)
        if frame is None:
            print("Non se pudo encontrar su camara")
            break

        if time.time() - ultimo_analisis >= INTERVALO_RECONOCIMIENTO:
            ultimo_analisis = time.time()
            personas = u.reconocer_personas(frame)

            for persona in personas:
                nombre = persona["nombre"]
                if nombre in presentes:
                    continue
                conteo[nombre] = conteo.get(nombre, 0) + 1
                if conteo[nombre] >= CONFIRMACIONES:
                    hora = datetime.now().strftime("%H:%M:%S")
                    guardar_asistencia(ruta, nombre, fecha, hora)
                    presentes[nombre] = hora
                    print(f"[ASISTENCIA] {nombre} registrado(a) a las {hora}")

            for persona in personas:
                if persona["nombre"] in presentes:
                    etiqueta, color = f"{persona['nombre']} - Presente", u.VERDE
                else:
                    etiqueta, color = f"{persona['nombre']} - verificando...", u.AMARILLO
                u.dibujar_rostro(frame, persona["x"], persona["y"], persona["w"], persona["h"], 
                                 etiqueta, color)
                total = len([n for n in registradas if n in presentes])
                u.escribir(frame, f"Asistencia {fecha} | Presentes: {total}/{len(registradas)}", 10, 30)
                cv2.imshow(VENTANA, frame)

                if u.tecla_salir(cv2.waitKey(1) & 0xFF):
                    break

            u.cerrar_camara(camara)
            mostrar_resumen(registradas, presentes, fecha)
            if os.path.exists(ruta):
                print(f"Registro guardado en: {ruta}")

        if __name__ == "__main__":
            main()