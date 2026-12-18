# Codigo para registro de rostros del proyecto 1 y 3

import os
import cv2
import utilidades as u

VENTANA = "Registro de rostro"
FOTOS = 5 

def main():
    print("===Registro de rostros")
    nombre = input("Nombre del usuario. Omitir ñ y acentos: ").strip()
    if nombre == "":
        print("Nombre no valido")
        return

    carpeta = os.path.join(u.CARPETA_ROSTROS, nombre)
    os.makedirs(carpeta, exist_ok=True)

    print("Mire a la camara y presione ESPACIO para tomar la foto.")
    print("Presiona ESQ o Q para salir.")
    camara = u.leer_frame(camara)
    tomadas = 0

    while tomadas < FOTOS:
        frame = u.leer_frame(camara)
        if frame is None:
            print("No se pudo encontrar su camara")
            break

        vista = frame.copy()
        u.escribir(vista, f"{nombre}: {tomadas}/{fotos} fotos", 10, 30)
        u.escribir(vista, "Espacio = foto | ESC = salir", 10, 60, escala=0.5)
        cv2.imshow(VENTANA, vista)

        tecla = cv2.waitKey(1) & 0xFF
        if u.tecla_salir(tecla):
            break
        if tecla == u.TECLA_ESPACIO:
            if len(u.detectar_rostros(frame)) !=1:
                print("No se guardo su foto: No se detecto ningun rostro")
                continue
            tomadas +=1
            cv2.imwrite(os.path.join(carpeta, f"{nombre}_{tomadas}.jpg"), frame)
            print(f"Foto {tomadas}/{FOTOS} guardada.")

        u.cerrar_camara(camara)

        if len(os.listdir(carpeta)) == 0:
            os.rmdir(carpeta)
            print("No se guardo ninguna foto")
        else:
            print(f"Listo: {nombre} quedo registrado(a) en {carpeta}")

        if __name__ == "__main__":
            main()