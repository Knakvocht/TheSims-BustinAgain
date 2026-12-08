// Title-owned layout, included inside recomp-ui's ImGui backend namespace.
// Actions, validation, settings, binding capture and launch lifetime remain
// owned by the shared model/backend. No game state is touched here.

static bool draw_title_launcher_shell(LauncherModel* m, const LauncherTheme& th,
                                      int /*logical_w*/, int /*logical_h*/) {
    if (m->in_session || (m->view != LNG_VIEW_DASHBOARD &&
        m->view != LNG_VIEW_SETTINGS && m->view != LNG_VIEW_CONTROLLER)) return false;
    static bool files_page = false;
    const bool home = m->view == LNG_VIEW_DASHBOARD;
    ImGuiViewport* vp = ImGui::GetMainViewport();
    const float rail = px(56), footer = px(64), pad = px(12), button_h = px(40);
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
    const ImVec2 image_min(origin.x + rail, origin.y);
    const ImVec2 image_max(origin.x + size.x, origin.y + size.y - footer);
    dl->AddRectFilled(origin, ImVec2(origin.x + rail, image_max.y), imcol(th.panel));
    dl->AddRectFilled(ImVec2(origin.x, image_max.y), ImVec2(origin.x + size.x, origin.y + size.y), imcol(th.panel));
    dl->AddLine(ImVec2(origin.x + rail, origin.y), ImVec2(origin.x + rail, image_max.y), imcol(th.border));

    // The full cover stays visible: no stretching or cropping off its title.
    if (home && g_boxart.id && g_boxart.w > 0 && g_boxart.h > 0) {
        const float scale = std::min((image_max.x - image_min.x) / g_boxart.w,
                                     (image_max.y - image_min.y) / g_boxart.h);
        const ImVec2 extent(g_boxart.w * scale, g_boxart.h * scale);
        const ImVec2 p(image_min.x + (image_max.x - image_min.x - extent.x) * .5f,
                       image_min.y + (image_max.y - image_min.y - extent.y) * .5f);
        dl->AddImage(tid(g_boxart), p, ImVec2(p.x + extent.x, p.y + extent.y));
    } else if (home) {
        ImGui::SetCursorScreenPos(ImVec2(image_min.x + px(24), image_min.y + px(24)));
        ImGui::TextUnformatted("The Sims Bustin' Again");
    }

    // The owner will create the repository later. The disabled, labelled
    // control communicates that state and never opens an invented URL.
    ImGui::SetCursorScreenPos(ImVec2(origin.x + px(4), origin.y + px(8)));
    ImGui::SetWindowFontScale(.8f);
    ImGui::BeginDisabled();
    ImGui::Button("Git\nHub", ImVec2(rail - px(8), button_h));
    ImGui::EndDisabled();
    ImGui::SetWindowFontScale(1.0f);
    if (ImGui::IsItemHovered(ImGuiHoveredFlags_AllowWhenDisabled))
        ImGui::SetTooltip("Project page coming later");

    if (!home) {
        ImGui::SetCursorScreenPos(ImVec2(image_min.x + pad, image_min.y + pad));
        begin_container("sims_settings", ImVec2(image_max.x - image_min.x - pad * 2,
                                                image_max.y - image_min.y - pad * 2));
        if (ImGui::Button("Home", ImVec2(px(80), button_h)))
            launcher_model_set_view(m, LNG_VIEW_DASHBOARD);
        const auto tab = [&](const char* label, float width) {
            const float edge = ImGui::GetWindowPos().x + ImGui::GetWindowContentRegionMax().x;
            if (ImGui::GetItemRectMax().x + ImGui::GetStyle().ItemSpacing.x + px(width) <= edge)
                ImGui::SameLine();
            return ImGui::Button(label, ImVec2(px(width), button_h));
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
        if (m->view == LNG_VIEW_CONTROLLER) draw_controller(m, th);
        else if (files_page) panel_game_draw(m, &th);
        else draw_settings(m, th);
        end_container();
    }

    ImGui::SetCursorScreenPos(ImVec2(origin.x + pad, image_max.y + pad));
    const bool launching = launcher_model_launch_announced(m);
    const bool enabled = (launcher_model_can_launch(m) || launcher_model_bios_blocks_play(m)) &&
        launcher_model_rom_sources_ready(m) && !launching && !launcher_model_custom_content_busy(m);
    if (rui_nav_rehome_to_play()) ImGui::SetKeyboardFocusHere();
    ImGui::BeginDisabled(!enabled);
    ImGui::PushStyleColor(ImGuiCol_Button, col(th.accent_dim));
    ImGui::PushStyleColor(ImGuiCol_ButtonHovered, col(th.accent));
    ImGui::PushStyleColor(ImGuiCol_Text, col(th.accent_text));
    if (ImGui::Button(launching ? "Starting..." : "Play", ImVec2(px(96), button_h))) press_play(m);
    ImGui::PopStyleColor(3);
    ImGui::EndDisabled();
    ImGui::SetItemDefaultFocus();
    if (!enabled && ImGui::IsItemHovered(ImGuiHoveredFlags_AllowWhenDisabled))
        ImGui::SetTooltip("%s", m->rom_detail[0] ? m->rom_detail : "Select a verified ROM first");
    ImGui::SameLine(0, px(12));
    if (ImGui::Button("Load ROM", ImVec2(px(128), button_h))) {
        const auto filter = active_rom_filter(m, (const SystemProfile*)m->profile);
        request_rom_picker(m, "Select your original GBA ROM", filter.patterns,
                           filter.pattern_count, filter.desc, false);
    }
    if (size.x > px(700)) {
        ImGui::SameLine(0, px(20));
        ImGui::AlignTextToFramePadding();
        const bool ready = launcher_model_rom_verified(m);
        ImGui::TextColored(col(ready ? th.good : th.warn), "%s",
                           ready ? "Ready to play" : "Select a ROM");
        if (ImGui::IsItemHovered()) ImGui::SetTooltip("%s", m->rom_full);
    }
    ImGui::SetCursorScreenPos(ImVec2(origin.x + size.x - pad - px(48), image_max.y + pad));
    if (ImGui::Button("##sims_settings_button", ImVec2(px(48), button_h))) {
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
