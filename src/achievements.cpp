#include "achievements.h"
#include <rl_achievements.h>

#include <algorithm>
#include <cstdlib>
#include <cstring>

namespace sims {

namespace {
constexpr std::uint32_t threshold = 50000;
constexpr std::uint32_t maximum = 999999;

// Rev0 menu order, not the order of the draft IDs. The level occupies
// the most significant byte of a little-endian 8.24 word.
constexpr std::uint32_t skill_base = 0x030039E8;
constexpr std::uint32_t social_base = 0x03003960;
constexpr unsigned skill_offset(unsigned index) { return 0x39EB + 4 * index; }
constexpr unsigned relation_offset(unsigned index) { return 0x3989 + 4 * index; }
constexpr unsigned popularity = 30;
constexpr unsigned rival = 31;
constexpr unsigned bigbucks = 4;
constexpr const char* stat_events[] = {
    "skill_cooking", "skill_mechanical", "skill_creativity", "skill_body",
    "skill_logic", "skill_charisma",
    "friend_dusty", "friend_willy", "friend_eddie", "friend_bucki",
    "friend_daddy", "friend_dan", "friend_phil", "friend_ephram",
    "friend_misty", "friend_chet", "friend_salty", "friend_nicki",
    "friend_uncle", "friend_giuseppi", "friend_duane", "friend_daschell",
    "friend_vernon", "friend_mel", "friend_claire", "friend_maximilian",
    "friend_nora", "friend_vera", "friend_hester", "friend_lottie",
    "simvalley_popularity_99", "simvalley_bigbucks_rival"
};
static_assert(sizeof(stat_events) / sizeof(*stat_events) == 32);

int relation(const std::uint8_t* iwram, unsigned index) {
    const int byte = iwram[relation_offset(index)];
    return byte < 128 ? byte : byte - 256;
}

// display_menu_refresh_relation ignores unknown Sims but always divides by 24.
// Check the cached UI value as well, so partially restored records cannot count.
bool popular(const std::uint8_t* iwram) {
    int total = 0;
    for (unsigned i = 0; i < 24; ++i) {
        const int value = relation(iwram, i);
        if (value == -128) continue;
        if (value < -100 || value > 100) return false;
        total += value;
    }
    const int average = iwram[0x3982] | (iwram[0x3983] << 8);
    return average >= 99 && average == total / 24;
}

// Rev0 condition_finish_group / condition_group_complete. Row zero has no
// sixth group; the last row's sixth group is the actual finale.
constexpr unsigned group_counts[] = {5, 6, 6, 6, 6};
constexpr unsigned group_offset(unsigned row, unsigned column) {
    return 0x3950 + 0x444 + 144 * row + 24 * column;
}

constexpr const char* story_events[] = {
    "simvalley_first_goals", "simvalley_chapter_one", "simvalley_chapter_two",
    "simvalley_chapter_three", "simvalley_chapter_four", "simvalley_finale"
};

std::uint32_t word(const std::uint8_t* p) {
    return std::uint32_t(p[0]) | (std::uint32_t(p[1]) << 8) |
           (std::uint32_t(p[2]) << 16) | (std::uint32_t(p[3]) << 24);
}

std::uint32_t balance(const std::uint8_t* iwram) {
    return word(iwram + (AchievementsSession::money_address - 0x03000000u));
}

// Job order is the scene_contact_initialize menu order, not the list order.
constexpr const char* activity_events[] = {
    "job_mower", "job_diving", "job_smoothie", "job_fishing",
    "job_pizza", "job_lab", "job_music", "job_weights",
    "simvalley_llama", "simvalley_ninja_paper", "simvalley_secret_recliner"
};
constexpr unsigned rank_base = 0x4085;
constexpr unsigned job_count = 8;
constexpr unsigned activity_count = sizeof(activity_events) / sizeof(*activity_events);
constexpr unsigned active_inventory = 0x03003AB8; // carried bag (8 slots); 0x03003AB0 is the 50-slot home storage
constexpr unsigned llama = 200, paper = 210, recliner = 82;
constexpr unsigned llama_bit = 1u << 8, paper_bit = 1u << 9, chair_bit = 1u << 10;

// Rev0 THUMB return addresses distinguish successful gameplay transfers
// from restocking, restoring collections and moving furniture at home.
constexpr unsigned checkout = 0x08042A8D;
constexpr unsigned pickup = 0x0802E00F;
constexpr unsigned pet_pickup = 0x0800944B;
constexpr unsigned inserted = 0x0802015D;
constexpr unsigned pay = 0x08042BA3;
constexpr unsigned redraw = 0x08042BA7;
} // namespace

void AchievementsSession::observe_activity(std::uint32_t pc, std::uint32_t arg0,
                                          std::uint32_t arg1, std::uint32_t link,
                                          const std::uint8_t* iwram) {
    auto& a = activity_;
    if (pc == test_promotion) {
        // scene_contact_test_progress writes option+1 only on a successful
        // promotion. The original request identifies the job and starting rank.
        const auto job = word(iwram + 0x4354);
        const bool solo = word(iwram + 0x4370) == 1;
        const bool rank_four = job < job_count && word(iwram + 0x4358) == 3 &&
                               iwram[rank_base + job] == 3;
        a.job = solo && rank_four ? job : job_count;
    } else if (pc == show_promotion) {
        if (a.job < job_count && iwram[rank_base + a.job] == 4) a.earned |= 1u << a.job;
        a.job = job_count;
    } else if (pc == inventory_add) {
        a.item = a.receipt = 0;
        a.charged = false;
        // Require the active player inventory, not the shop's stock or a
        // transfer buffer. Only the normal confirmation path charges money.
        if (arg0 != active_inventory || arg0 != word(iwram + 0x3A40)) return;
        const auto shop = iwram[0x21CC];
        if (link == checkout && ((arg1 == llama && shop == 5) || (arg1 == paper && shop == 11)))
            a.item = arg1;
        else if (link == pet_pickup && arg1 == llama)
            a.item = llama;
        else if (link == pickup && arg1 == recliner && word(iwram + 0x4334) == 43)
            a.item = recliner;
        else
            return;
        if (link == checkout) a.receipt = arg1;
    } else if (pc == inventory_written) {
        // actor_entry_add calls mark_seen only after writing a free slot and
        // incrementing count. Items >148 still call it, but have no seen bit.
        if (a.item && link == inserted && arg0 == 0x03003D4C && arg1 == a.item) {
            if (a.item == recliner) a.earned |= chair_bit;
            if (a.item == llama && !a.receipt) a.earned |= llama_bit;
        } else {
            a.receipt = 0;
        }
        a.item = 0;
    } else if (pc == add_money && a.receipt) {
        const unsigned price = a.receipt == paper ? 813 : 3200;
        const auto before = balance(iwram);
        a.charged = !a.item && link == pay && arg0 == 0u - price &&
                    before >= price && before <= maximum;
        if (a.charged) a.debit_balance = before - price;
        else a.receipt = 0;
    } else if (pc == catalog_build) {
        if (link == redraw && a.charged && balance(iwram) == a.debit_balance)
            a.earned |= a.receipt == paper ? paper_bit : llama_bit;
        a.receipt = 0;
        a.charged = false;
    }
}

void AchievementsSession::flush_activity(const std::uint8_t* iwram) {
    const unsigned fresh = activity_.earned & ~reported_activity_;
    activity_.earned = 0;
    if (!fresh) return;
    for (unsigned i = 0; i < activity_count; ++i) {
        const auto bit = 1u << i;
        if (!(fresh & bit)) continue;
        if (i < job_count && iwram[rank_base + i] != 4) continue;
        if (bit == llama_bit && (iwram[0x3D8D] != 5 || iwram[0x3D8E] != 1)) continue;
        rl_ach_event(activity_events[i]);
        reported_activity_ |= bit;
    }
}

void AchievementsSession::confirm_balance(const std::uint8_t* iwram) {
    if (expected_balance_ && balance(iwram) == expected_balance_) crossed_ = true;
    expected_balance_ = 0;
}

void AchievementsSession::check_story(const std::uint8_t* iwram) {
    if (!pending_groups_) return;
    const auto report = [&](unsigned index) {
        const auto bit = 1u << index;
        if (reported_story_ & bit) return;
        rl_ach_event(story_events[index]);
        reported_story_ |= bit;
    };
    for (unsigned row = 0; row < 5; ++row) {
        const auto pending = (pending_groups_ >> (6 * row)) & 0x3fu;
        if (!pending) continue;
        unsigned complete = 0;
        for (unsigned col = 0; col < group_counts[row]; ++col) {
            if (iwram[group_offset(row, col) + 1] == 1) complete |= 1u << col;
        }
        if (row == 0 && (pending & complete & 1u)) report(0);
        const auto all = (1u << group_counts[row]) - 1;
        if (complete == all && (row != 4 || (pending & (1u << 5)))) report(row + 1);
    }
    pending_groups_ = 0;
}

void AchievementsSession::confirm_stats(const std::uint8_t* iwram) {
    if (!pending_stats_) return;
    for (unsigned i = 0; i < 6; ++i)
        if ((pending_stats_ & (1u << i)) && iwram[skill_offset(i)] == 10)
            confirmed_stats_ |= 1u << i;
    for (unsigned i = 0; i < 24; ++i) {
        const unsigned bit = 1u << (6 + i);
        if ((pending_stats_ & bit) && relation(iwram, i) == 100) confirmed_stats_ |= bit;
    }
    if ((pending_stats_ & (1u << rival)) && relation(iwram, bigbucks) == -100)
        confirmed_stats_ |= 1u << rival;
    if ((pending_stats_ & (1u << popularity)) && popular(iwram))
        confirmed_stats_ |= 1u << popularity;
    pending_stats_ = 0;
}

void AchievementsSession::guest_entry(std::uint32_t pc, std::uint32_t arg0,
                                      const std::uint8_t* iwram, std::uint32_t arg1,
                                      std::uint32_t arg2, std::uint32_t link) {
    if (!initialized_) return;
    if (pc == load_world || pc == new_world) {
        activity_ = {};
        pending_stats_ = confirmed_stats_ = 0;
        pending_groups_ = 0;
        expected_balance_ = 0;
        crossed_ = false;
        world_ready_ = false;
        world_pending_ = true;
        if (pc == load_world) slot_loaded_ = true;
        return;
    }
    if (!world_ready_ || !iwram) return;
    if (pc == test_promotion || pc == show_promotion || pc == inventory_add ||
        pc == inventory_written || pc == catalog_build || pc == add_money)
        observe_activity(pc, arg0, arg1, link, iwram);
    if (pc == train_skill || pc == advance_skill || pc == increment_skill) {
        if (arg0 == skill_base && arg1 < 6 && iwram[skill_offset(arg1)] == 9)
            pending_stats_ |= 1u << arg1;
        return;
    }
    if (pc == write_relation) {
        if (arg0 != social_base || arg1 >= 24) return;
        // A second interaction can change the same record before VBlank.
        confirm_stats(iwram);
        const auto before = relation(iwram, arg1);
        if (before < -100 || before > 100) return;
        if (arg2 == 100 && before < 100) pending_stats_ |= 1u << (6 + arg1);
        if (arg1 == bigbucks && arg2 == std::uint32_t(-100) && before > -100)
            pending_stats_ |= 1u << rival;
        if (arg2 <= 100 && static_cast<int>(arg2) > before && !popular(iwram))
            pending_stats_ |= 1u << popularity;
        return;
    }
    if (pc == finish_group) {
        if (arg0 >= 5 || arg1 >= group_counts[arg0]) return;
        const auto offset = group_offset(arg0, arg1);
        // Entry is before the guest write. Require active, unfinished, then
        // verify the committed flag at the next distinct frame.
        if (iwram[offset] == 1 && iwram[offset + 1] == 0)
            pending_groups_ |= 1u << (6 * arg0 + arg1);
        return;
    }
    if (pc != add_money || reported_ || crossed_) return;
    const auto amount = arg0;
    // The guest clamps a signed addition. A second transaction can spend the
    // earnings before the next VBlank, so check the first result here too.
    confirm_balance(iwram);
    const auto before = balance(iwram);
    if (before <= threshold && amount > threshold - before && amount <= 0x7fffffffu - before)
        expected_balance_ = std::min(maximum, before + amount);
}

AchievementsSession::AchievementsSession(const char* version) : version_(version) {
    const char* session = std::getenv("RL_SESSION");
    const char* test = std::getenv("RL_ACH_TEST");
    enabled_ = (session && *session) || (test && *test);
}

AchievementsSession::~AchievementsSession() {
    if (initialized_) rl_ach_shutdown();
}

std::uint32_t AchievementsSession::read_ram(std::uint32_t address, std::uint8_t* buffer,
                                            std::uint32_t size, void* context) {
    auto& session = *static_cast<AchievementsSession*>(context);
    if (!buffer || size == 0) return 0;
    const std::uint8_t* ram = nullptr;
    std::uint32_t offset = 0;
    std::uint32_t capacity = 0;
    if (address >= 0x02000000u && address < 0x02040000u) {
        ram = session.ewram_;
        offset = address - 0x02000000u;
        capacity = 0x40000u;
    } else if (address >= 0x03000000u && address < 0x03008000u) {
        ram = session.iwram_;
        offset = address - 0x03000000u;
        capacity = 0x8000u;
    }
    if (!ram || size > capacity - offset) return 0;
    std::memcpy(buffer, ram + offset, size);
    return size;
}

void AchievementsSession::frame(std::uint64_t frame_count, std::uint64_t state_epoch,
                               const std::uint8_t* ewram, const std::uint8_t* iwram,
                               const char* casual_reason) {
    if (!enabled_ || !ewram || !iwram) return;
    if (initialized_ && last_frame_ == frame_count && last_epoch_ == state_epoch && !slot_loaded_) return;

    ewram_ = ewram;
    iwram_ = iwram;
    if (!initialized_) {
        rl_ach_set_info("thesims-bustinagain", version_);
        rl_ach_init("gba", &read_ram, this);
        initialized_ = true;
        const char* cheats = std::getenv("GBARECOMP_CHEATS");
        if (cheats && *cheats) rl_ach_casual("cheats");
    }
    if (casual_reason && !host_casual_) {
        rl_ach_casual(casual_reason);
        host_casual_ = true;
    }
    if (last_epoch_ != state_epoch || frame_count < last_frame_) {
        activity_ = {};
        pending_stats_ = confirmed_stats_ = 0;
        pending_groups_ = 0;
        expected_balance_ = 0;
        crossed_ = false;
        world_pending_ = true;
        rl_ach_casual("save_state");
        slot_loaded_ = true;
    }
    if (slot_loaded_) {
        rl_ach_save_loaded();
        slot_loaded_ = false;
    }
    if (world_pending_) {
        world_ready_ = balance(iwram) <= maximum;
        world_pending_ = !world_ready_;
    }
    last_frame_ = frame_count;
    last_epoch_ = state_epoch;
    rl_ach_frame();
    flush_activity(iwram);
    confirm_stats(iwram);
    const auto earned = confirmed_stats_ & ~reported_stats_;
    if (earned) {
        for (unsigned i = 0; i < 32; ++i)
            if (earned & (1u << i)) rl_ach_event(stat_events[i]);
        reported_stats_ |= earned;
    }
    confirmed_stats_ = 0;
    check_story(iwram);
    confirm_balance(iwram);
    if (crossed_ && !reported_) {
        rl_ach_event("simvalley_savings_crossed");
        reported_ = true;
    }
    ewram_ = nullptr;
    iwram_ = nullptr;
}

} // namespace sims
