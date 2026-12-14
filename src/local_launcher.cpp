// ROM-free frontend: links shared UI and IPC only, never generated game code.
#include "recomp_launcher.h"
#include "launcher_profile.h"
#include "discord_presence.h"
#include "local_settings.h"
#include <SDL.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <unistd.h>
#include <sys/wait.h>
#include <spawn.h>
extern char** environ;
#endif
#include <filesystem>
#include <string>
#include <vector>
#include <cstdio>
#include <stdexcept>

namespace fs=std::filesystem;
static fs::path bundle, data;

#ifdef _WIN32
static std::wstring wide(const std::string& value) {
    int n=MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,value.data(),int(value.size()),nullptr,0);
    if(!n && !value.empty()) throw std::runtime_error("Invalid UTF-8 path");
    std::wstring result(n,0);
    if(n) MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,value.data(),int(value.size()),result.data(),n);
    return result;
}
// Windows CRT argv quoting, including spaces, quotes and trailing backslashes.
static std::wstring quoted(const std::wstring& value) {
    std::wstring result=L"\"";
    unsigned slashes=0;
    for(wchar_t c:value) {
        if(c==L'\\') {++slashes;continue;}
        result.append(c==L'"' ? slashes*2+1 : slashes,L'\\');
        result+=c; slashes=0;
    }
    result.append(slashes*2,L'\\'); return result+L'"';
}
static PROCESS_INFORMATION start(const std::vector<std::wstring>& args,HANDLE output=nullptr) {
    std::wstring command;
    for(const auto& arg:args) {if(!command.empty())command+=L' ';command+=quoted(arg);}
    STARTUPINFOW startup{}; startup.cb=sizeof(startup);
    if(output) {
        startup.dwFlags=STARTF_USESTDHANDLES;
        startup.hStdOutput=output; startup.hStdError=output;
        startup.hStdInput=GetStdHandle(STD_INPUT_HANDLE);
    }
    PROCESS_INFORMATION process{};
    if(!CreateProcessW(args.front().c_str(),command.data(),nullptr,nullptr,output!=nullptr,
        CREATE_NO_WINDOW,nullptr,bundle.c_str(),&startup,&process))
        throw std::runtime_error("Cannot start local preparation/game (Windows error "+std::to_string(GetLastError())+")");
    return process;
}
static int prepare(const char* rom,char* exe,size_t exe_cap,char* error,size_t error_cap,
                   RecompLauncherCPrepareProgressFn progress,void* context) {
    HANDLE read=nullptr,write=nullptr;
    PROCESS_INFORMATION process{};
    try {
        SECURITY_ATTRIBUTES security{sizeof(security),nullptr,TRUE};
        if(!CreatePipe(&read,&write,&security,0) || !SetHandleInformation(read,HANDLE_FLAG_INHERIT,0))
            throw std::runtime_error("Cannot create local preparation progress pipe");
        process=start({(bundle/L"tools/bin/python3.14.exe").wstring(),L"-I",L"-X",L"utf8",L"-u",
            (bundle/L"payload/project/scripts/prepare-local.py").wstring(),L"--bundle",bundle.wstring(),
            L"--rom",wide(rom),L"--data",data.wstring()},write);
        CloseHandle(write);write=nullptr;
        std::string pending,ready,last_error;
        char buffer[4096]; DWORD count;
        while(ReadFile(read,buffer,sizeof(buffer),&count,nullptr) && count) {
            pending.append(buffer,count);
            size_t newline;
            while((newline=pending.find('\n'))!=std::string::npos) {
                std::string line=pending.substr(0,newline);pending.erase(0,newline+1);
                if(!line.empty() && line.back()=='\r')line.pop_back();
                if(line.rfind("progress\t",0)==0) {
                    auto tab=line.find('\t',9);
                    if(tab!=std::string::npos && progress)
                        progress(context,std::stof(line.substr(9,tab-9)),line.c_str()+tab+1);
                } else if(line.rfind("ready\t",0)==0) ready=line.substr(6);
                else if(line.rfind("error\t",0)==0) last_error=line.substr(6);
            }
        }
        CloseHandle(read);read=nullptr;
        WaitForSingleObject(process.hProcess,INFINITE);
        DWORD status=1; GetExitCodeProcess(process.hProcess,&status);
        CloseHandle(process.hThread);CloseHandle(process.hProcess);process={};
        if(status || ready.empty() || !fs::is_regular_file(fs::path(wide(ready))))
            throw std::runtime_error(last_error.empty() ? "Local preparation failed; see userdata/cache build.log" : last_error);
        if(ready.size()+1>exe_cap)throw std::runtime_error("Prepared executable path exceeds launcher capacity");
        std::snprintf(exe,exe_cap,"%s",ready.c_str());return 1;
    } catch(const std::exception& failure) {
        if(write)CloseHandle(write);
        if(read)CloseHandle(read);
        if(process.hProcess) {WaitForSingleObject(process.hProcess,INFINITE);CloseHandle(process.hThread);CloseHandle(process.hProcess);}
        std::snprintf(error,error_cap,"%s",failure.what());return 0;
    }
}
#else
static fs::path wide(const std::string& value) { return fs::path(value); }

static int prepare(const char* rom,char* exe,size_t exe_cap,char* error,size_t error_cap,
                   RecompLauncherCPrepareProgressFn progress,void* context) {
    int fd[2];
    if(pipe(fd)!=0) return 0;
    posix_spawn_file_actions_t actions;
    posix_spawn_file_actions_init(&actions);
    posix_spawn_file_actions_adddup2(&actions,fd[1],STDOUT_FILENO);
    posix_spawn_file_actions_adddup2(&actions,fd[1],STDERR_FILENO);
    posix_spawn_file_actions_addclose(&actions,fd[0]);
    posix_spawn_file_actions_addclose(&actions,fd[1]);
    std::string script=(bundle/"scripts/launch-linux.sh").string(), mode="--build-only";
    char* args[]={script.data(),mode.data(),const_cast<char*>(rom),nullptr};
    pid_t pid;
    int rc=posix_spawn(&pid,script.c_str(),&actions,nullptr,args,environ);
    posix_spawn_file_actions_destroy(&actions);
    close(fd[1]);
    if(rc) {close(fd[0]); std::snprintf(error,error_cap,"Cannot start preparation"); return 0;}
    FILE* stream=fdopen(fd[0],"r");
    std::string ready,last;
    char line[8192];
    while(std::fgets(line,sizeof line,stream)) {
        last=line;
        last.erase(last.find_last_not_of("\r\n")+1);
        unsigned done,total;
        if(last.starts_with("ready\t")) ready=last.substr(6);
        else if(progress && std::sscanf(line,"[%u/%u]",&done,&total)==2 && total)
            progress(context,float(done)/total,"Building native game");
    }
    fclose(stream);
    int status;
    while(waitpid(pid,&status,0)<0) {if(errno!=EINTR)return 0;}
    if(status || !fs::is_regular_file(ready) || ready.size()>=exe_cap) {
        std::snprintf(error,error_cap,"Preparation failed: %s",last.c_str());return 0;
    }
    std::snprintf(exe,exe_cap,"%s",ready.c_str());return 1;
}
#endif
int main(int argc,char** argv) {
    try {
        char* base=SDL_GetBasePath();
        if(!base) throw std::runtime_error("Cannot locate launcher directory");
        bundle=fs::path(wide(base));SDL_free(base);
        data=bundle/L"userdata";fs::create_directories(data/L"saves");
        fs::current_path(data);
        if(argc==3 && std::string(argv[1])=="--prepare-only") {
            char exe[4096]{},error[1024]{};
            int ok=prepare(argv[2],exe,sizeof exe,error,sizeof error,
                [](void*,float pct,const char* text){std::printf("%.2f %s\n",pct,text);},nullptr);
            std::printf("%s\n",ok ? exe : error);return ok ? 0 : 1;
        }
        sims::start_discord_presence();
        RecompLauncherCSettings settings{};
        settings.window_scale=3;settings.enable_audio=1;settings.audio_freq=48000;
        settings.volume=100;settings.player_src[0]=1;settings.output_method=2;
        settings.scanline_strength_pct=35;
        RecompLauncherCGameInfo info{};launcher_profile_apply("gba",&info);
        static const char* hashes[]={"fb5662172fadebf4577f6f6f163741fc041c11e6"};
        info.name="The Sims Bustin' Again";info.region="USA/Europe";info.num_players=1;
        info.known_sha1_hex=hashes;info.num_known_sha1=1;info.has_bios=0;
        const auto config=(data/L"config.ini").string(),binds=(data/L"keybinds.ini").string();
        sims::local_settings_load(data/L"config.ini",settings);
        const auto rom_cache=(data/L"rom.cfg").string(),save=(data/L"saves/game.sav").string();
        info.config_path=config.c_str();info.keybinds_path=binds.c_str();
        info.rom_cache_path=rom_cache.c_str();info.sram_path=save.c_str();
        info.setup_wizard_supported=1;
        info.rebuild_with_progress=&prepare;info.relaunch_after_rebuild=1;
        info.rebuild_busy_status="Preparing your native game";
        char rom[4096]{},exe[4096]{};
        int result=recomp_launcher_run_window("The Sims Bustin' Again — Launcher",&settings,&info,
            bundle.string().c_str(),nullptr,rom,sizeof rom);
        sims::local_settings_save(data/L"config.ini",settings);
        if(result==RECOMP_LAUNCHER_RESULT_QUIT)return 0;
        if(result!=RECOMP_LAUNCHER_RESULT_RELAUNCH || !recomp_launcher_relaunch_exe(exe,sizeof exe))
            throw std::runtime_error("Launcher did not produce a prepared native game");
        const fs::path player(wide(exe));
        #ifdef _WIN32
        SetEnvironmentVariableW(L"SIMS_DATA_DIRECTORY",data.c_str());
        const auto art = bundle / L"assets" / L"img";
        const auto title_resources = player.parent_path().parent_path() / L"title-resources";
        const bool has_title_art = fs::is_regular_file(art / L"title_wordmark.png") &&
                                   fs::is_regular_file(art / L"title-clean-background.png");
        if (!SetEnvironmentVariableW(L"SIMS_TITLE_RESOURCE_DIR", has_title_art ? title_resources.c_str() : nullptr))
            throw std::runtime_error("Cannot configure local title resources");
        auto process=start({player.wstring(),L"--config",(player.parent_path()/L"game.toml").wstring(),L"--no-launcher"});
        CloseHandle(process.hThread);CloseHandle(process.hProcess);return 0;
        #else
        const auto titles=player.parent_path()/"title-resources";
        if(setenv("SIMS_TITLE_RESOURCE_DIR",titles.c_str(),1) || setenv("SIMS_DATA_DIRECTORY",data.c_str(),1))
            throw std::runtime_error("Cannot configure player paths");
        execl(player.c_str(),player.c_str(),"--config",(player.parent_path()/"game.toml").c_str(),"--no-launcher",nullptr);
        throw std::runtime_error("Cannot start prepared game");
        #endif
    } catch(const std::exception& error) {
        #ifdef _WIN32
        MessageBoxW(nullptr,wide(error.what()).c_str(),L"The Sims Bustin' Again",MB_OK|MB_ICONERROR);
        #else
        SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR,"The Sims Bustin' Again",error.what(),nullptr);
        #endif
        return 1;
    }
}
