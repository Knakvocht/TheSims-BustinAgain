#include "game_entry.h"
#include "achievements.h"
#include "discord_presence.h"
#include "runtime_bus_bridge.h"
#include "runtime_arm.h"
#include "gba_bus.h"
#include "frame_timings.h"
#if defined(GBARECOMP_ENABLE_MODS)
#include "mod_runtime.h"
#endif
#include "sims_title_resources.h"
#include <cstdio>
#include <cstdlib>

#ifndef SIMS_ACHIEVEMENTS_VERSION
#define SIMS_ACHIEVEMENTS_VERSION ""
#endif

namespace {

constexpr std::uint32_t kSceneIdAddress = 0x03004334;
constexpr std::uint32_t kMoneyAddress = sims::AchievementsSession::money_address;

// Cheats enabled on the Mods tab bypass GBARECOMP_CHEATS. The committed set is
// fixed before the first frame and written at every frame start.
const char* casual_reason() {
#if defined(GBARECOMP_ENABLE_MODS)
    if (gbarecomp::mod_runtime_committed_cheat_count() > 0) return "mod_cheats";
#endif
    return nullptr;
}

sims::AchievementsSession& achievement_session() {
    static sims::AchievementsSession session(SIMS_ACHIEVEMENTS_VERSION);
    return session;
}

void observe_guest_entry(std::uint32_t pc) {
    using Session = sims::AchievementsSession;
    if (pc != Session::add_money && pc != Session::load_world && pc != Session::new_world &&
        pc != Session::finish_group && pc != Session::train_skill && pc != Session::advance_skill &&
        pc != Session::increment_skill && pc != Session::write_relation &&
        pc != Session::test_promotion && pc != Session::show_promotion &&
        pc != Session::inventory_add && pc != Session::inventory_written &&
        pc != Session::catalog_build) return;
    const auto* bus = gbarecomp::active_bus();
    achievement_session().guest_entry(pc, g_cpu.R[0], bus ? bus->iwram_ptr() : nullptr,
                                      g_cpu.R[1], g_cpu.R[2], g_cpu.R[14]);
}

const char* scene_name(std::uint32_t scene) {
    static constexpr const char* kSceneNames[] = {
        "Outside Nicki's Store", "Outside Biker Bar", "Docks South",
        "Outside Lab", "Outside Clock Tower", "Outside Library", "At the farm",
        "Docks North", "Outside Haunted House", "Imperial Estates Yard",
        "Memorial Park", "Labyrinth", "Outside Diner", "Paradise Island",
        "Outside Waterfront Villa", "Animal Shelter", "Barn Main Area",
        "Barn Behind Truck", "Barn Basement", "Restrooms", "Biker Bar",
        "Paradise Island Home", "Lab", "Clock Tower Floor 1", "Clock Tower Floor 2",
        "Clock Tower Floor 3", "Country Cafe", "Howe's Retail", "Farm House",
        "Farm Yard", "General Store", "Fitness Center Ring Room",
        "Fitness Center Pool Room", "Haunted House Floor 1", "Haunted House Basement",
        "Haunted House Floor 2", "Hospital", "Jail", "Library",
        "Imperial Estates Floor 1", "Imperial Estates Floor 2", "Club Rubb", "Diner",
        "Sewers", "Nicki's Store", "Paradise Island Store", "Waterfront Villa Floor 1",
        "Waterfront Villa Basement", "Waterfront Villa Floor 2", "Waterfront Villa Yard",
    };
    return scene < (sizeof(kSceneNames) / sizeof(kSceneNames[0]))
        ? kSceneNames[scene] : nullptr;
}

void update_discord_scene(const gbarecomp::ExtendedViewFrameInfo* frame) {
    static sims::FrameTimings timings(std::getenv("SIMS_FRAME_TIMINGS"));
    if (frame && timings.enabled()) {
        if (auto* bus = gbarecomp::active_bus())
            timings.record(frame->frame_count, bus->read32(kSceneIdAddress));
    }
    static std::uint32_t candidate_scene = 0xFFFFFFFFu;
    static std::uint32_t reported_scene = 0xFFFFFFFFu;
    static unsigned stable_frames = 0;
    static std::uint64_t last_sample_frame = 0;
    // Scene detection is diagnostic metadata, not gameplay. Read guest RAM
    // only once per second so a map transition never competes with rendering.
    constexpr std::uint64_t kSampleIntervalFrames = 60;
    constexpr unsigned kStableSamples = 2; // approximately two seconds
    if (frame && frame->frame_count < last_sample_frame + kSampleIntervalFrames) return;
    if (frame) last_sample_frame = frame->frame_count;
    auto* bus = gbarecomp::active_bus();
    if (!bus) return;
    const std::uint32_t money = bus->read32(kMoneyAddress);
    char details[64] = {};
    std::snprintf(details, sizeof(details), "Simoleons: %u", money);
    sims::set_discord_details(details);
    const std::uint32_t scene = bus->read32(kSceneIdAddress);
    // The supplied scene table contains IDs 0..49. Other values are temporary
    // boot/transition values and should not be published to Discord.
    if (scene >= 50) {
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
    if (const char* name = scene_name(scene)) sims::set_discord_status(name);
}

void configure_game(gbarecomp::RunOptions& options, bool /*mobile*/) {
    sims::start_discord_presence();
    options.config_dir = std::getenv("SIMS_DATA_DIRECTORY");
    options.prepare_mod_rom_data = &sims::title_resources::prepare;
    options.bios_free_supported = SIMS_BIOS_FREE != 0;
    options.launcher_expose_bios = SIMS_BIOS_FREE == 0;
    options.launcher_expose_widescreen = false;
    // These are title identity and launcher metadata only. Hardware behaviour
    // remains in the shared GBA runtime and generated cartridge code.
    options.builtin_game_name = "The Sims Bustin' Again";
    options.builtin_rom_sha1 =
        "fb5662172fadebf4577f6f6f163741fc041c11e6";
    options.mod_game_id = "sims-bustin-out-us-eu";
    options.launcher_region = "USA/Europe";
    options.launcher_game_config = "game.toml";
    options.extended_view_frame = [](const gbarecomp::ExtendedViewFrameInfo* frame) {
        update_discord_scene(frame);
        auto& achievements = achievement_session();
        if (frame) {
            if (const auto* bus = gbarecomp::active_bus())
                achievements.frame(frame->frame_count, frame->state_epoch,
                                   bus->ewram_ptr(), bus->iwram_ptr(), casual_reason());
            // Leave the runtime's existing debugger/provenance observer intact.
            if (achievements.active() && !g_runtime_fn_entry_hook)
                g_runtime_fn_entry_hook = &observe_guest_entry;
        }
    };
}

}  // namespace

namespace gbarecomp {

GameEntry game_entry() {
    GameEntry entry;
    entry.configure = &configure_game;
    return entry;
}

}  // namespace gbarecomp
