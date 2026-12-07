#include "replay_clock_sync.h"
#include <iostream>

static void check(bool result) {
    if (!result) throw std::runtime_error("Clock sync contract failed");
}

int main(int argc, char** argv) {
    try {
        const std::string mode = argc > 1 ? argv[1] : "default";
        if (mode == "invalid") {
            bool rejected = false;
            try { replay_clock_sync::ready(1, 100); }
            catch (const std::runtime_error&) { rejected = true; }
            check(rejected);
        } else if (mode == "schedule") {
            check(replay_clock_sync::ready(0, 0)); // bootstrap checkpoint
            check(!replay_clock_sync::ready(1, 99));
            check(replay_clock_sync::ready(1, 100));
            bool rejected = false;
            try { replay_clock_sync::ready(1, 101); }
            catch (const std::runtime_error&) { rejected = true; }
            check(rejected);
            rejected = false;
            try { replay_clock_sync::ready(3, 300); }
            catch (const std::runtime_error&) { rejected = true; }
            check(rejected);
            replay_clock_sync::capture(1, 100);
            check(replay_clock_sync::ready(1, 101)); // duplicate boundary
            check(!replay_clock_sync::ready(2, 199));
            check(replay_clock_sync::ready(2, 200));
        } else {
            check(replay_clock_sync::targets().empty());
            check(replay_clock_sync::ready(654, 183921499));
        }
        std::cout << "Clock sync contract: PASS (" << mode << ")\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
