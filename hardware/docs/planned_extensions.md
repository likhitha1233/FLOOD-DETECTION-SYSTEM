# Planned extensions (NOT implemented)

Status: **planned, NOT implemented**.

The text below describes an extended design from the original hardware notes
(`flood.txt`). The current sketch (`hardware/flood_node/flood_node.ino`) has
**one** Arduino and **no** raindrop sensor. Do not describe these parts as
present.

## Second Arduino UNO

Two Arduino UNOs were planned:

- **Arduino 1:** reads the ultrasonic sensors and runs the water-level logic.
- **Arduino 2:** reads the raindrop sensor and handles rainfall detection
  independently.

Reason given: separation improves reliability and modularity.

## Raindrop sensor (with LM393 comparator module)

- The sensor plate changes resistance when water drops fall on it.
- The LM393 comparator module converts the change into a digital
  Rain / No Rain output and an analog rain-intensity output.
- The idea is to use rainfall as an early warning signal: even when the water
  level is normal, heavy rainfall suggests possible flooding ahead.

## Planned buzzer rule

In the planned design, the buzzer is activated when:

- all ultrasonic sensors detect a high water level, **AND / OR**
- heavy rainfall is detected by the raindrop sensor.

## Current reality

- The current sketch uses 1 Arduino UNO, 3 ultrasonic sensors, an I2C LCD at
  0x27 and a buzzer on pin 5.
- There is no raindrop sensor, no LM393 comparator and no second Arduino in the
  sketch.
- The current rule is: HIGH only when all three ultrasonic distances are below
  50 cm.
