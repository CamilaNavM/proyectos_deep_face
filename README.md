Tres proyectos de visión por computadora que reconocen rostros en tiempo real con la webcam, usando la librería [DeepFace](https://github.com/serengil/deepface):

| Proyecto | Archivo | ¿Qué hace? |
|---|---|---|
| 1. Asistencia automatizada | `proyecto1_asistencia.py` | Reconoce a las personas registradas, guarda su hora de llegada en un CSV y muestra quién asistió y quién faltó. |
| 2. Inicio de sesión facial | `proyecto2_login.py` | Registra usuarios con su rostro y les permite iniciar sesión sin contraseña. Incluye anti-spoofing y bloqueo por intentos fallidos. |
| 3. Hogar inteligente | `proyecto3_hogar.py` | Reconoce a los integrantes de la casa y decide si el hogar debe estar en modo adulto o infantil. A los visitantes les estima la edad para decidirlo. |

---

## Requisitos

- Python 3.10 o superior. Todas las dependencias tienen versión para Python 3.14.
- Una webcam
- Conexión a internet la primera vez que se ejecuta cada proyecto. DeepFace descarga los modelos en la carpeta `~/.deepface/weights`:
  - Reconocimiento facial (Facenet512): ~95 MB. Lo usan los 3 proyectos.
  - Estimación de edad: ~540 MB. Solo lo usa el proyecto 3.
  - Anti-spoofing (MiniFASNet): ~3.5 MB. Solo lo usa el proyecto 2.

## Instalación

1. Clonar el repositorio y entrar a la carpeta:

   ```bash
   git clone https://github.com/CamilaNavM/proyectos_deep_face.git
   cd proyectos_deep_face
   ```

2. Crea y activa un entorno virtual:

   Windows (PowerShell):
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

   macOS / Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

## Uso
### Paso previo: registrar rostros (proyectos 1 y 3)

```bash
python registrar_rostro.py
```

El programa pide el nombre de la persona y abre la cámara. Presiona ESPACIO para tomar cada foto (son 5). Mueve un poco la cabeza entre fotos para que el sistema aprenda distintos ángulos. Las fotos se guardan en `rostros/<nombre>/`. Repite el registro con cada persona.

> Escribe los nombres sin acentos ni ñ (por ejemplo, `Martin`), porque OpenCV no puede guardar ni leer archivos con esos caracteres en Windows.
>
> El proyecto 2 tiene su propio registro de usuarios dentro de su menú.

### Proyecto 1: Asistencia automatizada

```bash
python proyecto1_asistencia.py
```

- Cada persona registrada que aparece frente a la cámara se marca como presente.
- Para evitar errores, la persona tiene que ser reconocida 2 veces antes de registrar su asistencia.
- La asistencia se guarda en `asistencia/asistencia_AAAA-MM-DD.csv`:

  ```
  nombre,fecha,hora
  Camila,2026-12-14,08:02:15
  ```

- Si el programa se cierra y se vuelve a abrir el mismo día, no duplica las asistencias.
- Al presionar Q o ESC se muestra el resumen con presentes y faltas

### Proyecto 2: Inicio de sesión con verificación facial

```bash
python proyecto2_login.py
```

Menú en la terminal:

1. Registrar usuario: eliges un nombre de usuario y tomas una foto de tu rostro con ESPACIO.
2. Iniciar sesión: escribes tu usuario, se abre la cámara y presionas ESPACIO para verificar tu identidad.
3. Ver usuarios registrados
4. Salir.

Medidas de seguridad:

- Verificación 1 a 1: tu rostro solo se compara con la foto del usuario que escribiste (`DeepFace.verify`).
- Anti-spoofing: DeepFace revisa que el rostro sea real y no una foto impresa o una pantalla.
- Bloqueo: después de 3 intentos fallidos, el usuario se bloquea durante 30 segundos.

### Proyecto 3: Hogar inteligente

```bash
python proyecto3_hogar.py
```

- `DeepFace.analyze` detecta cada rostro y estima su edad; `DeepFace.find` reconoce a los integrantes registrados.
- Si es un integrante que aparece en `preferencias.json`, se usa su tipo (adulto o niño).
- Si es un visitante, o un integrante sin tipo, decide la edad: con 18 años o más le corresponde el modo adulto y si no, el modo infantil.
- Si hay algún niño frente a la cámara, el hogar queda en modo infantil.
- En la ventana se ve cada rostro con su nombre (o "Visitante") y su modo, y en la terminal aparece un aviso la primera vez que aparece cada persona

Indicar el tipo de cada integrante: edita `preferencias.json`. El nombre debe ser igual al de la carpeta en `rostros/`, y `tipo` puede ser `"adulto"` o `"nino"`:

```json
EJEMPLO:
{
  "Camila": { "tipo": "adulto" },
  "Mateo": { "tipo": "nino" }
}
```

---

## ¿Cómo funciona?

1. Detección: DeepFace localiza los rostros en la imagen (detector de OpenCV).
2. Representación: cada rostro se convierte en un vector de 512 números con el modelo Facenet512. Rostros de la misma persona producen vectores parecidos.
3. Comparación: DeepFace mide la distancia entre el vector del rostro de la cámara y los de las fotos registradas. Si la distancia es menor que el umbral del modelo (0.30), es la misma persona.

Hay dos formas de usar esto:

- Identificación (1 a N), en los proyectos 1 y 3: "¿quién de todos los registrados es esta persona?" Se usa `DeepFace.find`, que busca el rostro entre todas las fotos de `rostros/`. La primera vez, DeepFace calcula los vectores de todas las fotos y los guarda en un archivo `.npz` dentro de `rostros/`, para que las siguientes búsquedas sean rápidas.
- Verificación (1 a 1), en el proyecto 2: "¿esta persona es quien dice ser?" Se usa `DeepFace.verify`, que compara la foto de la cámara solo con la del usuario.

Funciones de DeepFace que se usan:

| Función | Uso en el proyecto |
|---|---|
| `DeepFace.find` | Reconocer a las personas registradas (proyectos 1 y 3) |
| `DeepFace.verify` | Verificar la identidad al iniciar sesión (proyecto 2) |
| `DeepFace.extract_faces` | Contar los rostros de una foto y revisar anti-spoofing |
| `DeepFace.analyze` | Estimar la edad (proyecto 3) |
| `DeepFace.build_model` | Cargar los modelos al inicio |

## Estructura del proyecto

```
proyectos_deep_face/
├── README.md
├── requirements.txt
├── utilidades.py             # funciones compartidas (cámara, dibujo, reconocimiento)
├── registrar_rostro.py       # registro de rostros para los proyectos 1 y 3
├── proyecto1_asistencia.py
├── proyecto2_login.py
├── proyecto3_hogar.py
├── preferencias.json         # tipo de cada integrante (proyecto 3)
├── rostros/                  # fotos de las personas registradas (no se suben a GitHub)
├── usuarios/                 # fotos de los usuarios del proyecto 2 (no se suben a GitHub)
└── asistencia/               # archivos CSV de asistencia
```

## Configuración

Al inicio de `utilidades.py` puedes cambiar:

| Variable | Valor por defecto | Descripción |
|---|---|---|
| `MODELO` | `"Facenet512"` | Modelo de reconocimiento de DeepFace |
| `DETECTOR` | `"opencv"` | Detector de rostros |

Si usas una cámara USB, cambia el `0` de `cv2.VideoCapture(0)` por `1` en la función `abrir_camara` de `utilidades.py`.

Cada proyecto también tiene sus propias constantes al inicio del archivo (intervalos, número de intentos, edad mínima de adulto, etc.).

## Solución de problemas

- La cámara no abre: cierra otras apps que la estén usando (Zoom, Teams, Discord) y revisa en Windows *Configuración > Privacidad y seguridad > Cámara* que las apps de escritorio tengan permiso.
- La ventana no se cierra con la X: usa Q o ESC para salir.
- No encuentra las fotos de una persona:** revisa que su nombre no tenga acentos ni ñ.
- Error `The function is not implemented` al abrir la ventana:** quedó instalada la versión de OpenCV sin ventanas. Ejecuta:
  ```bash
  pip install --force-reinstall --no-deps opencv-contrib-python==4.14.0.94
  ```
- La primera ejecución tarda mucho: es normal, DeepFace está descargando los modelos.
- Windows muestra `Una directiva de Control de aplicaciones bloqueó este archivo`: es el *Control inteligente de aplicaciones* de Windows 11, que bloquea archivos de librerías muy recientes. Instala una versión anterior de la librería que aparece en el error.
- El inicio de sesión rechaza tu rostro real por posible suplantación: mejora la iluminación (luz de frente, sin contraluz) o cambia `ANTI_SPOOFING = False` en `proyecto2_login.py`.
- No te reconoce bien: registra más fotos con distinta luz y ángulos, y colócate de frente a la cámara a menos de 1.5 m.

## Privacidad y limitaciones

- Las fotos de rostros son datos biométricos. Se guardan solo en la computadora local y el `.gitignore` evita que se suban al repositorio. Registra únicamente a personas que hayan dado su consentimiento.
- El reconocimiento facial puede equivocarse con mala iluminación, lentes oscuros, cubrebocas o rostros de perfil, y su precisión puede variar entre grupos de personas.
- La estimación de edad es aproximada (puede fallar por varios años), por eso en el proyecto 3 los integrantes registrados pueden indicar su `tipo` en `preferencias.json` en lugar de depender de la edad estimada.

## Autora

Camila Navarro
