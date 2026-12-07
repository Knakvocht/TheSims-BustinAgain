#pragma once

// Opt-in differential-test scheduling. This changes neither guest instructions
// nor replay hashes. Normal launches do not read/write a schedule or defer.
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>

namespace replay_clock_sync {

inline std::uint64_t last_checkpoint_frame = 0;
inline bool have_checkpoint = false;

inline const std::map<std::uint64_t, std::uint64_t>& targets() {
    static const auto values = [] {
        std::map<std::uint64_t, std::uint64_t> result;
        const char* path = std::getenv("SIMS_REPLAY_CLOCK_TARGETS");
        if (!path || !*path) return result;
        std::ifstream input(path);
        std::string header;
        if (!std::getline(input, header) || header != "GBARECOMP_CLOCK_TARGETS 1")
            throw std::runtime_error("Invalid replay clock schedule header");
        std::uint64_t frame = 0, cycles = 0, last_frame = 0, last_cycles = 0;
        std::string line;
        while (std::getline(input, line)) {
            std::istringstream row(line);
            std::string trailing;
            if (!(row >> frame >> cycles) || (row >> trailing))
                throw std::runtime_error("Invalid replay clock schedule row");
            if (frame <= last_frame || cycles < last_cycles || result.size() >= 1000000)
                throw std::runtime_error("Non-monotonic or oversized replay clock schedule");
            result.emplace(frame, cycles);
            last_frame = frame;
            last_cycles = cycles;
        }
        if (!input.eof() || result.empty())
            throw std::runtime_error("Invalid or empty replay clock schedule");
        return result;
    }();
    return values;
}

inline bool ready(std::uint64_t frame, std::uint64_t cycles) {
    const auto& schedule = targets();
    if (schedule.empty()) return true;
    // HALT and the generated prologue can both service one hardware frame.
    // The replay layer discards repeated boundaries; do not constrain them
    // as though they were another recorded checkpoint.
    if (have_checkpoint && frame == last_checkpoint_frame) return true;
    // The initial host boundary loads the recorded checkpoint. It precedes
    // the first frame in that recording and must remain reachable.
    if (frame < schedule.begin()->first) return true;
    const auto target = schedule.find(frame);
    // Missing targets and overshoots must fail, not silently use a new point.
    if (target == schedule.end())
        throw std::runtime_error("Missing frame in replay clock schedule: " + std::to_string(frame));
    if (cycles > target->second)
        throw std::runtime_error("Replay clock target overshot at frame " + std::to_string(frame));
    return cycles == target->second;
}

inline void capture(std::uint64_t frame, std::uint64_t cycles) {
    last_checkpoint_frame = frame;
    have_checkpoint = true;
    static auto output = [] {
        std::ofstream file;
        const char* path = std::getenv("SIMS_REPLAY_CLOCK_CAPTURE");
        if (path && *path) {
            file.open(path);
            if (!file) throw std::runtime_error("Cannot create replay clock schedule");
            file << "GBARECOMP_CLOCK_TARGETS 1\n";
        }
        return file;
    }();
    if (!output.is_open()) return;
    output << frame << ' ' << cycles << '\n';
    output.flush();
    if (!output) throw std::runtime_error("Cannot write replay clock schedule");
}

} // namespace replay_clock_sync
