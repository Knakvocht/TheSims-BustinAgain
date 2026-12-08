#pragma once

#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>

namespace sims {

// Optional host frame intervals. Includes pacing, rendering and ordinary
// recording overhead; not CPU-only timings or an exact map-load stopwatch.
class FrameTimings {
public:
    explicit FrameTimings(const char* path) {
        if (!path || !*path) return;
        output_.open(path);
        if (!output_) {
            std::fprintf(stderr, "[frame-timings] cannot open CSV: %s\n", path);
            return;
        }
        output_ << "frame,previous_scene,scene,delta_ms,frame_reset\n";
    }

    bool enabled() const { return output_.is_open(); }

    void record(std::uint64_t frame, std::uint32_t scene) {
        if (!enabled() || (have_frame_ && frame == previous_frame_)) return;
        const auto now = std::chrono::steady_clock::now();
        const bool reset = have_frame_ && frame < previous_frame_;
        const double elapsed = have_frame_ && !reset
            ? std::chrono::duration<double, std::milli>(now - previous_time_).count() : 0.0;
        output_ << frame << ',' << previous_scene_ << ',' << scene << ','
                << elapsed << ',' << (reset ? 1 : 0) << '\n';
        if (scene != previous_scene_) output_.flush();
        if (!output_) {
            std::fprintf(stderr, "[frame-timings] CSV write failed; measurement stopped\n");
            output_.close();
        }
        previous_frame_ = frame;
        previous_scene_ = scene;
        previous_time_ = now;
        have_frame_ = true;
    }

private:
    std::ofstream output_;
    bool have_frame_ = false;
    std::uint64_t previous_frame_ = 0;
    std::uint32_t previous_scene_ = 0xFFFFFFFFu;
    std::chrono::steady_clock::time_point previous_time_;
};

} // namespace sims
