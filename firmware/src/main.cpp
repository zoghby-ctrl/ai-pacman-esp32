#include <Arduino.h>

namespace {
constexpr uint8_t JoystickX = 34;
constexpr uint8_t JoystickY = 35;
constexpr uint8_t StartPin = 32;
constexpr uint8_t SelectPin = 33;
constexpr uint8_t PlayLed = 23;
constexpr uint8_t AlgorithmLeds[] = {25, 26, 27, 14};  // BFS, DFS, DLS, UCS
constexpr uint8_t BuzzerPin = 21;

// Match these settings to the actual modules during bench testing.
constexpr bool SwapAxes = false;
constexpr bool InvertX = false;
constexpr bool InvertY = false;
constexpr uint8_t StartActiveLevel = LOW;
constexpr uint8_t SelectActiveLevel = LOW;
constexpr uint8_t BuzzerActiveLevel = HIGH;

constexpr uint32_t InputPeriodMs = 40;
constexpr uint32_t DebounceMs = 30;
constexpr uint32_t HostTimeoutMs = 1000;
constexpr int EnterDeadZone = 520;
constexpr int ExitDeadZone = 380;

struct Button {
    const uint8_t pin;
    const uint8_t activeLevel;
    uint8_t raw = HIGH;
    uint8_t stable = HIGH;
    uint32_t changedAt = 0;
    uint32_t presses = 0;

    Button(uint8_t inputPin, uint8_t pressedLevel)
        : pin(inputPin), activeLevel(pressedLevel) {}

    void begin() {
        pinMode(pin, activeLevel == LOW ? INPUT_PULLUP : INPUT_PULLDOWN);
        raw = stable = digitalRead(pin);
    }

    void poll(uint32_t now) {
        const uint8_t reading = digitalRead(pin);
        if (reading != raw) {
            raw = reading;
            changedAt = now;
        }
        if (raw != stable && now - changedAt >= DebounceMs) {
            stable = raw;
            if (stable == activeLevel) {
                ++presses;
            }
        }
    }
};

Button startButton{StartPin, StartActiveLevel};
Button selectButton{SelectPin, SelectActiveLevel};
int centerX;
int centerY;
char direction = 'N';
char command[48];
size_t commandSize = 0;
bool discardCommand = false;
bool hostSeen = false;
bool buzzerOn = false;
uint32_t lastStateAt = 0;
uint32_t lastInputAt = 0;
uint32_t buzzStartedAt = 0;
uint32_t buzzDuration = 0;

void setBuzzer(bool enabled) {
    buzzerOn = enabled;
    digitalWrite(BuzzerPin, enabled ? BuzzerActiveLevel : !BuzzerActiveLevel);
}

void setLeds(int algorithm, bool playing) {
    digitalWrite(PlayLed, playing ? HIGH : LOW);
    for (int index = 0; index < 4; ++index) {
        digitalWrite(AlgorithmLeds[index], index == algorithm ? HIGH : LOW);
    }
}

char readDirection() {
    int x = analogRead(JoystickX) - centerX;
    int y = analogRead(JoystickY) - centerY;
    if (SwapAxes) {
        const int originalX = x;
        x = y;
        y = originalX;
    }
    if (InvertX) {
        x = -x;
    }
    if (InvertY) {
        y = -y;
    }
    const int deadZone = direction == 'N' ? EnterDeadZone : ExitDeadZone;
    if (max(abs(x), abs(y)) < deadZone) {
        return 'N';
    }
    if (abs(x) >= abs(y)) {
        return x > 0 ? 'R' : 'L';
    }
    return y > 0 ? 'D' : 'U';
}

void applyCommand(uint32_t now) {
    if (commandSize && command[commandSize - 1] == '\r') {
        --commandSize;
    }
    command[commandSize] = '\0';
    if (commandSize == 7 && strncmp(command, "S,1,", 4) == 0
        && command[4] >= '0' && command[4] <= '3' && command[5] == ','
        && (command[6] == '0' || command[6] == '1')) {
        setLeds(command[4] - '0', command[6] == '1');
        hostSeen = true;
        lastStateAt = now;
        return;
    }
    if (!hostSeen || commandSize < 5 || commandSize > 7 || strncmp(command, "B,1,", 4) != 0) {
        return;
    }
    uint32_t duration = 0;
    for (size_t index = 4; index < commandSize; ++index) {
        const char digit = command[index];
        if (digit < '0' || digit > '9') {
            return;
        }
        duration = duration * 10 + digit - '0';
    }
    if (duration >= 1 && duration <= 500) {
        buzzStartedAt = now;
        buzzDuration = duration;
        setBuzzer(true);
    }
}

void readCommands(uint32_t now) {
    for (int remaining = 128; remaining > 0 && Serial.available(); --remaining) {
        const char byte = static_cast<char>(Serial.read());
        if (byte == '\n') {
            if (!discardCommand) {
                applyCommand(now);
            }
            commandSize = 0;
            discardCommand = false;
        } else if (!discardCommand) {
            if (commandSize == sizeof(command) - 1 || byte == '\0') {
                discardCommand = true;
            } else {
                command[commandSize++] = byte;
            }
        }
    }
}
}  // namespace

void setup() {
    Serial.begin(115200);
    startButton.begin();
    selectButton.begin();
    pinMode(PlayLed, OUTPUT);
    for (const uint8_t pin : AlgorithmLeds) {
        pinMode(pin, OUTPUT);
    }
    pinMode(BuzzerPin, OUTPUT);
    setLeds(-1, false);
    setBuzzer(false);

    analogReadResolution(12);
    analogSetPinAttenuation(JoystickX, ADC_11db);
    analogSetPinAttenuation(JoystickY, ADC_11db);
    for (int sample = 0; sample < 32; ++sample) {
        centerX += analogRead(JoystickX);
        centerY += analogRead(JoystickY);
        delay(4);
    }
    centerX /= 32;
    centerY /= 32;
    Serial.println("R,1");
}

void loop() {
    const uint32_t now = millis();
    startButton.poll(now);
    selectButton.poll(now);
    if (hostSeen && now - lastStateAt >= HostTimeoutMs) {
        hostSeen = false;
        setLeds(-1, false);
        setBuzzer(false);
    }
    if (buzzerOn && now - buzzStartedAt >= buzzDuration) {
        setBuzzer(false);
    }
    readCommands(now);
    if (now - lastInputAt >= InputPeriodMs && Serial.availableForWrite() >= 32) {
        lastInputAt = now;
        direction = readDirection();
        Serial.printf("I,1,%c,%lu,%lu\n", direction, static_cast<unsigned long>(startButton.presses),
                      static_cast<unsigned long>(selectButton.presses));
    }
    delay(2);
}
