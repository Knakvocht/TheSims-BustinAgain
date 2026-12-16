// Native, procedural glass styling. Included inside the shared backend.
static LauncherTexture sims_github;
#if defined(_WIN32)
static WNDPROC sims_original_window_proc = nullptr;
static HWND sims_native_window = nullptr;
static RECT sims_restore_rect{};
static LauncherPlatform* sims_native_platform = nullptr;
static bool sims_changing_window_state = false;

static LRESULT CALLBACK sims_aero_window_proc(HWND window, UINT message, WPARAM wparam, LPARAM lparam) {
    // Keep Windows' real resize/minimize/maximize styles, while giving the
    // whole client rectangle to the title-owned chrome rather than a caption.
    if(message == WM_NCCALCSIZE && wparam) return 0;
    if(message == WM_SYSCOMMAND) {
        const auto command=wparam & 0xfff0;
        if(command==SC_MAXIMIZE || command==SC_RESTORE) {
            const bool restoring_maximized=command==SC_RESTORE && IsZoomed(window) && !IsIconic(window);
            if(command==SC_MAXIMIZE && !IsZoomed(window) && !IsIconic(window)) {
                if(!GetWindowRect(window,&sims_restore_rect))
                    throw std::runtime_error("Cannot preserve launcher restore bounds");
            }
            sims_changing_window_state=true;
            const LRESULT result=DefWindowProcW(window,message,wparam,lparam);
            if(restoring_maximized && sims_restore_rect.right>sims_restore_rect.left) {
                // Use physical outer bounds, not SDL's cached client geometry.
                if(!SetWindowPos(window,nullptr,sims_restore_rect.left,sims_restore_rect.top,
                    sims_restore_rect.right-sims_restore_rect.left,
                    sims_restore_rect.bottom-sims_restore_rect.top,SWP_NOZORDER|SWP_NOACTIVATE))
                    throw std::runtime_error("Cannot restore launcher window bounds");
            }
            sims_changing_window_state=false;
            return result;
        }
    }
    if(message == WM_WINDOWPOSCHANGED && !sims_changing_window_state &&
       !IsZoomed(window) && !IsIconic(window)) {
        GetWindowRect(window,&sims_restore_rect);
    }
    if(message == WM_NCLBUTTONDOWN && wparam>=HTLEFT && wparam<=HTBOTTOMRIGHT)
        return DefWindowProcW(window,message,wparam,lparam);
    if(message == WM_NCHITTEST && !IsZoomed(window) && sims_native_platform) {
        RECT area{};
        POINT cursor{static_cast<short>(LOWORD(lparam)),static_cast<short>(HIWORD(lparam))};
        if(GetClientRect(window,&area) && ScreenToClient(window,&cursor)) {
            const int edge=std::max(1,int(6*sims_native_platform->input_scale));
            const bool left=cursor.x<edge, right=cursor.x>=area.right-edge;
            const bool top=cursor.y<edge, bottom=cursor.y>=area.bottom-edge;
            if(top) return left ? HTTOPLEFT : right ? HTTOPRIGHT : HTTOP;
            if(bottom) return left ? HTBOTTOMLEFT : right ? HTBOTTOMRIGHT : HTBOTTOM;
            if(left) return HTLEFT;
            if(right) return HTRIGHT;
        }
    }
    if(message == WM_GETMINMAXINFO) {
        // This frame has no non-client caption/margins. SDL's borderless
        // calculations must not turn its current size into a tracking minimum.
        const LRESULT result=DefWindowProcW(window,message,wparam,lparam);
        auto* limits=reinterpret_cast<MINMAXINFO*>(lparam);
        const float scale=sims_native_platform ? sims_native_platform->input_scale : 1;
        limits->ptMinTrackSize.x=int(760*scale);
        limits->ptMinTrackSize.y=int(500*scale);
        MONITORINFO monitor{};
        monitor.cbSize=sizeof(monitor);
        if(GetMonitorInfoW(MonitorFromWindow(window,MONITOR_DEFAULTTONEAREST),&monitor)) {
            limits->ptMaxPosition.x=monitor.rcWork.left-monitor.rcMonitor.left;
            limits->ptMaxPosition.y=monitor.rcWork.top-monitor.rcMonitor.top;
            limits->ptMaxSize.x=monitor.rcWork.right-monitor.rcWork.left;
            limits->ptMaxSize.y=monitor.rcWork.bottom-monitor.rcWork.top;
            limits->ptMaxTrackSize=limits->ptMaxSize;
            return result;
        }
        return result;
    }
    return CallWindowProcW(sims_original_window_proc,window,message,wparam,lparam);
}
#endif

static SDL_HitTestResult SDLCALL sims_window_hit(SDL_Window* window, const SDL_Point* point, void* context) {
    const auto* p = static_cast<LauncherPlatform*>(context);
    const float x = point->x / p->input_scale, y = point->y / p->input_scale;
    const float w = float(p->logical_w), h = float(p->logical_h), edge = 6;
    if (!(SDL_GetWindowFlags(window) & SDL_WINDOW_MAXIMIZED)) {
        if (y < edge) return x < edge ? SDL_HITTEST_RESIZE_TOPLEFT :
            x > w-edge ? SDL_HITTEST_RESIZE_TOPRIGHT : SDL_HITTEST_RESIZE_TOP;
        if (y > h-edge) return x < edge ? SDL_HITTEST_RESIZE_BOTTOMLEFT :
            x > w-edge ? SDL_HITTEST_RESIZE_BOTTOMRIGHT : SDL_HITTEST_RESIZE_BOTTOM;
        if (x < edge) return SDL_HITTEST_RESIZE_LEFT;
        if (x > w-edge) return SDL_HITTEST_RESIZE_RIGHT;
    }
    return y < 50 && x < w-198 ? SDL_HITTEST_DRAGGABLE : SDL_HITTEST_NORMAL;
}

static void title_launcher_open(LauncherPlatform* p) {
    // In-session settings borrow the running game's window. Its frame and
    // minimum size belong to the runtime, not to the preboot launcher.
    if(p->borrowed_window) return;
    sims_github = launcher_texture_load(asset("assets/img/github.tga").c_str());
    if (!sims_github.id) std::fprintf(stderr, "Sims launcher: GitHub icon could not be loaded\n");
    SDL_SetWindowMinimumSize(p->window, int(760*p->input_scale), int(500*p->input_scale));
    if (SDL_SetWindowHitTest(p->window, sims_window_hit, p) < 0) {
        std::fprintf(stderr, "Sims launcher: native drag/resize unavailable: %s\n", SDL_GetError());
        SDL_SetWindowBordered(p->window, SDL_TRUE);
    }
#if defined(_WIN32)
    SDL_SysWMinfo info{};
    SDL_VERSION(&info.version);
    if(!SDL_GetWindowWMInfo(p->window,&info))
        throw std::runtime_error("Cannot obtain launcher window for native Aero chrome");
    sims_native_window=info.info.win.window;
    sims_native_platform=p;
    sims_restore_rect={};
    sims_changing_window_state=false;
    SetLastError(0);
    sims_original_window_proc=reinterpret_cast<WNDPROC>(SetWindowLongPtrW(sims_native_window,
        GWLP_WNDPROC,reinterpret_cast<LONG_PTR>(sims_aero_window_proc)));
    if(!sims_original_window_proc) throw std::runtime_error("Cannot install native Aero frame handler");
    const LONG_PTR style=GetWindowLongPtrW(sims_native_window,GWL_STYLE);
    SetLastError(0);
    if(!SetWindowLongPtrW(sims_native_window,GWL_STYLE,
        (style | WS_THICKFRAME | WS_MAXIMIZEBOX | WS_MINIMIZEBOX | WS_SYSMENU) & ~WS_CAPTION) && GetLastError())
        throw std::runtime_error("Cannot configure native Aero window controls");
    if(!SetWindowPos(sims_native_window,nullptr,0,0,0,0,
        SWP_NOMOVE|SWP_NOSIZE|SWP_NOZORDER|SWP_NOACTIVATE|SWP_FRAMECHANGED))
        throw std::runtime_error("Cannot refresh native Aero window frame");
    // Let Windows clip the custom chrome with the same soft corners as the
    // launcher buttons. DWM automatically removes the rounding when maximized.
    if(const HMODULE dwm=LoadLibraryW(L"dwmapi.dll")) {
        using DwmSetWindowAttributeFn=HRESULT (WINAPI*)(HWND,DWORD,LPCVOID,DWORD);
        const auto set_attribute=reinterpret_cast<DwmSetWindowAttributeFn>(
            GetProcAddress(dwm,"DwmSetWindowAttribute"));
        if(set_attribute) {
            constexpr DWORD corner_preference=33; // DWMWA_WINDOW_CORNER_PREFERENCE
            constexpr DWORD round_corners=2;     // DWMWCP_ROUND
            const HRESULT result=set_attribute(sims_native_window,corner_preference,
                &round_corners,sizeof(round_corners));
            if(FAILED(result))
                std::fprintf(stderr,"Sims launcher: DWM corner preference unavailable (0x%08lx)\n",
                    static_cast<unsigned long>(result));
        }
        FreeLibrary(dwm);
    }
#endif
}

static void title_launcher_close() {
#if defined(_WIN32)
    if(sims_native_window && sims_original_window_proc && IsWindow(sims_native_window)) {
        SetLastError(0);
        if(!SetWindowLongPtrW(sims_native_window,GWLP_WNDPROC,reinterpret_cast<LONG_PTR>(sims_original_window_proc)) && GetLastError()) {
            std::fprintf(stderr,"Sims launcher: could not detach Aero frame handler\n");
            launcher_texture_free(&sims_github);
            return;
        }
    }
    sims_native_window=nullptr;
    sims_native_platform=nullptr;
    sims_original_window_proc=nullptr;
#endif
    launcher_texture_free(&sims_github);
}

static ImVec4 sims_mix(ImVec4 a, ImVec4 b, float t) {
    return ImVec4(a.x+(b.x-a.x)*t, a.y+(b.y-a.y)*t,
                  a.z+(b.z-a.z)*t, a.w+(b.w-a.w)*t);
}

static void sims_gradient(ImDrawList* dl, ImVec2 lo, ImVec2 hi, ImVec4 top, ImVec4 bottom,
                          float rounding=0, bool gloss=false) {
    const int first = dl->VtxBuffer.Size;
    dl->AddRectFilled(lo, hi, IM_COL32_WHITE, rounding);
    for (int i=first; i<dl->VtxBuffer.Size; ++i) {
        auto& vertex = dl->VtxBuffer[i];
        const float t = std::clamp((vertex.pos.y-lo.y)/std::max(1.0f, hi.y-lo.y), 0.0f, 1.0f);
        ImVec4 color = sims_mix(top, bottom, t);
        color.w *= float((vertex.col >> IM_COL32_A_SHIFT) & 255) / 255;
        vertex.col = ImGui::ColorConvertFloat4ToU32(color);
    }
    if (gloss) {
        dl->AddRectFilled(ImVec2(lo.x+1,lo.y+1), ImVec2(hi.x-1,lo.y+(hi.y-lo.y)*.45f),
                          IM_COL32(255,255,255,75), rounding);
    }
}

static bool sims_glass_button(const char* label, ImVec2 size, bool enabled=true, bool green=false) {
    const ImVec2 lo=ImGui::GetCursorScreenPos(), hi(lo.x+size.x,lo.y+size.y);
    ImGui::BeginDisabled(!enabled);
    ImGui::PushStyleColor(ImGuiCol_Button, ImVec4(0,0,0,0));
    ImGui::PushStyleColor(ImGuiCol_ButtonHovered, ImVec4(0,0,0,0));
    ImGui::PushStyleColor(ImGuiCol_ButtonActive, ImVec4(0,0,0,0));
    const bool clicked=ImGui::Button(label,size);
    ImGui::PopStyleColor(3);
    const bool hovered=ImGui::IsItemHovered(), held=ImGui::IsItemActive(), focused=ImGui::IsItemFocused();
    ImGui::EndDisabled();
    ImDrawList* dl=ImGui::GetWindowDrawList();
    ImVec4 top=green ? ImVec4(.85f,1,.65f,1) : ImVec4(.97f,1,1,1);
    ImVec4 bottom=green ? ImVec4(.32f,.74f,.10f,1) : ImVec4(.38f,.76f,.91f,1);
    if(hovered) bottom=sims_mix(bottom,ImVec4(.58f,.92f,1,1),.3f);
    if(held) std::swap(top,bottom);
    sims_gradient(dl,lo,hi,top,bottom,px(8),true);
    dl->AddRect(lo,hi,IM_COL32(63,132,161,190),px(8),0,px(1));
    dl->AddRect(ImVec2(lo.x+1,lo.y+1),ImVec2(hi.x-1,hi.y-1),IM_COL32(255,255,255,190),px(7));
    if(focused) dl->AddRect(ImVec2(lo.x-2,lo.y-2),ImVec2(hi.x+2,hi.y+2),IM_COL32(0,108,193,255),px(10),0,px(2));
    std::string text(label);
    const auto suffix=text.find("##");
    if(suffix!=std::string::npos) text.resize(suffix);
    const ImVec2 ts=ImGui::CalcTextSize(text.c_str());
    const ImVec2 tp(lo.x+(size.x-ts.x)*.5f,lo.y+(size.y-ts.y)*.5f);
    dl->AddText(ImVec2(tp.x,tp.y+1),IM_COL32(255,255,255,160),text.c_str());
    dl->AddText(tp,enabled ? IM_COL32(20,66,79,255) : IM_COL32(69,96,106,210),text.c_str());
    return clicked;
}

static void sims_titlebar(LauncherPlatform* platform, ImVec2 origin, ImVec2 size) {
    ImDrawList* dl=ImGui::GetWindowDrawList();
    const float height=px(50);
    sims_gradient(dl,origin,ImVec2(origin.x+size.x,origin.y+height),
                   ImVec4(.88f,.98f,1,1),ImVec4(.28f,.68f,.84f,1),0,true);
    const ImVec2 c(origin.x+px(25),origin.y+height*.5f);
    dl->AddQuadFilled(ImVec2(c.x,c.y-px(15)),ImVec2(c.x+px(10),c.y),
                      ImVec2(c.x,c.y+px(15)),ImVec2(c.x-px(10),c.y),IM_COL32(79,180,25,255));
    dl->AddTriangleFilled(ImVec2(c.x,c.y-px(15)),ImVec2(c.x,c.y+px(15)),ImVec2(c.x-px(10),c.y),IM_COL32(174,245,101,255));
    dl->AddText(ImVec2(origin.x+px(48),origin.y+px(16)),IM_COL32(255,255,255,200),"The Sims Bustin' Again");
    dl->AddText(ImVec2(origin.x+px(48),origin.y+px(15)),IM_COL32(21,65,84,255),"The Sims Bustin' Again");
    for(int button=0;button<3;++button) {
        const ImVec2 pos(origin.x+size.x-px(144)+button*px(44),origin.y+px(7));
        ImGui::SetCursorScreenPos(pos);
        const char* labels[]={"##minimize","##maximize","##close"};
        if(sims_glass_button(labels[button],ImVec2(px(40),px(34)))) {
#if defined(_WIN32)
            if(button==0) ShowWindow(sims_native_window,SW_MINIMIZE);
            else if(button==1) {
                SendMessageW(sims_native_window,WM_SYSCOMMAND,
                             IsZoomed(sims_native_window) ? SC_RESTORE : SC_MAXIMIZE,0);
            }
            else platform->should_quit=true;
#else
            if(button==0) SDL_MinimizeWindow(platform->window);
            else if(button==1) {
                if(SDL_GetWindowFlags(platform->window)&SDL_WINDOW_MAXIMIZED) SDL_RestoreWindow(platform->window);
                else SDL_MaximizeWindow(platform->window);
            } else platform->should_quit=true;
#endif
        }
        const ImU32 ink=IM_COL32(25,70,89,255);
        const ImVec2 center(pos.x+px(20),pos.y+px(17));
        if(button==0) dl->AddLine(ImVec2(center.x-px(6),center.y+px(3)),ImVec2(center.x+px(6),center.y+px(3)),ink,px(2));
        else if(button==1) {
#if defined(_WIN32)
            const bool maximized = IsZoomed(sims_native_window);
#else
            const bool maximized = (SDL_GetWindowFlags(platform->window) & SDL_WINDOW_MAXIMIZED) != 0;
#endif
            if (maximized) {
                dl->AddLine(ImVec2(center.x-px(3),center.y-px(4)), ImVec2(center.x-px(3),center.y-px(7)), ink, px(1.5f));
                dl->AddLine(ImVec2(center.x-px(3),center.y-px(7)), ImVec2(center.x+px(7),center.y-px(7)), ink, px(1.5f));
                dl->AddLine(ImVec2(center.x+px(7),center.y-px(7)), ImVec2(center.x+px(7),center.y+px(3)), ink, px(1.5f));
                dl->AddLine(ImVec2(center.x+px(7),center.y+px(3)), ImVec2(center.x+px(4),center.y+px(3)), ink, px(1.5f));
            }
            dl->AddRect(ImVec2(center.x-px(6),center.y-px(4)),ImVec2(center.x+px(4),center.y+px(6)),ink,0,0,px(1.5f));
        } else {
            dl->AddLine(ImVec2(center.x-px(5),center.y-px(5)),ImVec2(center.x+px(5),center.y+px(5)),ink,px(2));
            dl->AddLine(ImVec2(center.x+px(5),center.y-px(5)),ImVec2(center.x-px(5),center.y+px(5)),ink,px(2));
        }
    }
}
