// Isolated RAM and hooks. No cartridge, account, renderer or save files.
#include "achievements.h"
#include <rl_achievements.h>

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <string_view>
#include <thread>

namespace {
using Session = sims::AchievementsSession;

void put(std::uint8_t* ram, unsigned offset, unsigned value) {
    for (unsigned i = 0; i < 4; ++i) ram[offset + i] = value >> (8 * i);
}

// Each fixture produces the same RAM postcondition with and without a
// gameplay call. The latter is a negative control for loading a rich slot.
void transition(Session& session, std::uint8_t* ram, unsigned id, bool live) {
    std::fill_n(ram, 0x8000, 0);
    auto call = [&](unsigned pc, unsigned r0 = 0, unsigned r1 = 0,
                    unsigned r2 = 0, unsigned lr = 0) {
        if (live) session.guest_entry(pc, r0, ram, r1, r2, lr);
    };
    if (id <= 6) {
        const unsigned row = id == 1 ? 0 : id - 2;
        const unsigned last = id == 1 ? 0 : row == 0 ? 4 : 5;
        const auto start = 0x3D94 + 144 * row;
        for (unsigned col = 0; col <= last; ++col) {
            ram[start + 24 * col] = 1;
            ram[start + 24 * col + 1] = col < last;
        }
        call(Session::finish_group, row, last);
        ram[start + 24 * last + 1] = 1;
    } else if (id <= 12) {
        const unsigned slot = id - 7;
        ram[0x39EB + 4 * slot] = 9;
        call(Session::train_skill, 0x030039E8, slot);
        ram[0x39EB + 4 * slot] = 10;
    } else if (id <= 38) {
        const unsigned npc = id == 38 ? 4 : id == 37 ? 23 : id - 13;
        const int target = id == 38 ? -100 : id == 37 ? 76 : 100;
        if (id == 37) {
            for (unsigned i = 0; i < 23; ++i) ram[0x3989 + 4 * i] = 100;
            ram[0x3982] = 98;
        }
        ram[0x3989 + 4 * npc] = target < 0 ? -99 : target - 1;
        call(Session::write_relation, 0x03003960, npc, target);
        ram[0x3989 + 4 * npc] = target;
        if (id == 37) ram[0x3982] = 99;
    } else if (id == 39) {
        put(ram, 0x3954, 50000);
        call(Session::add_money, 1);
        put(ram, 0x3954, 50001);
    } else if (id >= 41 && id <= 48) {
        constexpr unsigned jobs[] = {0, 2, 7, 3, 6, 4, 1, 5};
        const auto job = jobs[id - 41];
        put(ram, 0x4354, job);
        put(ram, 0x4358, 3);
        put(ram, 0x4370, 1);
        ram[0x4085 + job] = 3;
        call(Session::test_promotion);
        ram[0x4085 + job] = 4;
        call(Session::show_promotion);
    } else {
        const unsigned kind = id == 40 ? 200 : id == 49 ? 210 : 82;
        put(ram, 0x3a40, 0x03003ab0);
        put(ram, 0x4334, 43);
        ram[0x21cc] = id == 40 ? 5 : 11;
        call(Session::inventory_add, 0x03003ab0, kind, 0, id == 50 ? 0x0802E00F : 0x08042A8D);
        call(Session::inventory_written, 0x03003D4C, kind, 0, 0x0802015D);
        if (id == 50) return;
        if (id == 40) {
            ram[0x3D8D] = 5;
            ram[0x3D8E] = 1;
        }
        const unsigned cost = id == 40 ? 3200 : 813;
        put(ram, 0x3954, 10000);
        call(Session::add_money, 0u - cost, 0, 0, 0x08042BA3);
        put(ram, 0x3954, 10000 - cost);
        call(Session::catalog_build, 0, 0, 0, 0x08042BA7);
    }
}
} // namespace

int run_matrix(Session& session, std::string_view scenario, std::uint8_t* ewram,
               std::uint8_t* ram) {
    std::uint64_t frame = 10000, epoch = 0;
    auto tick = [&]() {
        session.frame(frame, epoch, ewram, ram);
        session.frame(frame, epoch, ewram, ram); // Duplicate host callback.
        ++frame;
    };
    const auto connected = [&](bool desired) {
        auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(8);
        while (rl_ach_connected() != desired && std::chrono::steady_clock::now() < deadline) {
            tick();
            std::this_thread::sleep_for(std::chrono::milliseconds(5));
        }
        return rl_ach_connected() == desired;
    };
    const auto reset = [&](unsigned pc) {
        session.guest_entry(pc, 0, ram);
        std::fill_n(ram, 0x8000, 0);
        tick();
    };
    const auto collect = [&](bool live) {
        for (unsigned id = 1; id <= 50; ++id) {
            transition(session, ram, id, live);
            tick();
        }
    };
    collect(true); // Boot noise before world initialization.
    reset(Session::new_world);
    collect(false); // Completed values alone are insufficient.
    if (scenario == "matrix_load") {
        for (unsigned id = 1; id <= 50; ++id) {
            transition(session, ram, id, true);
            session.guest_entry(Session::load_world, 0, ram);
            tick(); // Cancel each pending candidate, retaining its achieved RAM.
            tick();
            transition(session, ram, id, true);
            reset(Session::new_world);
            transition(session, ram, id, true);
            ++epoch;
            frame = 0;
            tick();
        }
        session.guest_entry(Session::load_world, 0, ram);
        tick();
        collect(true); // Every fixture must still arm after the isolated restores.
    } else if (scenario == "matrix_reconnect") {
        if (!connected(false)) return 11;
        collect(true);
        if (!connected(true)) return 12;
        for (unsigned i = 0; i < 40; ++i) {
            tick();
            std::this_thread::sleep_for(std::chrono::milliseconds(5));
        }
    } else if (scenario == "matrix_rewind") {
        session.frame(0, epoch, ewram, ram);
        frame = 1;
        collect(true);
    } else if (scenario == "matrix_slot") {
        reset(Session::load_world);
        collect(false);
        collect(true);
    } else if (scenario == "matrix_restart") {
        reset(Session::load_world);
        collect(false);
        return 0;
    } else if (scenario == "matrix_clean" || scenario == "matrix_cheats" ||
               scenario == "matrix_mod_cheats") {
        collect(true);
    } else {
        return 13;
    }
    collect(true);
    reset(Session::load_world);
    collect(false);
    reset(Session::new_world);
    collect(true);
    return 0;
}
