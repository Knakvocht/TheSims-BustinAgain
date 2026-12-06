#include "game_entry.h"
#include "discord_presence.h"

namespace {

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
}

}  // namespace

namespace gbarecomp {

GameEntry game_entry() {
    GameEntry entry;
    entry.configure = &configure_game;
    return entry;
}

}  // namespace gbarecomp
