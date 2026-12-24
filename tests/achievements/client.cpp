#include "achievements.h"
#include <rl_achievements.h>

#include <array>
#include <chrono>
#include <cstdlib>
#include <thread>
#include <string_view>

int run_matrix(sims::AchievementsSession& session, std::string_view scenario,
               std::uint8_t* ewram, std::uint8_t* iwram);

int main() {
    std::array<std::uint8_t, 0x40000> ewram{};
    std::array<std::uint8_t, 0x8000> iwram{};
    ewram[0] = 0x12;
    ewram[1] = 0x34;
    iwram.back() = 0xAB;

    sims::AchievementsSession session("0.2.0-phase1-test");
    if (!std::getenv("RL_SESSION")) {
        session.frame(0, 0, ewram.data(), iwram.data());
        return session.active() || rl_ach_connected() ? 1 : 0;
    }

    if (const char* scenario = std::getenv("SIMS_ACH_CASE")) {
        using Session = sims::AchievementsSession;
        const auto money = [&](std::uint32_t value) {
            for (unsigned i = 0; i < 4; ++i)
                iwram[0x3954 + i] = static_cast<std::uint8_t>(value >> (8 * i));
        };
        std::uint64_t frame = 0, epoch = 0;
        const char* casual = std::string_view(scenario) == "matrix_mod_cheats" ? "mod_cheats" : nullptr;
        auto tick = [&]() {
            session.frame(frame++, epoch, ewram.data(), iwram.data(), casual);
            std::this_thread::sleep_for(std::chrono::milliseconds(4));
        };
        const auto until = [&](auto ready) {
            const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(7);
            while (!ready() && std::chrono::steady_clock::now() < deadline) tick();
            return ready();
        };
        auto enter = [&](std::uint32_t pc, std::uint32_t arg = 0) {
            session.guest_entry(pc, arg, iwram.data());
        };
        const auto transaction = [&](int delta, std::uint32_t result) {
            enter(Session::add_money, delta);
            money(result);
            tick();
        };
        money(80000); // An already-rich boot is not an earning.
        if (!until(rl_ach_quiet_toasts)) return 2;
        if (std::string_view(scenario).substr(0, 7) == "matrix_")
            return run_matrix(session, scenario, ewram.data(), iwram.data());
        if (std::string_view(scenario) == "activities" ||
            std::string_view(scenario) == "activities_restart") {
            const auto put = [&](unsigned offset, unsigned value) {
                for (unsigned i = 0; i < 4; ++i)
                    iwram[offset + i] = static_cast<std::uint8_t>(value >> (8 * i));
            };
            const auto job = [&](unsigned index, unsigned option) {
                put(0x4354, index);
                put(0x4358, option);
                enter(0x080290F8);
            };
            const auto bag = 0x03003AB0u;
            const auto add = [&](unsigned kind, unsigned caller, unsigned destination = 0x03003AB0u) {
                session.guest_entry(0x080200C8, destination, iwram.data(), kind, 0, caller);
            };
            const auto commit = [&](unsigned kind) {
                session.guest_entry(0x0800EB48, 0x03003D4C, iwram.data(), kind, 0, 0x0802015D);
            };
            const auto buy = [&](unsigned kind, unsigned shop, unsigned price, bool success) {
                iwram[0x21cc] = shop;
                money(10000);
                add(kind, 0x08042A8D);
                if (success) commit(kind);
                session.guest_entry(Session::add_money, 0u - price, iwram.data(), 0, 0, 0x08042BA3);
                money(10000 - price);
                session.guest_entry(0x080430A4, 0, iwram.data(), 0, 0, 0x08042BA7);
                tick();
            };
            const auto rich_slot = [&]() {
                enter(Session::load_world);
                put(0x3a40, bag);
                put(0x4370, 1);
                iwram[0x3d8d] = 5;
                iwram[0x3d8e] = 1;
                for (unsigned i = 0; i < 8; ++i) iwram[0x4085 + i] = 4;
                tick();
            };
            rich_slot();
            job(0, 4);
            enter(Session::show_promotion);
            add(82, 0x08020677); // Collection restore.
            commit(82);
            tick();
            if (std::string_view(scenario) == "activities_restart") return 0;
            job(8, 3);
            enter(Session::show_promotion);
            iwram[0x4085] = 2;
            job(0, 2);
            iwram[0x4085] = 3;
            enter(Session::show_promotion);
            tick();
            job(0, 3);
            enter(Session::show_promotion); // No rank change.
            tick();
            job(0, 3);
            iwram[0x4085] = 4;
            tick(); // Without a completion screen a RAM change is insufficient.
            iwram[0x4085] = 3;
            put(0x4370, 10); // Linked session.
            job(0, 3);
            iwram[0x4085] = 4;
            enter(Session::show_promotion);
            tick();
            put(0x4370, 1);
            iwram[0x4085] = 3;
            job(0, 3);
            iwram[0x4085] = 4;
            rich_slot(); // A pending promotion may not cross a load.
            enter(Session::show_promotion);
            tick();
            put(0x4334, 43);
            add(81, 0x0802E00F);
            commit(81);
            add(82, 0x0802E00F, 0x03003A88); // Wrong destination.
            commit(82);
            put(0x4334, 28);
            add(82, 0x0802E00F); // Moving a chair at home.
            commit(82);
            put(0x4334, 43);
            add(82, 0x0802E00F); // Full bag: no commit.
            tick();
            buy(211, 11, 813, true);
            buy(210, 11, 813, false);
            buy(210, 13, 813, true);
            buy(210, 11, 812, true);
            buy(199, 5, 3200, true);
            buy(200, 5, 3200, false);
            iwram[0x21cc] = 11;
            add(210, 0x08042A8D);
            commit(210);
            enter(Session::load_world);
            tick();
            session.guest_entry(Session::add_money, 0u - 813, iwram.data(), 0, 0, 0x08042BA3);
            money(9187);
            session.guest_entry(0x080430A4, 0, iwram.data(), 0, 0, 0x08042BA7);
            tick(); // No receipt may survive the load.
            iwram[0x3d8e] = 0;
            buy(200, 5, 3200, true); // Missing pet ownership flag.
            add(82, 0x0802E00F);
            commit(82);
            ++epoch;
            frame = 0;
            tick(); // Cancel an unreported pickup.
            if (!until([] { return !rl_ach_connected(); })) return 9;
            for (unsigned i = 0; i < 8; ++i) {
                iwram[0x4085 + i] = 3;
                job(i, 3);
                tick();
                iwram[0x4085 + i] = 4;
                enter(Session::show_promotion);
                tick();
                enter(Session::show_promotion);
                tick();
            }
            if (!until(rl_ach_connected)) return 10;
            for (unsigned i = 0; i < 30; ++i) tick();
            iwram[0x3d8d] = 5;
            iwram[0x3d8e] = 1;
            buy(200, 5, 3200, true);
            buy(210, 11, 813, true);
            put(0x4334, 43);
            add(82, 0x0802E00F);
            commit(82);
            tick();
            rich_slot();
            buy(210, 11, 813, true);
            add(200, 0x0800944B);
            commit(200);
            tick();
            add(82, 0x0802E00F);
            commit(82);
            tick();
            iwram[0x4085] = 3;
            job(0, 3);
            iwram[0x4085] = 4;
            enter(Session::show_promotion);
            tick();
            return 0;
        }
        if (std::string_view(scenario) == "stats" || std::string_view(scenario) == "stats_restart") {
            // Fixtures follow menu order, using only private local arrays.
            const auto skill = [&](unsigned slot, int level) { iwram[0x39eb + slot * 4] = level; };
            const auto score = [&](unsigned npc, int value) { iwram[0x3989 + npc * 4] = value; };
            const auto update = [&](unsigned npc, int value) {
                session.guest_entry(0x08035FA8, 0x03003960, iwram.data(), npc, value);
                score(npc, value);
                int sum = 0;
                for (int i = 0; i < 24; ++i) {
                    int byte = iwram[0x3989 + i * 4];
                    if (byte != 128) sum += byte >= 128 ? byte - 256 : byte;
                }
                iwram[0x3982] = static_cast<std::uint8_t>(sum / 24);
                iwram[0x3983] = sum < -23 ? 255 : 0;
            };
            auto train = [&](unsigned slot, unsigned pc = 0x0803D02C) {
                session.guest_entry(pc, 0x030039e8, iwram.data(), slot);
            };
            enter(Session::load_world);
            for (int i = 0; i < 6; ++i) skill(i, 10);
            for (int i = 0; i < 24; ++i) score(i, 100);
            iwram[0x3982] = 100;
            tick();
            train(0);
            update(0, 100);
            tick();
            if (std::string_view(scenario) == "stats_restart") return 0;

            enter(Session::new_world);
            iwram.fill(0);
            tick();
            skill(0, 9);
            train(6);
            session.guest_entry(0x0803D02C, 0x030039e0, iwram.data(), 0);
            skill(0, 10);
            score(0, -128);
            update(0, 100);
            session.guest_entry(0x08035FA8, 0x03003960, iwram.data(), 24, 100);
            session.guest_entry(0x08035FA8, 0x03003961, iwram.data(), 1, 100);
            score(1, 100);
            tick();
            skill(0, 9);
            train(0);
            skill(0, 9);
            score(4, -99);
            update(4, -99);
            tick();
            train(0);
            update(4, -100);
            skill(0, 10);
            enter(Session::load_world);
            tick(); // Pending candidates must not survive a slot change.
            skill(0, 9);
            train(0);
            skill(0, 10);
            score(0, 99);
            update(0, 100);
            ++epoch;
            frame = 0;
            tick();
            if (!until([] { return !rl_ach_connected(); })) return 7;

            for (unsigned i = 0; i < 6; ++i) {
                skill(i, 9);
                iwram[0x39ea + 4 * i] = 255; // Fractional progress is not a level.
                train(i, i % 2 ? 0x0803D0E8 : 0x0803D02C);
                tick();
                train(i, i % 2 ? 0x0803D0E8 : 0x0803D02C);
                skill(i, 10);
                tick();
                train(i);
                tick();
            }
            if (!until(rl_ach_connected)) return 8;
            for (int i = 0; i < 30; ++i) tick();
            for (int i = 0; i < 24; ++i) score(i, 0);
            score(3, -99);
            update(3, -100); // Wrong NPC for the rival achievement.
            tick();
            score(4, -99);
            update(4, -100);
            tick();
            for (unsigned i = 0; i < 23; ++i) {
                score(i, 99);
                update(i, 100);
                tick();
                update(i, 100);
                tick();
            }
            score(23, -128);
            tick();
            score(23, 74);
            update(23, 75); // 2375 / 24 = 98.
            tick();
            enter(Session::load_world);
            tick();
            update(23, 76); // 2376 / 24 = 99 before Lottie's friendship maxes.
            tick();
            update(23, 100);
            tick();
            update(23, 75);
            update(23, 76);
            tick();
            enter(Session::load_world);
            tick();
            return 0;
        }
        if (std::string_view(scenario) == "story" || std::string_view(scenario) == "story_restart") {
            // Independent rev0 fixture layout. No cartridge or save input.
            auto group = [&](unsigned row, unsigned col, unsigned char done) {
                const auto offset = 0x3D94 + 144 * row + 24 * col;
                iwram[offset] = 1;
                iwram[offset + 1] = done;
            };
            auto finish = [&](unsigned row, unsigned col) {
                session.guest_entry(0x0802A3C8, row, iwram.data(), col);
                group(row, col, 1);
            };
            auto completed_slot = [&]() {
                enter(Session::load_world);
                for (unsigned row = 0; row < 5; ++row)
                    for (unsigned col = 0; col < (row ? 6u : 5u); ++col)
                        group(row, col, 1);
                tick();
            };
            finish(0, 0); // Boot noise.
            tick();
            completed_slot();
            finish(4, 5); // Already complete.
            tick();
            if (std::string_view(scenario) == "story_restart") return 0;
            enter(Session::new_world);
            iwram.fill(0);
            tick();
            session.guest_entry(Session::finish_group, 5, iwram.data(), 0);
            session.guest_entry(Session::finish_group, 0, iwram.data(), 5);
            session.guest_entry(Session::finish_group, 4, iwram.data(), 0xffffffffu);
            finish(0, 0); // Inactive.
            tick();
            group(0, 0, 0);
            enter(Session::finish_group); // No completion write.
            tick();
            finish(0, 0);
            completed_slot(); // Cancel an unconfirmed transition.
            enter(Session::new_world);
            iwram.fill(0);
            group(0, 0, 0);
            tick();
            finish(0, 0);
            ++epoch;
            frame = 0;
            tick(); // Restore before confirmation.
            if (!until([] { return !rl_ach_connected(); })) return 5;
            for (unsigned row = 0; row < 5; ++row) {
                const unsigned count = row == 0 ? 5 : 6;
                for (unsigned col = 0; col < count; ++col) group(row, col, 0);
                if (row == 0) {
                    finish(0, 0);
                    tick();
                    finish(0, 0);
                    tick();
                }
                // The fifth group may be completed before the fourth.
                for (unsigned col : {1u, 2u, 4u, 3u}) finish(row, col);
                if (row) finish(row, 0);
                tick();
                if (row) {
                    group(row, 5, 0); // Opening the last group isn't completion.
                    tick();
                    if (row == 4) {
                        // Resume immediately before the finale, with all five
                        // prerequisites met. The launcher must still wait.
                        enter(Session::load_world);
                        tick();
                    }
                    finish(row, 5);
                    tick();
                }
                if (row == 1 && !until(rl_ach_connected)) return 6;
            }
            for (int i = 0; i < 30; ++i) tick();
            completed_slot();
            group(4, 5, 0);
            finish(4, 5);
            tick();
            return 0;
        }
        money(50000);
        transaction(1, 50001); // Boot before world initialization.
        if (std::string_view(scenario) == "restart") {
            enter(Session::load_world);
            money(90000);
            tick();
            transaction(1, 90001);
            return 0;
        }
        enter(Session::new_world);
        money(49999);
        tick();
        transaction(1, 50000);
        if (std::string_view(scenario) == "online" || std::string_view(scenario) == "cheats") {
            transaction(1, 50001);
            transaction(-1, 50000);
            transaction(1, 50001);
            return 0;
        }
        enter(Session::add_money, 1);
        enter(Session::load_world); // Cancel a pending gain before committing a slot.
        money(50001);
        tick();
        transaction(1, 50002);
        transaction(-2, 50000);
        enter(Session::add_money, 1);
        ++epoch;
        frame = 0;
        money(50001);
        tick();
        enter(Session::new_world);
        money(0);
        tick();
        money(0xffffffffu);
        tick();
        money(50001); // Direct assignment, no gameplay call.
        tick();
        transaction(-1, 50000);
        transaction(2, 50001); // Unexpected postcondition.
        transaction(-1, 50000);
        if (!until([] { return !rl_ach_connected(); })) return 3;
        transaction(1, 50001); // The only legitimate crossing, while offline.
        transaction(-2, 49999);
        transaction(2, 50001);
        if (!until(rl_ach_connected)) return 4;
        for (int i = 0; i < 30; ++i) tick();
        transaction(-1, 50000);
        transaction(1, 50001);
        enter(Session::load_world);
        money(75000);
        tick();
        return 0;
    }

    const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(6);
    for (std::uint64_t frame = 0; std::chrono::steady_clock::now() < deadline; ++frame) {
        session.frame(frame, 0, ewram.data(), iwram.data());
        session.frame(frame, 0, ewram.data(), iwram.data());
        std::this_thread::sleep_for(std::chrono::milliseconds(5));
    }
    return rl_ach_connected() && rl_ach_quiet_toasts() ? 0 : 1;
}
