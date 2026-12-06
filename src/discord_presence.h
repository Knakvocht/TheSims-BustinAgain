#pragma once

namespace sims {

// Starts optional Discord Rich Presence. It is a no-op unless
// SIMS_DISCORD_CLIENT_ID is set in the process environment.
void start_discord_presence();
void set_discord_status(const char* status);

} // namespace sims
