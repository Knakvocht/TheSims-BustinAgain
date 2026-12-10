// Presentation-only replacement for the rev0 multilingual title wordmark.
// The GBA framebuffer, game memory, language selection and START prompt remain
// owned by the original cartridge. Included only by this game's SDL host.
#pragma once

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

#include "runtime_bus_bridge.h"
#include "gba_bus.h"
#include "presentation_layout.h"

#define STB_IMAGE_STATIC
#define STB_IMAGE_IMPLEMENTATION
#include "stb_image.h"

namespace sims_title_overlay {

struct State {
    SDL_Texture* logo = nullptr;
    SDL_Texture* backdrop = nullptr;
    Uint32 title_started = 0;
    bool title_active = false;
    bool load_attempted = false;
};

static State state;

static bool title_scene() {
    auto* bus = gbarecomp::active_bus();
    // The title and its nested menus share the non-playable scene sentinel.
    // request[0] can change in submenus, so it must not gate branding.
    return bus && bus->read32(0x03004334u) == 50u;
}

static bool title_menu_open() {
    auto* bus = gbarecomp::active_bus();
    // START sets request[4], while deeper menu screens can also change
    // request[0]. Treat either as a menu and keep the compact header layout.
    return bus && (bus->read32(0x03004350u) != 5u ||
                   bus->read32(0x03004360u) != 0u);
}

static void close() {
    if (state.logo) SDL_DestroyTexture(state.logo);
    if (state.backdrop) SDL_DestroyTexture(state.backdrop);
    state = {};
}

static bool load_logo(SDL_Renderer* renderer) {
    if (state.load_attempted) return state.logo != nullptr;
    state.load_attempted = true;
    char* base = SDL_GetBasePath();
    if (!base) {
        std::fprintf(stderr, "Sims title: cannot locate executable assets: %s\n", SDL_GetError());
        return false;
    }
    const std::string path = std::string(base) + "assets/img/title_wordmark.png";
    SDL_free(base);
    int width = 0, height = 0, channels = 0;
    stbi_uc* pixels = stbi_load(path.c_str(), &width, &height, &channels, 4);
    if (!pixels) {
        std::fprintf(stderr, "Sims title: cannot load %s: %s\n", path.c_str(),
                     stbi_failure_reason());
        return false;
    }
    if (width < 16 || height < 16 || width > 4096 || height > 4096) {
        std::fprintf(stderr, "Sims title: invalid wordmark dimensions %dx%d\n", width, height);
        stbi_image_free(pixels);
        return false;
    }
    state.logo = SDL_CreateTexture(renderer, SDL_PIXELFORMAT_RGBA32,
                                   SDL_TEXTUREACCESS_STATIC, width, height);
    if (state.logo && SDL_UpdateTexture(state.logo, nullptr, pixels, width * 4) == 0) {
        SDL_SetTextureBlendMode(state.logo, SDL_BLENDMODE_BLEND);
#if SDL_VERSION_ATLEAST(2, 0, 12)
        SDL_SetTextureScaleMode(state.logo, SDL_ScaleModeLinear);
#endif
    } else {
        std::fprintf(stderr, "Sims title: cannot upload wordmark: %s\n", SDL_GetError());
        if (state.logo) SDL_DestroyTexture(state.logo);
        state.logo = nullptr;
    }
    stbi_image_free(pixels);
    return state.logo != nullptr;
}

static bool create_backdrop(SDL_Renderer* renderer) {
    constexpr int width = 136, height = 113;
    struct Stop { int y, r, g, b; };
    static constexpr Stop stops[] = {
        // Coordinates are relative to the covered rectangle at screen y=8.
        {0,16,16,16}, {6,16,16,16}, {16,16,16,16}, {22,24,16,16},
        {32,24,16,16}, {42,49,8,16}, {52,49,8,16}, {62,66,0,16},
        {72,74,8,41}, {82,90,24,99}, {92,90,33,107}, {102,90,33,132},
        {112,82,49,165}
    };
    std::vector<std::uint8_t> pixels(width * height * 4);
    for (int y = 0; y < height; ++y) {
        std::size_t upper = 0;
        while (upper + 1 < std::size(stops) && y > stops[upper + 1].y) ++upper;
        const auto& a = stops[upper];
        const auto& b = stops[std::min(upper + 1, std::size(stops) - 1)];
        const float t = a.y == b.y ? 0.0f :
            std::clamp(float(y - a.y) / float(b.y - a.y), 0.0f, 1.0f);
        const std::uint8_t red = static_cast<std::uint8_t>(a.r + (b.r-a.r)*t);
        const std::uint8_t green = static_cast<std::uint8_t>(a.g + (b.g-a.g)*t);
        const std::uint8_t blue = static_cast<std::uint8_t>(a.b + (b.b-a.b)*t);
        for (int x = 0; x < width; ++x) {
            const int grain = ((x * 17 + y * 31 + (x*y) % 19) % 9) - 4;
            const int edge = std::min(x, width - x - 1);
            const std::uint8_t alpha = static_cast<std::uint8_t>(
                std::min(255, edge * 255 / 24));
            const std::size_t at = (static_cast<std::size_t>(y)*width+x)*4;
            pixels[at]=static_cast<std::uint8_t>(std::clamp(int(red)+grain/2,0,255));
            pixels[at+1]=static_cast<std::uint8_t>(std::clamp(int(green)+grain/2,0,255));
            pixels[at+2]=static_cast<std::uint8_t>(std::clamp(int(blue)+grain,0,255));
            pixels[at+3]=alpha;
        }
    }
    if (state.backdrop) SDL_DestroyTexture(state.backdrop);
    state.backdrop = SDL_CreateTexture(renderer, SDL_PIXELFORMAT_RGBA32,
        SDL_TEXTUREACCESS_STATIC, width, height);
    if (!state.backdrop || SDL_UpdateTexture(state.backdrop, nullptr, pixels.data(),
                                              width * 4) != 0) {
        std::fprintf(stderr, "Sims title: cannot prepare title backdrop: %s\n", SDL_GetError());
        if (state.backdrop) SDL_DestroyTexture(state.backdrop);
        state.backdrop = nullptr;
        return false;
    }
    SDL_SetTextureBlendMode(state.backdrop, SDL_BLENDMODE_BLEND);
#if SDL_VERSION_ATLEAST(2, 0, 12)
    SDL_SetTextureScaleMode(state.backdrop, SDL_ScaleModeNearest);
#endif
    return true;
}

static void draw(SDL_Renderer* renderer, const gbarecomp::PresentationLayout& layout,
                 int base_width, int base_height) {
    const bool title = base_width == 240 && base_height == 160 && title_scene() &&
        layout.width >= 240 && layout.height >= 160;
    if (!title) {
        if (state.title_active && state.backdrop) {
            SDL_DestroyTexture(state.backdrop);
            state.backdrop = nullptr;
        }
        state.title_active = false;
        return;
    }
    if (!load_logo(renderer)) return;
    if (!state.title_active) {
        state.title_active = true;
        state.title_started = SDL_GetTicks();
        if (!create_backdrop(renderer)) return;
    }
    if (!state.backdrop) return;

    int logical_w = 0, logical_h = 0;
    float scale_x = 1.0f, scale_y = 1.0f;
    SDL_Rect viewport{};
    SDL_RenderGetLogicalSize(renderer, &logical_w, &logical_h);
    SDL_RenderGetScale(renderer, &scale_x, &scale_y);
    SDL_RenderSetScale(renderer, 1.0f, 1.0f);
    SDL_RenderGetViewport(renderer, &viewport);
    SDL_RenderSetLogicalSize(renderer, 0, 0);
    SDL_RenderSetViewport(renderer, nullptr);

    const bool menu = title_menu_open();
    const SDL_Rect background{
        layout.x + 52 * layout.width / 240,
        layout.y + 8 * layout.height / 160,
        136 * layout.width / 240,
        (menu ? 73 : 113) * layout.height / 160
    };
    const SDL_Rect menu_backdrop_source{0, 0, 136, 73};
    SDL_RenderCopy(renderer, state.backdrop,
                   menu ? &menu_backdrop_source : nullptr, &background);

    const Uint32 elapsed = SDL_GetTicks() - state.title_started;
    SDL_SetTextureAlphaMod(state.logo, static_cast<Uint8>(
        std::min<Uint32>(255, elapsed * 255 / 350)));
    const SDL_Rect wordmark = menu ? SDL_Rect{
        layout.x + 82 * layout.width / 240,
        layout.y + 4 * layout.height / 160,
        76 * layout.width / 240,
        76 * layout.height / 160
    } : SDL_Rect{
        layout.x + 65 * layout.width / 240,
        layout.y + 10 * layout.height / 160,
        110 * layout.width / 240,
        110 * layout.height / 160
    };
    SDL_RenderCopy(renderer, state.logo, nullptr, &wordmark);

    SDL_RenderSetLogicalSize(renderer, logical_w, logical_h);
    SDL_RenderSetScale(renderer, 1.0f, 1.0f);
    SDL_RenderSetViewport(renderer, &viewport);
    float unit_x = 1.0f, unit_y = 1.0f;
    SDL_RenderGetScale(renderer, &unit_x, &unit_y);
    SDL_RenderSetScale(renderer, scale_x / (unit_x > 0.0f ? unit_x : 1.0f),
                      scale_y / (unit_y > 0.0f ? unit_y : 1.0f));
}

} // namespace sims_title_overlay
