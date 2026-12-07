#include <Arduino.h>
#include <string.h>

namespace {
constexpr uint8_t PIN_X = 34;
constexpr uint8_t PIN_Y = 35;
constexpr uint8_t PIN_BUZZER = 23;

// Change these if the joystick module is mounted in another orientation.
constexpr bool SWAP_AXES = false;
constexpr bool INVERT_X = false;
constexpr bool INVERT_Y = false;
constexpr int PRESS_THRESHOLD = 650;
constexpr int RELEASE_THRESHOLD = 350;
constexpr int ADC_MAX = 4095;
constexpr uint32_t SAMPLE_MS = 10;
constexpr uint32_t DEBOUNCE_MS = 28;
constexpr uint32_t LED_TIMEOUT_MS = 5000;
constexpr uint32_t TEST_STEP_MS = 550;
constexpr uint16_t MAX_BEEP_MS = 250;

struct Led {
  uint8_t pin;
  const char* name;
};

// The array order is also the bit order in the LED serial command.
constexpr Led LEDS[] = {
    {13, "YELLOW"}, {14, "RED"}, {18, "BLUE"}, {19, "PINK/WHITE"}, {21, "GREEN"},
};
constexpr uint8_t LED_COUNT = sizeof(LEDS) / sizeof(LEDS[0]);
constexpr uint8_t MAX_LED_MASK = (1u << LED_COUNT) - 1;

struct Button {
  uint8_t pin;
  const char* event;
  bool rawPressed;
  bool stablePressed;
  uint32_t changedAt;
};

Button buttons[] = {
    {25, "START", false, false, 0},
    {26, "ALGO", false, false, 0},
    {32, "SELECT", false, false, 0},
};

int centerX = 0;
int centerY = 0;
bool calibrated = false;
bool joystickArmed = false;
uint8_t neutralSamples = 0;
int lastDirection = -1;
uint32_t lastSampleAt = 0;

uint32_t buzzerStartedAt = 0;
uint16_t buzzerDuration = 0;
bool hostLeds = false;
uint32_t lastLedAt = 0;
bool testing = false;
uint8_t testStep = 0;
uint32_t testStepAt = 0;

char commandBuffer[32];
size_t commandLength = 0;
bool discardCommand = false;
bool watchingInputs = false;
uint32_t lastInputReport = 0;

void reportInputs() {
  Serial.printf("START25=%d ALGO26=%d SW32=%d X34=%d Y35=%d\n",
                digitalRead(25), digitalRead(26), digitalRead(32),
                analogRead(PIN_X), analogRead(PIN_Y));
}

void setLeds(uint8_t mask) {
  for (uint8_t i = 0; i < LED_COUNT; ++i) {
    digitalWrite(LEDS[i].pin, (mask & (1u << i)) ? HIGH : LOW);
  }
}

void setBuzzer(uint16_t duration, uint32_t now) {
  buzzerStartedAt = now;
  buzzerDuration = duration;
  digitalWrite(PIN_BUZZER, duration > 0 ? HIGH : LOW);
}

void outputsOff(uint32_t now) {
  testing = false;
  hostLeds = false;
  setLeds(0);
  setBuzzer(0, now);
}

void showTestStep(uint32_t now) {
  testStepAt = now;
  if (testStep < LED_COUNT) {
    setLeds(1u << testStep);
    Serial.printf("TEST %s GPIO%u\n", LEDS[testStep].name,
                  static_cast<unsigned>(LEDS[testStep].pin));
  } else if (testStep == LED_COUNT) {
    setLeds(0);
    setBuzzer(180, now);
    Serial.println("TEST BUZZER GPIO23");
  } else {
    outputsOff(now);
    Serial.println("TEST DONE");
  }
  ++testStep;
}

int readAxis(uint8_t pin) {
  int sum = 0;
  for (int i = 0; i < 4; ++i) {
    sum += analogRead(pin);
  }
  return sum / 4;
}

void calibrateJoystick() {
  int sumX = 0;
  int sumY = 0;
  constexpr int SAMPLES = 32;
  for (int i = 0; i < SAMPLES; ++i) {
    sumX += analogRead(PIN_X);
    sumY += analogRead(PIN_Y);
    delay(5);
  }

  joystickArmed = false;
  lastDirection = -1;
  neutralSamples = 0;
  int measuredX = sumX / SAMPLES;
  int measuredY = sumY / SAMPLES;
  if (measuredX < PRESS_THRESHOLD || measuredX > ADC_MAX - PRESS_THRESHOLD ||
      measuredY < PRESS_THRESHOLD || measuredY > ADC_MAX - PRESS_THRESHOLD) {
    Serial.println("CAL ERROR. Center the joystick and send CAL.");
    return;
  }

  centerX = measuredX;
  centerY = measuredY;
  calibrated = true;
  Serial.printf("CENTER %d %d\n", centerX, centerY);
}

void pollJoystick(uint32_t now) {
  if (!calibrated || now - lastSampleAt < SAMPLE_MS) return;
  lastSampleAt = now;

  int x = readAxis(PIN_X) - centerX;
  int y = readAxis(PIN_Y) - centerY;
  if (SWAP_AXES) {
    int oldX = x;
    x = y;
    y = oldX;
  }
  if (INVERT_X) x = -x;
  if (INVERT_Y) y = -y;

  int absX = abs(x);
  int absY = abs(y);
  if (absX <= RELEASE_THRESHOLD && absY <= RELEASE_THRESHOLD) {
    if (neutralSamples < 2) ++neutralSamples;
    if (neutralSamples >= 2) {
      joystickArmed = true;
      lastDirection = -1;
    }
    return;
  }
  neutralSamples = 0;
  if (!joystickArmed || (absX < PRESS_THRESHOLD && absY < PRESS_THRESHOLD)) return;
  // When rolling across a diagonal, wait for a clear axis change.
  if (lastDirection >= 0 && abs(absX - absY) < 180) return;
  int direction = absX >= absY ? (x > 0 ? 0 : 1) : (y > 0 ? 2 : 3);
  if (direction == lastDirection) return;
  const char* const moves[] = {"MOVE RIGHT", "MOVE LEFT", "MOVE DOWN", "MOVE UP"};
  Serial.println(moves[direction]);
  lastDirection = direction;
}

void pollButtons(uint32_t now) {
  for (Button& button : buttons) {
    bool pressed = digitalRead(button.pin) == LOW;
    if (pressed != button.rawPressed) {
      button.rawPressed = pressed;
      button.changedAt = now;
    }
    if (pressed != button.stablePressed && now - button.changedAt >= DEBOUNCE_MS) {
      button.stablePressed = pressed;
      if (pressed) Serial.println(button.event);
    }
  }
}

bool readNumber(const char* digits, uint16_t maximum, uint16_t& result) {
  if (*digits == '\0') return false;
  uint16_t value = 0;
  for (; *digits; ++digits) {
    if (*digits < '0' || *digits > '9') return false;
    value = value * 10 + (*digits - '0');
    if (value > maximum) return false;
  }
  result = value;
  return true;
}

void handleCommand(const char* command, uint32_t now) {
  uint16_t value;
  if (strcmp(command, "HELLO") == 0) {
    watchingInputs = false;
    if (testing) outputsOff(now);
    Serial.println("PACMAN 1");
  } else if (strcmp(command, "OFF") == 0) {
    watchingInputs = false;
    outputsOff(now);
  } else if (strcmp(command, "WATCH") == 0) {
    watchingInputs = true;
    lastInputReport = now;
    reportInputs();
  } else if (strcmp(command, "CAL") == 0) {
    setBuzzer(0, now);
    calibrateJoystick();
  } else if (strcmp(command, "TEST") == 0) {
    outputsOff(now);
    testing = true;
    testStep = 0;
    showTestStep(now);
  } else if (strncmp(command, "LED ", 4) == 0 && readNumber(command + 4, MAX_LED_MASK, value)) {
    if (testing) outputsOff(now);
    setLeds(static_cast<uint8_t>(value));
    hostLeds = true;
    lastLedAt = now;
  } else if (strncmp(command, "BEEP ", 5) == 0 && readNumber(command + 5, MAX_BEEP_MS, value)) {
    setBuzzer(value, now);
  }
}

void pollSerial() {
  // Bound work per loop so timers and inputs still run during noisy serial traffic.
  for (uint8_t remaining = 64; remaining > 0 && Serial.available(); --remaining) {
    char character = static_cast<char>(Serial.read());
    if (character == '\n') {
      if (commandLength && !discardCommand) {
        if (commandBuffer[commandLength - 1] == '\r') --commandLength;
        commandBuffer[commandLength] = '\0';
        handleCommand(commandBuffer, millis());
      }
      commandLength = 0;
      discardCommand = false;
    } else if (!discardCommand) {
      bool invalid = character != '\r' && (character < ' ' || character > '~');
      if (invalid || commandLength == sizeof(commandBuffer) - 1) {
        discardCommand = true;
      } else {
        commandBuffer[commandLength++] = character;
      }
    }
  }
}
}  // namespace

void setup() {
  pinMode(PIN_BUZZER, OUTPUT);
  digitalWrite(PIN_BUZZER, LOW);
  for (const Led& led : LEDS) {
    pinMode(led.pin, OUTPUT);
    digitalWrite(led.pin, LOW);
  }
  for (Button& button : buttons) {
    pinMode(button.pin, INPUT_PULLUP);
    button.rawPressed = digitalRead(button.pin) == LOW;
    button.stablePressed = button.rawPressed;
  }

  Serial.begin(115200);
  pinMode(PIN_X, INPUT);
  pinMode(PIN_Y, INPUT);
  analogReadResolution(12);
  analogSetPinAttenuation(PIN_X, ADC_11db);
  analogSetPinAttenuation(PIN_Y, ADC_11db);
  delay(150);
  calibrateJoystick();
  Serial.println("PACMAN 1");
}

void loop() {
  pollSerial();
  uint32_t now = millis();
  if (watchingInputs && now - lastInputReport >= 250) {
    lastInputReport = now;
    reportInputs();
  }
  if (buzzerDuration && now - buzzerStartedAt >= buzzerDuration) setBuzzer(0, now);
  if (hostLeds && now - lastLedAt >= LED_TIMEOUT_MS) {
    hostLeds = false;
    setLeds(0);
  }
  if (testing && now - testStepAt >= TEST_STEP_MS) showTestStep(now);
  pollButtons(now);
  pollJoystick(now);
  delay(1);
}
