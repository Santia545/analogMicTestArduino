const uint8_t micPin = A0;

void setup() {
  pinMode(micPin, INPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(1000000);
}

void loop() {
  int raw = analogRead(micPin);
  Serial.write((uint8_t)(raw >> 2));
}