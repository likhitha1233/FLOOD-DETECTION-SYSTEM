// Flood early-warning sensor node (Arduino UNO).
// Copied from FLOOD-DETECTION-SYSTEM-HARDWARE- with comments added only; behaviour is unchanged.
// Parts: 1 Arduino UNO, 3 ultrasonic sensors (TRIG/ECHO 6/7, 8/9, 10/11),
// I2C LCD at 0x27 (16x2), buzzer on pin 5. Serial at 9600 baud.
// Rule: HIGH when all three distances are below THRESHOLD (50 cm).
// Limitation: pulseIn timeout returns 999 cm when no echo is seen; 999 is not below 50, so it is treated as safe.
// Requires the LiquidCrystal_I2C library in the Arduino IDE.

#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

// -------- Ultrasonic sensor pins --------
#define TRIG1 6
#define ECHO1 7

#define TRIG2 8
#define ECHO2 9

#define TRIG3 10
#define ECHO3 11

#define BUZZER 5
#define THRESHOLD 50   // cm (water level high)

long getDistance(int trigPin, int echoPin) {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  long duration = pulseIn(echoPin, HIGH, 25000);
  if (duration == 0) return 999;  // no echo detected
  return duration * 0.034 / 2;
}

void setup() {
  pinMode(TRIG1, OUTPUT);
  pinMode(ECHO1, INPUT);

  pinMode(TRIG2, OUTPUT);
  pinMode(ECHO2, INPUT);

  pinMode(TRIG3, OUTPUT);
  pinMode(ECHO3, INPUT);

  pinMode(BUZZER, OUTPUT);

  lcd.init();
  lcd.backlight();

  Serial.begin(9600);
}

void loop() {
  long d1 = getDistance(TRIG1, ECHO1);
  delay(50);
  long d2 = getDistance(TRIG2, ECHO2);
  delay(50);
  long d3 = getDistance(TRIG3, ECHO3);

  Serial.print("S1: "); Serial.print(d1);
  Serial.print("  S2: "); Serial.print(d2);
  Serial.print("  S3: "); Serial.println(d3);

  // -------- FLOOD DECISION --------
  if (d1 < THRESHOLD && d2 < THRESHOLD && d3 < THRESHOLD) {
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("Water Level Up");
    lcd.setCursor(0, 1);
    lcd.print("Flood Risk HIGH");

    digitalWrite(BUZZER, HIGH);
  } else {
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("D1:");
    lcd.print(d1);
    lcd.print(" D2:");
    lcd.print(d2);

    lcd.setCursor(0, 1);
    lcd.print("D3:");
    lcd.print(d3);

    digitalWrite(BUZZER, LOW);
  }

  delay(1000);
}