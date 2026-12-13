// Linux test process for the pinned FluidNC capture build. No controllers,
// networking, emulator library, command-line injection or signal handlers.
#include <chrono>
#include <string>
#include "Arduino.h"
#include "Motors/Servo.h"

const char* grbl_version = "4.x";
const char* git_info = REVISION;
const char* git_url = "OpenPlotter-local-test";
std::string command_line_cmds;
bool continue_after_cmds = true;

extern "C" unsigned long millis() {
    using namespace std::chrono;
    static const auto start = steady_clock::now();
    return duration_cast<milliseconds>(steady_clock::now() - start).count();
}

// Capture has no FreeRTOS software timer implementation. Keep upstream
// RC configuration and homing, omit only the periodic PWM update callback.
void MotorDrivers::Servo::schedule_update(Servo*, uint32_t) {}

int main() {
    setup();
    for (;;) {
        loop();
    }
}
