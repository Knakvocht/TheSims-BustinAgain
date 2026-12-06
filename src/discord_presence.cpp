#include "discord_presence.h"

#include <atomic>
#include <chrono>
#include <cstdlib>
#include <cstring>
#include <cstdio>
#include <mutex>
#include <string>
#include <thread>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#endif

namespace sims {
namespace {

// Discord Application IDs are public identifiers, not credentials. Keep a
// project default in the native executable; the environment variable remains
// available for testing a different Discord application.
constexpr char kDefaultDiscordClientId[] = "1579264236893245440";

std::mutex g_status_mutex;
std::string g_status = "In launcher";
std::string g_details = "Simoleons: --";

bool debug_enabled() {
    const char* value = std::getenv("SIMS_DISCORD_DEBUG");
    return value && value[0] && std::strcmp(value, "0") != 0;
}

void debug_log(const char* format, const std::string& value = {}) {
    if (!debug_enabled()) return;
    std::fprintf(stderr, "[discord-presence] ");
    std::fprintf(stderr, format, value.c_str());
    std::fprintf(stderr, "\n");
    std::fflush(stderr);
}

std::string current_status() {
    std::lock_guard lock(g_status_mutex);
    return g_status;
}

std::string current_details() {
    std::lock_guard lock(g_status_mutex);
    return g_details;
}

std::string json_escape(const char* value) {
    std::string result;
    if (!value) return result;
    for (const unsigned char character : std::string(value)) {
        switch (character) {
        case '\\': result += "\\\\"; break;
        case '"': result += "\\\""; break;
        case '\n': result += "\\n"; break;
        case '\r': result += "\\r"; break;
        case '\t': result += "\\t"; break;
        default: result += static_cast<char>(character); break;
        }
    }
    return result;
}

#ifdef _WIN32
bool write_frame(HANDLE pipe, unsigned int opcode, const std::string& payload) {
    const unsigned int length = static_cast<unsigned int>(payload.size());
    const unsigned int header[2] = {opcode, length};
    DWORD written = 0;
    if (!WriteFile(pipe, header, sizeof(header), &written, nullptr) ||
        written != sizeof(header)) return false;
    if (!WriteFile(pipe, payload.data(), length, &written, nullptr) ||
        written != length) return false;
    return true;
}

bool read_frame(HANDLE pipe, unsigned int& opcode, std::string& payload) {
    unsigned int header[2] = {};
    DWORD read = 0;
    if (!ReadFile(pipe, header, sizeof(header), &read, nullptr) ||
        read != sizeof(header) || header[1] > 1024 * 1024) return false;
    payload.assign(header[1], '\0');
    if (header[1] == 0) {
        opcode = header[0];
        return true;
    }
    if (!ReadFile(pipe, payload.data(), header[1], &read, nullptr) ||
        read != header[1]) return false;
    opcode = header[0];
    return true;
}

void drain_responses(HANDLE pipe) {
    char buffer[4096];
    DWORD available = 0;
    while (PeekNamedPipe(pipe, nullptr, 0, nullptr, &available, nullptr) && available) {
        DWORD read = 0;
        if (!ReadFile(pipe, buffer, (available < sizeof(buffer) ? available : sizeof(buffer)),
                      &read, nullptr) || read == 0) break;
    }
}

void presence_worker(std::string client_id) {
    const auto started = std::chrono::duration_cast<std::chrono::seconds>(
        std::chrono::system_clock::now().time_since_epoch()).count();
    const std::string handshake = "{\"v\":1,\"client_id\":\"" +
        json_escape(client_id.c_str()) + "\"}";
    const auto make_activity = [&started]() {
        return "{\"cmd\":\"SET_ACTIVITY\",\"args\":{\"pid\":" +
            std::to_string(GetCurrentProcessId()) +
            ",\"activity\":{\"details\":\"" +
            json_escape(current_details().c_str()) + "\",\"state\":\"" +
            json_escape(current_status().c_str()) +
            "\",\"timestamps\":{\"start\":" + std::to_string(started) +
            "}}},\"nonce\":\"sims-bustin-out\"}";
    };

    for (;;) {
        HANDLE pipe = INVALID_HANDLE_VALUE;
        for (int index = 0; index < 10 && pipe == INVALID_HANDLE_VALUE; ++index) {
            // Windows exposes Discord's named pipe through the Win32 device
            // namespace. This form works with WaitNamedPipe/CreateFile on
            // current Discord desktop builds.
            const std::string name = "\\\\.\\pipe\\discord-ipc-" + std::to_string(index);
            if (!WaitNamedPipeA(name.c_str(), 1000)) continue;
            pipe = CreateFileA(name.c_str(), GENERIC_READ | GENERIC_WRITE, 0, nullptr,
                               OPEN_EXISTING, 0, nullptr);
            if (pipe != INVALID_HANDLE_VALUE)
                debug_log("connected to pipe %s", name);
        }
        if (pipe == INVALID_HANDLE_VALUE) {
            debug_log("Discord IPC pipe not found; retrying");
            std::this_thread::sleep_for(std::chrono::seconds(5));
            continue;
        }

        unsigned int response_opcode = 0;
        std::string response;
        const bool connected = write_frame(pipe, 0, handshake) &&
                               read_frame(pipe, response_opcode, response) &&
                               response_opcode == 1 &&
                               write_frame(pipe, 1, make_activity());
        if (connected)
            debug_log("handshake and SET_ACTIVITY sent");
        else
            debug_log("handshake failed; response=%s", response);
        if (connected) {
            std::string sent_status = current_status();
            std::string sent_details = current_details();
            for (int tick = 0; tick < 60; ++tick) {
                drain_responses(pipe);
                const std::string status = current_status();
                const std::string details = current_details();
                if (status != sent_status || details != sent_details) {
                    if (!write_frame(pipe, 1, make_activity())) break;
                    sent_status = status;
                    sent_details = details;
                    debug_log("updated activity");
                }
                std::this_thread::sleep_for(std::chrono::seconds(1));
            }
        }
        CloseHandle(pipe);
    }
}
#endif

} // namespace

void set_discord_status(const char* status) {
    if (!status || !status[0]) return;
    {
        std::lock_guard lock(g_status_mutex);
        if (g_status == status) return;
        g_status = status;
    }
    debug_log("queued status %s", status);
}

void set_discord_details(const char* details) {
    if (!details || !details[0]) return;
    std::lock_guard lock(g_status_mutex);
    if (g_details == details) return;
    g_details = details;
}

void start_discord_presence() {
#ifdef _WIN32
    const char* configured_id = std::getenv("SIMS_DISCORD_CLIENT_ID");
    if (!configured_id || std::strlen(configured_id) == 0)
        configured_id = kDefaultDiscordClientId;
    debug_log("starting with Discord application ID");
    std::thread(presence_worker, std::string(configured_id)).detach();
#endif
}

} // namespace sims
