#pragma once

namespace sims {

// Starts Discord Rich Presence using the embedded application ID. The
// SIMS_DISCORD_CLIENT_ID environment variable can override it for testing.
void start_discord_presence();
void set_discord_status(const char* status);
void set_discord_details(const char* details);

} // namespace sims
