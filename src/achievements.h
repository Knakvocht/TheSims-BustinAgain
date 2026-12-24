#pragma once

#include <cstdint>

namespace sims {

// One SDK session per player process. RAM views are valid only during frame().
class AchievementsSession {
public:
    explicit AchievementsSession(const char* version);
    ~AchievementsSession();
    AchievementsSession(const AchievementsSession&) = delete;
    AchievementsSession& operator=(const AchievementsSession&) = delete;

    // Rev0 THUMB entry PCs from out/symbols/sims_rev0_symbols.tsv.
    static constexpr std::uint32_t add_money = 0x0801BC1C;
    static constexpr std::uint32_t load_world = 0x0801B704;
    static constexpr std::uint32_t new_world = 0x0801B630;
    static constexpr std::uint32_t finish_group = 0x0802A3C8;
    static constexpr std::uint32_t train_skill = 0x0803D02C;
    static constexpr std::uint32_t advance_skill = 0x0803D0E8;
    static constexpr std::uint32_t increment_skill = 0x0803D1D8;
    static constexpr std::uint32_t write_relation = 0x08035FA8;
    static constexpr std::uint32_t test_promotion = 0x080290F8;
    static constexpr std::uint32_t show_promotion = 0x08028FF0;
    static constexpr std::uint32_t inventory_add = 0x080200C8;
    static constexpr std::uint32_t inventory_written = 0x0800EB48;
    static constexpr std::uint32_t catalog_build = 0x080430A4;
    static constexpr std::uint32_t money_address = 0x03003954;
    bool active() const { return initialized_; }
    void guest_entry(std::uint32_t pc, std::uint32_t arg0, const std::uint8_t* iwram,
                     std::uint32_t arg1 = 0, std::uint32_t arg2 = 0, std::uint32_t link = 0);

    // casual_reason: set while a host feature alters the game (mod cheats).
    // Reported once per process, before any event of that frame.
    void frame(std::uint64_t frame_count, std::uint64_t state_epoch,
               const std::uint8_t* ewram, const std::uint8_t* iwram,
               const char* casual_reason = nullptr);

private:
    void observe_activity(std::uint32_t pc, std::uint32_t arg0, std::uint32_t arg1,
                          std::uint32_t link, const std::uint8_t* iwram);
    void flush_activity(const std::uint8_t* iwram);
    struct Activity {
        unsigned job = 8;
        unsigned item = 0;
        unsigned receipt = 0;
        std::uint32_t debit_balance = 0;
        bool charged = false;
        unsigned earned = 0;
    } activity_;
    unsigned reported_activity_ = 0;
    void confirm_stats(const std::uint8_t* iwram);
    std::uint32_t pending_stats_ = 0;
    std::uint32_t confirmed_stats_ = 0;
    std::uint32_t reported_stats_ = 0;
    void check_story(const std::uint8_t* iwram);
    std::uint32_t pending_groups_ = 0;
    std::uint32_t reported_story_ = 0;
    void confirm_balance(const std::uint8_t* iwram);
    std::uint32_t expected_balance_ = 0;
    bool crossed_ = false;
    bool reported_ = false;
    bool slot_loaded_ = false;
    bool world_ready_ = false;
    bool world_pending_ = false;
    static std::uint32_t read_ram(std::uint32_t address, std::uint8_t* buffer,
                                  std::uint32_t size, void* context);

    bool enabled_ = false;
    bool initialized_ = false;
    bool host_casual_ = false;
    std::uint64_t last_frame_ = 0;
    std::uint64_t last_epoch_ = 0;
    const std::uint8_t* ewram_ = nullptr;
    const std::uint8_t* iwram_ = nullptr;
    const char* version_;
};

} // namespace sims
