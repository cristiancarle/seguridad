import cv2
import serial
import time

# --- Configuración ---

# ¡IMPORTANTE! Reemplaza 'COM3' con el puerto serial de tu Arduino
# En Windows, puede ser 'COM3', 'COM4', etc.
# En Linux, suele ser '/dev/ttyACM0' o '/dev/dev/ttyUSB0'
# En macOS, puede ser '/dev/tty.usbmodemXXXX'
try:
    arduino = serial.Serial("COM8", 9600, timeout=1)
    time.sleep(2) # Espera para que la conexión serial se establezca
    print("Conexión serial con Arduino establecida.")
except serial.SerialException:
    print("Error: No se pudo conectar con el Arduino. Verifica el puerto y la conexión.")
    arduino = None

# Cargar los clasificadores Haar Cascade para detección facial y de ojos
# https://github.com/opencv/opencv/tree/master/data/haarcascades
face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier('haarcascade_eye.xml')

# Verifica si los archivos de cascada se cargaron correctamente
if face_cascade.empty() or eye_cascade.empty():
    print("Error: No se pudieron cargar los archivos XML 'haarcascade_frontalface_default.xml' o 'haarcascade_eye.xml'.")
    print("Asegúrate de que estén en la misma carpeta que el script.")
    exit()

# Inicia la captura de video desde la primera cámara disponible
cap = cv2.VideoCapture(0)

# Verifica si la cámara se abrió correctamente
if not cap.isOpened():
    print("Error: No se pudo abrir la cámara.")
    exit()

print("Cámara iniciada. Presiona 'q' para salir.")

# --- Variables de control de tiempo ---
inicio_tiempo_cerrados = None
ojos_cerrados_detectados = False

# --- Funciones de control ---

def enviar_senial(senial):
    """Envía un carácter al Arduino a través del puerto serial."""
    if arduino and arduino.is_open:
        arduino.write(senial.encode('utf-8'))
        print(f"Señal enviada a Arduino: '{senial}'")

# --- Bucle principal ---

while True:
    # Lee un fotograma de la cámara
    ret, frame = cap.read()

    # Si el fotograma no se lee correctamente, sale del bucle
    if not ret:
        break

    # Convierte el fotograma a escala de grises para el procesamiento
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detecta caras en el fotograma
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5, minSize=(30, 30))

    ojos_abiertos = False
    if len(faces) > 0:
    # Si se detecta al menos una cara
        for (x, y, w, h) in faces:
            # Dibuja un rectángulo alrededor de la cara
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

            # Recorta la región de la cara para buscar ojos
            roi_gray = gray[y:y+h, x:x+w]
            roi_color = frame[y:y+h, x:x+w]

            # Detecta ojos dentro de la región de la cara
            eyes = eye_cascade.detectMultiScale(roi_gray, scaleFactor=1.1, minNeighbors=10)

            # Si se detectan 2 ojos, asumimos que están abiertos
            if len(eyes) == 2:
                ojos_abiertos = True
                for (ex, ey, ew, eh) in eyes:
                    cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (0, 255, 0), 2)

    # Lógica de control de tiempo y motor
    if ojos_abiertos:
        enviar_senial('O')
        # Ojos abiertos, enviar 'O' para encender el motor
        cv2.putText(frame, "Ojos Abiertos", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        # Reinicia el contador si se detectan ojos abiertos
        inicio_tiempo_cerrados = None
        ojos_cerrados_detectados = False
    else:
        cv2.putText(frame, "Ojos Cerrados", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        # Si los ojos no están abiertos, inicia o continúa el contador
        if inicio_tiempo_cerrados is None:
            inicio_tiempo_cerrados = time.time()
            
        # Si los ojos han estado cerrados por más de 3 segundos, envía la señal
        if time.time() - inicio_tiempo_cerrados >= 3 and not ojos_cerrados_detectados:
            enviar_senial('C')
            # Ojos cerrados, enviar 'C' para detener el motor
            ojos_cerrados_detectados = True # Asegura que la señal se envíe solo una vez

    # Muestra el fotograma con las detecciones
    cv2.imshow('Deteccion de Ojos', frame)

    # Espera 1 milisegundo y detecta si se presionó la tecla 'q'
    if cv2.waitKey(2) & 0xFF == ord('q'):
        break

# --- Limpieza al salir ---
print("Saliendo...")
cap.release()
cv2.destroyAllWindows()
if arduino:
    arduino.close()
    print("Conexión serial cerrada.")