// Title-owned layout, included inside recomp-ui's ImGui backend namespace.
// Actions, validation, settings, binding capture and launch lifetime remain
// owned by the shared model/backend. No game state is touched here.
#include "sims_aero.h"

static bool draw_title_launcher_shell(LauncherModel* m, const LauncherTheme& th,
                                      int /*logical_w*/, int /*logical_h*/, LauncherPlatform* platform) {
    if (m->in_session || (m->view != LNG_VIEW_DASHBOARD &&
        m->view != LNG_VIEW_SETTINGS && m->view != LNG_VIEW_CONTROLLER &&
        m->view != LNG_VIEW_MODS)) return false;
    static bool files_page = false;
#if defined(SIMS_BOOTSTRAP)
    // This title uses Load ROM + Play as its setup surface. Keep the actual
    // shared prepare worker/progress modal, without a second first-run wizard.
    if(!m->setup_preparing) m->setup_wizard_open=false;
#endif
    const bool home = m->view == LNG_VIEW_DASHBOARD;
    ImGuiViewport* vp = ImGui::GetMainViewport();
    const float footer = px(64), pad = px(12), button_h = px(40), title_h=px(50);
    const ImVec2 origin = vp->Pos, size = vp->Size;
    ImGui::SetNextWindowPos(origin);
    ImGui::SetNextWindowSize(size);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(0, 0));
    ImGui::PushStyleColor(ImGuiCol_WindowBg, col(th.background));
    ImGui::Begin("##sims_launcher", nullptr, ImGuiWindowFlags_NoDecoration |
        ImGuiWindowFlags_NoMove | ImGuiWindowFlags_NoSavedSettings |
        ImGuiWindowFlags_NoScrollWithMouse | ImGuiWindowFlags_NoScrollbar);
    ImGui::PopStyleColor();
    ImGui::PopStyleVar();
    ImDrawList* dl = ImGui::GetWindowDrawList();
    const ImVec2 image_min(origin.x, origin.y + title_h);
    const ImVec2 image_max(origin.x + size.x, origin.y + size.y - footer);
    sims_gradient(dl,origin,ImVec2(origin.x+size.x,origin.y+size.y),
                   ImVec4(.35f,.78f,.94f,1),ImVec4(.91f,.99f,1,1));
    const auto bubble = [&](float x, float y, float radius) {
        const ImVec2 center(origin.x + size.x*x, image_min.y + (image_max.y-image_min.y)*y);
        dl->AddCircleFilled(center, px(radius), IM_COL32(255,255,255,46), 48);
        dl->AddCircle(center, px(radius), IM_COL32(255,255,255,145), 48, px(1));
    };
    bubble(.12f,.65f,24);
    bubble(.87f,.25f,45);
    sims_gradient(dl,ImVec2(origin.x,image_max.y),ImVec2(origin.x+size.x,origin.y+size.y),
                   ImVec4(.90f,.98f,1,1),ImVec4(.55f,.83f,.93f,1),0,true);
    sims_titlebar(platform,origin,size);

    // The full cover stays visible: no stretching or cropping off its title.
    if (home && g_boxart.id && g_boxart.w > 0 && g_boxart.h > 0) {
        const float scale = std::min((image_max.x - image_min.x) / g_boxart.w,
                                     (image_max.y - image_min.y) / g_boxart.h);
        const float cover_scale = std::min(scale * .88f, size.y * .52f / g_boxart.h);
        const ImVec2 extent(g_boxart.w * cover_scale, g_boxart.h * cover_scale);
        const ImVec2 p(image_min.x + (image_max.x - image_min.x - extent.x) * .5f,
                       image_min.y + (image_max.y - image_min.y - extent.y) * .5f);
        dl->AddRectFilled(ImVec2(p.x, p.y + px(4)), ImVec2(p.x + extent.x, p.y + extent.y + px(4)), IM_COL32(22,100,134,55), px(12));
        dl->AddImageRounded(tid(g_boxart), p, ImVec2(p.x + extent.x, p.y + extent.y), ImVec2(0,0), ImVec2(1,1), IM_COL32_WHITE, px(12));
    } else if (home) {
        ImGui::SetCursorScreenPos(ImVec2(image_min.x + px(24), image_min.y + px(24)));
        ImGui::TextUnformatted("The Sims Bustin' Again");
    }

    constexpr const char* github_url = "https://github.com/Knakvocht/TheSims-BustinAgain";
    const ImVec2 github_pos(origin.x+size.x-px(192),origin.y+px(7));
    ImGui::SetCursorScreenPos(github_pos);
    if (sims_glass_button("##github",ImVec2(px(40),px(34))) && SDL_OpenURL(github_url) != 0)
        std::fprintf(stderr,"Could not open project page: %s\n",SDL_GetError());
    if(sims_github.id) dl->AddImage(tid(sims_github),ImVec2(github_pos.x+px(6),github_pos.y+px(4)),
                                   ImVec2(github_pos.x+px(34),github_pos.y+px(32)));
    if (ImGui::IsItemHovered()) ImGui::SetTooltip("Open project on GitHub");

    if (!home) {
        ImGui::SetCursorScreenPos(ImVec2(image_min.x + pad, image_min.y + pad));
        begin_container("sims_settings", ImVec2(image_max.x - image_min.x - pad * 2,
                                                image_max.y - image_min.y - pad * 2));
        if (sims_glass_button("Home", ImVec2(px(80), button_h)))
            launcher_model_set_view(m, LNG_VIEW_DASHBOARD);
        const auto tab = [&](const char* label, float width) {
            const float edge = ImGui::GetWindowPos().x + ImGui::GetWindowContentRegionMax().x;
            if (ImGui::GetItemRectMax().x + ImGui::GetStyle().ItemSpacing.x + px(width) <= edge)
                ImGui::SameLine();
            return sims_glass_button(label, ImVec2(px(width), button_h));
        };
        if (tab("Display & audio", 160)) {
            files_page = false;
            launcher_model_set_view(m, LNG_VIEW_SETTINGS);
        }
        if (tab("Controls", 100)) launcher_model_set_view(m, LNG_VIEW_CONTROLLER);
        if (tab("Game & saves", 140)) {
            files_page = true;
            launcher_model_set_view(m, LNG_VIEW_SETTINGS);
        }
        if (m->mods && tab("Mods", 80)) launcher_model_set_view(m, LNG_VIEW_MODS);
        ImGui::Dummy(ImVec2(0, px(12)));
        if (m->view == LNG_VIEW_MODS) draw_mods(m, th);
        else if (m->view == LNG_VIEW_CONTROLLER) draw_controller(m, th);
        else if (files_page) panel_game_draw(m, &th);
        else draw_settings(m, th);
        end_container();
    }

    ImGui::SetCursorScreenPos(ImVec2(origin.x + pad, image_max.y + pad));
    const bool launching = launcher_model_launch_announced(m) || m->setup_preparing;
    const bool enabled =
#if defined(SIMS_BOOTSTRAP)
        launcher_model_rom_verified(m) &&
#else
        (launcher_model_can_launch(m) || launcher_model_bios_blocks_play(m)) &&
#endif
        launcher_model_rom_sources_ready(m) && !launching && !launcher_model_custom_content_busy(m);
    if (rui_nav_rehome_to_play()) ImGui::SetKeyboardFocusHere();
    if (sims_glass_button(launching ? "Starting..." : "Play", ImVec2(px(96), button_h),enabled,true)) {
#if defined(SIMS_BOOTSTRAP)
        launcher_model_start_rebuild(m);
#else
        press_play(m);
#endif
    }
    ImGui::SetItemDefaultFocus();
    if (!enabled && ImGui::IsItemHovered(ImGuiHoveredFlags_AllowWhenDisabled))
        ImGui::SetTooltip("%s", m->rom_detail[0] ? m->rom_detail : "Select a verified ROM first");
    ImGui::SameLine(0, px(12));
    if (sims_glass_button("Load ROM", ImVec2(px(128), button_h))) {
        const auto filter = active_rom_filter(m, (const SystemProfile*)m->profile);
        request_rom_picker(m, "Select your original GBA ROM", filter.patterns,
                           filter.pattern_count, filter.desc, false);
    }
    if (size.x > px(700)) {
        ImGui::SameLine(0, px(20));
        ImGui::AlignTextToFramePadding();
        const bool ready = launcher_model_rom_verified(m);
        const char* status = ready ? "Ready to play" :
            (!m->rom_full[0] || !m->rom_present) ? "Load a ROM to play" :
            "ROM not recognized - load a valid ROM";
#if defined(SIMS_BOOTSTRAP)
        if(ready) status="Ready to prepare & play";
        if(m->setup_error[0]) status="Preparation failed - try again";
#endif
        ImGui::TextColored(col(ready ? th.good : th.warn), "%s",
                           status);
        if (ImGui::IsItemHovered()) ImGui::SetTooltip("%s",
            m->setup_error[0] ? m->setup_error : m->rom_detail[0] ? m->rom_detail : m->rom_full);
    }
    ImGui::SetCursorScreenPos(ImVec2(origin.x + size.x - pad - px(48), image_max.y + pad));
    if (sims_glass_button("##sims_settings_button", ImVec2(px(48), button_h))) {
        files_page = false;
        launcher_model_set_view(m, home ? LNG_VIEW_SETTINGS : LNG_VIEW_DASHBOARD);
    }
    const ImVec2 c(origin.x + size.x - pad - px(24), image_max.y + pad + button_h * .5f);
    const ImU32 ink = imcol(th.text);
    for (int i = 0; i < 8; ++i) {
        const float a = i * 3.14159265f * .25f;
        dl->AddLine(ImVec2(c.x + std::cos(a) * px(8), c.y + std::sin(a) * px(8)),
                    ImVec2(c.x + std::cos(a) * px(12), c.y + std::sin(a) * px(12)), ink, px(3));
    }
    dl->AddCircle(c, px(8), ink, 24, px(2));
    dl->AddCircle(c, px(3), ink, 16, px(2));
    if (ImGui::IsItemHovered()) ImGui::SetTooltip("%s", home ? "Settings" : "Close settings");

    if (!launch_commit_pending()) {
        draw_content_import_modal(m, th);
        draw_setup_wizard_modal(m, th);
        draw_bios_confirm_modal(m, th);
        draw_bios_play_modal(m, th);
        draw_standalone_builtin_rom_picker(m, th);
        draw_restore_defaults_modal(m);
        draw_save_import_confirm(m);
    }
    ImGui::End();
    return true;
}
