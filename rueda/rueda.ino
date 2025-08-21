// Define el pin donde está conectado el motor
const int ledPin = 13; 

void setup() {
  // Configura el pin del motor como salida
  pinMode(ledPin, OUTPUT);
  // Inicia la comunicación serial a 9600 baudios
  Serial.begin(9600);
  Serial.println("Arduino listo para recibir comandos.");
}

void loop() {
  // Verifica si hay datos disponibles para leer desde el puerto serial
  if (Serial.available() > 0) {
    char comando = Serial.read(); // Lee el carácter recibido

    if (comando == 'O') {
      // Si el comando es 'O' (Open/Abierto), enciende el motor
      digitalWrite(ledPin, HIGH);
      Serial.println("Comando 'O' recibido. Motor encendido.");
    } else if (comando == 'C') {
      // Si el comando es 'C' (Closed/Cerrado), apaga el motor
      digitalWrite(ledPin, LOW);
      Serial.println("Comando 'C' recibido. Motor apagado.");
    }
  }
}