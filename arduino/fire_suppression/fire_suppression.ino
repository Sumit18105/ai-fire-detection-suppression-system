// ─────────────────────────────────────────────
// fire_suppression.ino
// Upload to Arduino UNO
// Required library: DHT sensor library by Adafruit
// Install via: Arduino IDE → Tools → Manage Libraries → search "DHT sensor"
// ─────────────────────────────────────────────

#include <Servo.h>
#include <DHT.h>

// ── Pin definitions ────────────────────────────────────────────────
#define SMOKE_PIN         A0
#define DHT_PIN           7
#define DHT_TYPE          DHT11

#define PAN_SERVO_PIN     9
#define TILT_SERVO_PIN    10
#define PUMP_RELAY_PIN    8

// Zone relay pins (one per zone)
#define ZONE1_PIN         2
#define ZONE2_PIN         3
#define ZONE3_PIN         4
#define ZONE4_PIN         5

// ── Objects ────────────────────────────────────────────────────────
Servo panServo;
Servo tiltServo;
DHT   dht(DHT_PIN, DHT_TYPE);

// ── State variables ────────────────────────────────────────────────
bool     sprayActive   = false;
int      currentZone   = 0;
unsigned long lastSend = 0;
const    unsigned long SEND_INTERVAL = 500;   // ms

// ── Setup ──────────────────────────────────────────────────────────
void setup() {
    Serial.begin(9600);
    dht.begin();

    panServo.attach(PAN_SERVO_PIN);
    tiltServo.attach(TILT_SERVO_PIN);

    // All relay pins as OUTPUT, relays OFF (HIGH = OFF for active-low modules)
    int relayPins[] = { PUMP_RELAY_PIN, ZONE1_PIN, ZONE2_PIN, ZONE3_PIN, ZONE4_PIN };
    for (int i = 0; i < 5; i++) {
        pinMode(relayPins[i], OUTPUT);
        digitalWrite(relayPins[i], HIGH);
    }

    // Center servos at startup
    panServo.write(90);
    tiltServo.write(60);

    Serial.println("READY");
}

// ── Main loop ──────────────────────────────────────────────────────
void loop() {
    // Handle incoming serial commands
    if (Serial.available() > 0) {
        String cmd = Serial.readStringUntil('\n');
        cmd.trim();
        if (cmd.length() > 0) {
            handleCommand(cmd);
        }
    }

    // Send sensor data every SEND_INTERVAL ms
    unsigned long now = millis();
    if (now - lastSend >= SEND_INTERVAL) {
        sendSensors();
        lastSend = now;
    }
}

// ── Command handler ────────────────────────────────────────────────
void handleCommand(String cmd) {

    // ZONE:n  →  activate zone relay n (1–4)
    if (cmd.startsWith("ZONE:")) {
        int zone = cmd.substring(5).toInt();
        activateZone(zone);
    }

    // AIM:pan,tilt  →  move servos
    else if (cmd.startsWith("AIM:")) {
        String angles   = cmd.substring(4);
        int    comma    = angles.indexOf(',');
        if (comma > 0) {
            int pan  = angles.substring(0, comma).toInt();
            int tilt = angles.substring(comma + 1).toInt();
            panServo.write(constrain(pan,  30, 150));
            tiltServo.write(constrain(tilt, 30,  90));
        }
    }

    // SPRAY  →  turn pump ON
    else if (cmd == "SPRAY") {
        digitalWrite(PUMP_RELAY_PIN, LOW);   // LOW = ON
        sprayActive = true;
    }

    // STOP  →  turn everything OFF, center servos
    else if (cmd == "STOP") {
        digitalWrite(PUMP_RELAY_PIN, HIGH);  // OFF
        sprayActive = false;
        deactivateAllZones();
        panServo.write(90);
        tiltServo.write(60);
    }
}

// ── Zone helpers ───────────────────────────────────────────────────
void activateZone(int zone) {
    deactivateAllZones();
    int pin = zonePin(zone);
    if (pin > 0) {
        digitalWrite(pin, LOW);              // LOW = ON
        currentZone = zone;
    }
}

void deactivateAllZones() {
    digitalWrite(ZONE1_PIN, HIGH);
    digitalWrite(ZONE2_PIN, HIGH);
    digitalWrite(ZONE3_PIN, HIGH);
    digitalWrite(ZONE4_PIN, HIGH);
    currentZone = 0;
}

int zonePin(int zone) {
    switch (zone) {
        case 1: return ZONE1_PIN;
        case 2: return ZONE2_PIN;
        case 3: return ZONE3_PIN;
        case 4: return ZONE4_PIN;
        default: return -1;
    }
}

// ── Send sensor data to PC ─────────────────────────────────────────
void sendSensors() {
    int   smokeVal = analogRead(SMOKE_PIN);
    float temp     = dht.readTemperature();

    if (isnan(temp)) {
        temp = 0.0;
    }

    Serial.print("SENSOR:");
    Serial.print(smokeVal);
    Serial.print(",");
    Serial.println(temp, 1);
}
