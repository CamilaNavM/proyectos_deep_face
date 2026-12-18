# Sistema de inicio de sesion seguro con verificacion facial 

import os 
import time
from datetime import datetime

import cv2
from deepface import DeepFace
import utilidades as u 


VENTANA = "Inicio de sesion"
CARPETA_USUARIOS = os.path.join(u.CARPETA_BASE, "usuarios")
MAX_INTENTOS = 3
SEGUNDOS_BLOQUEO = 30
ANTI_SPOOFING = True #Puede rechazar el rostro real por la iluminacion, recomendado cambiarlo a False si pasa

def ruta_foto(usuario):
    return os.path.join(CARPETA_USUARIOS, usuario + ".jpg")

def tomar_foto(titulo):
    camara = u.abrir_camara()
    foto = None
    while True:
        frame = u.leer_frame(camara)
        if frame is None:
            break
        vista = frame.copy()
        u.escribir(vista, titulo, 10, 30)
        u.escribir(vista, "ESPACIO = capturar | ESC = cancelar", 10, 60, escala=0.5)
        cv2.imshow(VENTANA, vista)

        tecla = cv2.waitKey(1) & 0xFF
        if tecla == u.TECLA_ESPACIO:
            foto = frame
            break
        if u.tecla_salir(tecla):
            break
    u.cerrar_camara(camara)
    return foto

def registrar_usuario():
    usuario = input("Ingresa un nombre de usuario (sin acentos ni ñ): ").strip()
    if usuario == "":
        print("Nombre no valido")
        return
    if os.path.exists(ruta_foto(usuario)):
        print("Usuario ya existente")
        return

    print("Se abrira la camara, mire de frente y precione ESPACIO")
    foto = tomar_foto(f"Registro de {usuario}")
    if foto is None:
        print({"Regsitro cancelado"})
        return
    if len(u.detectar_rostros(foto)) !=1:
        print("No se registro ningun rostro")
        return
    cv2.imwrite(ruta_foto(usuario), foto)
    print(f"Usuario {usuario} registrado correctamente")

def verificar(foto, usuario):
    rostros = u.detectar_rostros(foto, anti_spoofing=ANTI_SPOOFING)
    if len(rostros) != 1:
        print("   Verifique su camara que detecte correctamente su rostro")
        return False
    if ANTI_SPOOFING and not rostros[0]["is_real":]:
        print("Se detecto una posible foto o pantalla")
        return False

    try:
        resultado = DeepFace.verify(
            img1_path=foto,
            img2_path=ruta_foto(usuario),
            model_name=u.MODELO,
            detector_backend=u.DETECTOR,
            silent=True,
        )
    except ValueError:
        print("No se dectecto ningun rostro")
        return False

    print(f"Distancia: {resultado['distance']:.3f}"
          f"(Si es menor que {resultado['threshold']} es la misma persona)")
    return resultado["verified"]

def iniciar_sesion(bloqueos):
    usuario = input("Usuario: ").strip()
    if not os.path.exists(ruta_foto(usuario)):
        print("Usuario no encontrado")
        return
    if time.time() < bloqueos.get(usuario, 0):
        print("Usuario bloqueado por intentos fallidos. Intenta mas tarde.")
        return

    for intento in range(1, MAX_INTENTOS + 1):
        print(f"Intento {usuario}/{MAX_INTENTOS}: Observa a la camara y presiona ESPACIO")
        foto = tomar_foto(f"{usuario} - intento {intento} / {MAX_INTENTOS}")
        if foto is None:
            print("Fallo al iniciar sesion")
            return

        print("Verificando...")
        if verificar(foto, usuario):
            print("\n" + "=" * 50)
            print(f"ACCESO VERIFICADO. Bienvenido {usuario}")
            print("=" * 50)
            print("Inicio de sesion", datetime.now().strftime("%d%m%Y %H:%M:%s"))4
            return
        print("Acceso denegado")
    bloqueos[usuario] = time.time() + SEGUNDOS_BLOQUEO
    print(f"\nHas hecho demasiados intentos. El usuario ha sido bloqueado por {SEGUNDOS_BLOQUEO} segundos")

def main():
    print("===Inicio de sesion con verificacion facial===")
    os.makedirs(CARPETA_USUARIOS, exist_ok=True)
    u.preparar_modelos()
    bloqueos = {}

    while True:
        print("\n MENU ")
        print("1. Registrar usuario")
        print("2. Iniciar sesion")
        print("3. Ver usuarios registrados")
        print("4. Salir")
        opcion = input("Elige la opcion deseada: ").strip()

        if opcion == "1":
            registrar_usuario()
        elif opcion == "2":
            iniciar_sesion(bloqueos)
        elif opcion == "3":
            usuarios = [a[:-4] for a in os.listdir(CARPETA_USUARIOS) if a.endswith(".jpg")]
            print("Usuarios: ", ", ".join(usuarios) if usuarios else "(ninguno)")
        elif opcion == "4":
            print("Hasta luego")
            break
        else:
            print("Opcion no valida")
if __name__ == "__main__":
    main()