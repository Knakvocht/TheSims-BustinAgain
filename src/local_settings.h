// Title settings adapter for the GBA host's existing INI keys. The shared UI
// persists SNES/Wii settings itself; GBA hosts must persist their own format.
#pragma once
#include "recomp_launcher.h"
#include "launcher_ini.h"
#include <algorithm>
#include <charconv>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <map>
#include <stdexcept>
#include <string>

namespace sims {
inline std::string ini_trim(std::string text) {
    auto first=text.find_first_not_of(" \t\r\n");
    if(first==std::string::npos)return {};
    return text.substr(first,text.find_last_not_of(" \t\r\n")-first+1);
}
inline std::map<std::string,std::string> gba_ini(const std::filesystem::path& path) {
    std::ifstream input(path);
    std::map<std::string,std::string> values;
    std::string section,line;
    while(std::getline(input,line)) {
        line=ini_trim(line);
        if(line.empty() || line[0]=='#' || line[0]==';')continue;
        if(line[0]=='[') {section=line;continue;}
        auto equals=line.find('=');
        if(equals!=std::string::npos)
            values[section+ini_trim(line.substr(0,equals))]=ini_trim(line.substr(equals+1));
    }
    return values;
}
struct GbaSetting {const char* key;int RecompLauncherCSettings::*field;int low,high;};
inline constexpr GbaSetting gba_settings[]={
    {"scale",&RecompLauncherCSettings::window_scale,1,8},
    {"fullscreen",&RecompLauncherCSettings::fullscreen,0,2},
    {"linear_filter",&RecompLauncherCSettings::linear_filter,0,1},
    {"integer_scale",&RecompLauncherCSettings::integer_scale,0,1},
    {"scanlines",&RecompLauncherCSettings::scanlines,0,1},
    {"scanline_strength",&RecompLauncherCSettings::scanline_strength_pct,0,100},
    {"sharp_filter",&RecompLauncherCSettings::sharp_filter,0,1},
    {"affine_filter",&RecompLauncherCSettings::affine_filter,0,1},
    {"volume",&RecompLauncherCSettings::volume,0,100},
};
inline constexpr const char* gba_screens[]={"raw","unlit","frontlit","backlit","classic"};
inline void local_settings_load(const std::filesystem::path& path,RecompLauncherCSettings& settings) {
    auto values=gba_ini(path);
    auto integer=[&](const std::string& key,int& output,int low,int high) {
        auto found=values.find(key);if(found==values.end())return;
        int value;const auto& text=found->second;
        auto result=std::from_chars(text.data(),text.data()+text.size(),value);
        if(result.ec==std::errc{} && result.ptr==text.data()+text.size())output=std::clamp(value,low,high);
    };
    for(const auto& item:gba_settings)integer(std::string("[Launcher]")+item.key,settings.*item.field,item.low,item.high);
    integer("[Launcher]player_source",settings.player_src[0],0,2);
    integer("[Sound]AudioFreq",settings.audio_freq,8000,96000);
    for(int i=0;i<5;++i)if(values["[Launcher]screen"]==gba_screens[i])settings.screen_kind=i;
    std::snprintf(settings.player_gamepad_guid[0],sizeof(settings.player_gamepad_guid[0]),"%s",
                  values["[Launcher]player_guid"].c_str());
}
inline void local_settings_save(const std::filesystem::path& path,const RecompLauncherCSettings& settings) {
    std::map<std::string,std::string> expected;
    auto write=[&](const char* section,const char* key,const std::string& value) {
        launcher_ini_kv_write(path.string().c_str(),section,key,value.c_str());
        expected[std::string("[")+section+"]"+key]=value;
    };
    for(const auto& item:gba_settings)write("Launcher",item.key,std::to_string(std::clamp(settings.*item.field,item.low,item.high)));
    write("Launcher","screen",gba_screens[std::clamp(settings.screen_kind,0,4)]);
    write("Launcher","player_source",std::to_string(std::clamp(settings.player_src[0],0,2)));
    write("Launcher","player_guid",settings.player_gamepad_guid[0]);
    write("Sound","AudioFreq",std::to_string(std::clamp(settings.audio_freq,8000,96000)));
    const auto actual=gba_ini(path);
    for(const auto& [key,value]:expected) {
        auto found=actual.find(key);
        if(found==actual.end() || found->second!=value)throw std::runtime_error("Cannot persist launcher settings: "+path.string());
    }
}
}
