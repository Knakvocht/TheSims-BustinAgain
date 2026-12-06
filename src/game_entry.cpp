#include "game_entry.h"
#include "discord_presence.h"
#include "runtime_bus_bridge.h"
#include "gba_bus.h"
#include <cstdio>

namespace {

constexpr std::uint32_t kSceneIdAddress = 0x03004334;

void update_discord_scene(const gbarecomp::ExtendedViewFrameInfo*) {
    static std::uint32_t previous_scene = 0xFFFFFFFFu;
    auto* bus = gbarecomp::active_bus();
    if (!bus) return;
    const std::uint32_t scene = bus->read32(kSceneIdAddress);
    if (scene == previous_scene) return;
    previous_scene = scene;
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
