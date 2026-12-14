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
    Uint32 last_logo_probe = 0;
    bool title_active = false;
    bool original_title_visible = false;
    bool start_prompt_visible = false;
    bool title_ui_visible = false;
    bool load_attempted = false;
};

static State state;

static bool original_title_logo_visible(SDL_Renderer* renderer,
                                        const gbarecomp::PresentationLayout& layout,
                                        bool* start_prompt_visible) {
    const SDL_Rect region{
        layout.x + 70 * layout.width / 240,
        layout.y + 5 * layout.height / 160,
        100 * layout.width / 240,
        145 * layout.height / 160
    };
    if (region.w <= 0 || region.h <= 0) return false;
    std::vector<std::uint8_t> rgb(static_cast<std::size_t>(region.w) * region.h * 3);
    if (SDL_RenderReadPixels(renderer, &region, SDL_PIXELFORMAT_RGB24, rgb.data(),
                            region.w * 3) != 0) {
        if (start_prompt_visible) *start_prompt_visible = false;
        state.title_ui_visible = false;
        static bool readback_error_reported = false;
        if (!readback_error_reported) {
            std::fprintf(stderr, "Sims title: framebuffer probe failed: %s\n", SDL_GetError());
            readback_error_reported = true;
        }
        return false;
    }
    unsigned blue_pixels = 0;
    unsigned orange_pixels = 0;
    unsigned prompt_yellow_pixels = 0;
    unsigned menu_yellow_pixels = 0;
    for (std::size_t at = 0; at + 2 < rgb.size(); at += 3) {
        const std::size_t pixel = at / 3;
        const int px = region.x + static_cast<int>(pixel % region.w);
        const int py = region.y + static_cast<int>(pixel / region.w);
        const unsigned r = rgb[at];
        const unsigned g = rgb[at + 1];
        const unsigned b = rgb[at + 2];
        const int logo_bottom = layout.y + 110 * layout.height / 160;
        if (py < logo_bottom) {
            if (b > r + 30 && b > g + 20 && b > 70) ++blue_pixels;
            if (r > 130 && g > 45 && r > g * 1.2 && g > b * 1.2)
                ++orange_pixels;
        }
        const int prompt_left = layout.x + 75 * layout.width / 240;
        const int prompt_right = layout.x + 165 * layout.width / 240;
        const int prompt_top = layout.y + 120 * layout.height / 160;
        const int prompt_bottom = layout.y + 145 * layout.height / 160;
        if (px >= prompt_left && px < prompt_right && py >= prompt_top &&
            py < prompt_bottom && r > 165 && g > 155 && b < 125)
            ++prompt_yellow_pixels;
        const int menu_left = layout.x + 40 * layout.width / 240;
        const int menu_right = layout.x + 200 * layout.width / 240;
        const int menu_top = layout.y + 75 * layout.height / 160;
        const int menu_bottom = layout.y + 150 * layout.height / 160;
        if (px >= menu_left && px < menu_right && py >= menu_top &&
            py < menu_bottom && r > 165 && g > 155 && b < 125)
            ++menu_yellow_pixels;
    }
    if (start_prompt_visible)
        *start_prompt_visible = prompt_yellow_pixels > 12;
    state.title_ui_visible = prompt_yellow_pixels > 12 || menu_yellow_pixels > 12;
    const bool visible = blue_pixels > 30 && orange_pixels > 20;
    return visible;
}

static bool title_menu_open() {
    return !state.start_prompt_visible;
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
    auto* bus = gbarecomp::active_bus();
    const bool title_scene = bus && bus->read32(0x03004334u) == 50u;
    if (title_scene && SDL_GetTicks() - state.last_logo_probe >= 125u) {
        state.last_logo_probe = SDL_GetTicks();
        state.original_title_visible = original_title_logo_visible(
            renderer, layout, &state.start_prompt_visible);
    } else if (!title_scene) {
        state.original_title_visible = false;
        state.start_prompt_visible = false;
        state.title_ui_visible = false;
    }
    // The title state comes from game memory and is platform independent.
    // Framebuffer readback can fail on SDL renderers that cannot read pixels
    // from the active target (notably some Linux GPU backends), so it must not
    // gate the replacement artwork. Keep pixel probing for prompt/menu layout.
    const bool title = base_width == 240 && base_height == 160 && title_scene &&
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
