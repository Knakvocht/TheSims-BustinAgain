#include "local_settings.h"
#include <cassert>
#include <iostream>

int main(int argc,char** argv) {
    assert(argc==2);
    const std::filesystem::path path(argv[1]);
    {
        std::ofstream fixture(path);
        fixture << "[Launcher]\nvolume=35\nscale=3\nfullscreen=2\nscreen=backlit\n"
                << "[KeyMap]\nPause=43\n[Other]\nkeep=retained\n";
    }
    RecompLauncherCSettings settings{};
    settings.audio_freq=48000;
    sims::local_settings_load(path,settings);
    assert(settings.volume==35 && settings.window_scale==3 && settings.fullscreen==2 && settings.screen_kind==3);
    settings.volume=95;
    sims::local_settings_save(path,settings);
    const auto values=sims::gba_ini(path);
    assert(values.at("[KeyMap]Pause")=="43");
    assert(values.at("[Other]keep")=="retained");
    assert(values.at("[Launcher]volume")=="95");
    assert(values.at("[Sound]AudioFreq")=="48000");
    RecompLauncherCSettings restored{};
    sims::local_settings_load(path,restored);
    assert(restored.volume==95 && restored.fullscreen==2 && restored.screen_kind==3);
    std::cout << "GBA settings round-trip and foreign sections preserved\n";
}
