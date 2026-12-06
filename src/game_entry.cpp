#include "game_entry.h"
#include "discord_presence.h"
#include "runtime_bus_bridge.h"
#include "gba_bus.h"
#include <cstdio>

namespace {

constexpr std::uint32_t kSceneIdAddress = 0x03004334;

const char* scene_name(std::uint32_t scene) {
    // Scene 6 is the first stable story location in the supplied USA/Europe
    // rev0 flow: Uncle Hayseed's farm. Other IDs stay numeric until confirmed
    // from live transitions instead of being guessed.
    if (scene == 6) return "At the farm";
    return nullptr;
}

void update_discord_scene(const gbarecomp::ExtendedViewFrameInfo* frame) {
    static std::uint32_t candidate_scene = 0xFFFFFFFFu;
    static std::uint32_t reported_scene = 0xFFFFFFFFu;
    static unsigned stable_frames = 0;
    static std::uint64_t last_sample_frame = 0;
    // Scene detection is diagnostic metadata, not gameplay. Read guest RAM
    // only once per second so a map transition never competes with rendering.
    constexpr std::uint64_t kSampleIntervalFrames = 60;
    constexpr unsigned kStableSamples = 8; // approximately two seconds
    if (frame && frame->frame_count < last_sample_frame + kSampleIntervalFrames) return;
    if (frame) last_sample_frame = frame->frame_count;
    auto* bus = gbarecomp::active_bus();
    if (!bus) return;
    const std::uint32_t scene = bus->read32(kSceneIdAddress);
    // The title writes temporary scene values during boot and transitions.
    // Story locations are currently bounded to the 0..14 scene table in the
    // reviewed decompilation; ignore startup/transition values outside it.
    if (scene > 14) {
        candidate_scene = 0xFFFFFFFFu;
        stable_frames = 0;
        return;
    }
    if (scene != candidate_scene) {
        candidate_scene = scene;
        stable_frames = 0;
        return;
    }
    if (stable_frames < kStableSamples) ++stable_frames;
    if (stable_frames < kStableSamples || scene == reported_scene) return;
    reported_scene = scene;
    if (const char* name = scene_name(scene)) {
        sims::set_discord_status(name);
        return;
    }
    char status[64] = {};
    std::snprintf(status, sizeof(status), "At scene %u", scene);
    sims::set_discord_status(status);
}

void configure_game(gbarecomp::RunOptions& options, bool /*mobile*/) {
    sims::start_discord_presence();
    // These are title identity and launcher metadata only. Hardware behaviour
    // remains in the shared GBA runtime and generated cartridge code.
    options.builtin_game_name = "The Sims: Bustin' Out (USA/Europe)";
    options.builtin_rom_sha1 =
        "fb5662172fadebf4577f6f6f163741fc041c11e6";
    options.mod_game_id = "sims-bustin-out-us-eu";
    options.launcher_region = "USA/Europe";
    options.launcher_game_config = "game.toml";
    options.extended_view_frame = &update_discord_scene;
}

}  // namespace

namespace gbarecomp {

GameEntry game_entry() {
    GameEntry entry;
    entry.configure = &configure_game;
    return entry;
}

}  // namespace gbarecomp
