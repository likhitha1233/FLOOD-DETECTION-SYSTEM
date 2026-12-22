# Hardware: flood sensor node

Arduino sketch: [`flood_node/flood_node.ino`](flood_node/flood_node.ino).
The sketch is copied from `FLOOD-DETECTION-SYSTEM-HARDWARE-` with comments added only.
Behaviour is unchanged.

## Parts actually used

| Part | Details |
| --- | --- |
| Arduino UNO | 1 board |
| Ultrasonic sensors | 3 sensors: TRIG/ECHO on pins 6/7, 8/9 and 10/11 |
| I2C LCD | 16x2 LCD at I2C address 0x27 |
| Buzzer | Pin 5 |
| Serial | 9600 baud |

The sketch also needs the `LiquidCrystal_I2C` library in the Arduino IDE.

## What the sketch does

1. Reads the three ultrasonic distances.
2. If all three distances are below `THRESHOLD` (50 cm), it shows a HIGH risk
   message on the LCD and turns the buzzer on.
3. Otherwise it shows the three distances on the LCD and keeps the buzzer off.
4. It prints the readings to serial and repeats about once per second.

The Python alert rule in `utils/risk.py` matches this rule:
HIGH when all three readings are below the threshold, otherwise LOW.

## Known limitation

The ultrasonic read uses a 25 ms pulse timeout. If no echo is detected, the
sketch returns **999 cm**. That value is not below 50 cm, so the sketch treats
the sensor as safe (LOW). A failed sensor can therefore hide a real high-risk
reading.

The sketch was not run on hardware as part of this repository's checks.

## Planned extensions

See [`docs/planned_extensions.md`](docs/planned_extensions.md) for the second
Arduino and raindrop sensor idea. It is **planned, NOT implemented**, and it is
not in the current sketch.
