#pragma once

// Optional, privately staged native BG resources for the exact multilingual
// rev0 cartridge. ROM changes are made only to the runtime's staged copy.
#include "runtime.h"
#include "sha1.h"
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <system_error>
#include <vector>

namespace sims::title_resources {
namespace fs = std::filesystem;
// The startup code copies ROM 0x00fdba28..0x00fde220 into EWRAM,
// including zero bytes. Keep replacement resources beyond that image.
// For this exact ROM, an aligned-word scan found no values into this range.
// This is evidence against literal references, not proof against computed ones.
constexpr std::size_t kStorage = 0x00fe2808;
constexpr std::size_t kSplashSize = 12944, kMenuSize = 4232;
constexpr std::size_t kSplashTable = 0x00d741cc, kMenuTable = 0x00d741b4;
constexpr std::size_t kOptionsTable = 0x00d71f24;
constexpr std::uint32_t kRomBase = 0x08000000;
constexpr const char* kRomSha1 = "fb5662172fadebf4577f6f6f163741fc041c11e6";
constexpr std::array<std::uint32_t, 6> kSplashPointers = {
    0x08fbe320, 0x08fbfac8, 0x08fc10b8, 0x08fc29a0, 0x08fc4110, 0x08fc594c};
constexpr std::array<std::uint32_t, 6> kMenuPointers = {
    0x08fa1048, 0x08fa17f4, 0x08fa1efc, 0x08fa2674, 0x08fa2dcc, 0x08fa34d4};

inline std::uint32_t read32(const std::uint8_t* p) {
    return std::uint32_t(p[0]) | (std::uint32_t(p[1]) << 8) |
           (std::uint32_t(p[2]) << 16) | (std::uint32_t(p[3]) << 24);
}
inline void write32(std::uint8_t* p, std::uint32_t n) {
    for (unsigned i=0; i<4; ++i) p[i]=static_cast<std::uint8_t>(n >> (8*i));
}
inline bool read_resource(const fs::path& path, std::size_t size, unsigned side,
                          std::vector<std::uint8_t>& result) {
    std::error_code ec;
    if (fs::file_size(path,ec)!=size || ec) return false;
    std::ifstream file(path, std::ios::binary);
    if (!file) return false;
    result.assign(std::istreambuf_iterator<char>(file), {});
    if (result.size()!=size || result[0]!=0x98 || result[1]!=0 ||
        result[2]!=side || result[3]!=0 || result[4]!=side || result[5]!=0)
        return false;
    const unsigned n=side*side;
    for (unsigned i=0; i<n; ++i)
        if (result[6+i*2]!=(i&255) || result[7+i*2]!=(i>>8)) return false;
    if (result[6+n*2]!=((n*64)&255) || result[7+n*2]!=((n*64)>>8)) return false;
    return std::none_of(result.begin()+8+n*2, result.end(), [](auto value){return value==0;});
}

inline gbarecomp::ModRomDataResult prepare(std::uint8_t* data, std::size_t size,
                                          const char** error) {
#ifdef _WIN32
    const wchar_t* directory=_wgetenv(L"SIMS_TITLE_RESOURCE_DIR");
#else
    const char* directory=std::getenv("SIMS_TITLE_RESOURCE_DIR");
#endif
    if (!directory || !*directory) return gbarecomp::ModRomDataResult::Unchanged;
    const fs::path folder(directory);
    const auto splashPath=folder / "title-splash.resource";
    const auto menuPath=folder / "title-menu.resource";
    std::error_code ec1,ec2;
    const bool hasSplash=fs::exists(splashPath,ec1),hasMenu=fs::exists(menuPath,ec2);
    if (!ec1 && !ec2 && !hasSplash && !hasMenu) return gbarecomp::ModRomDataResult::Unchanged;
    auto fail=[&](const char* reason) { if(error) *error=reason; return gbarecomp::ModRomDataResult::Failed; };
    if (ec1 || ec2 || !hasSplash || !hasMenu) return fail("Title resources are incomplete or inaccessible");
    std::vector<std::uint8_t> splash,menu;
    if (!read_resource(splashPath,kSplashSize,14,splash) || !read_resource(menuPath,kMenuSize,8,menu))
        return fail("Title resources are invalid");
    if (!data || size!=0x01000000 || gba::sha1(data,size).hex()!=kRomSha1)
        return fail("Title resources require the supported original ROM");
    if (!std::all_of(data+kStorage,data+kStorage+kSplashSize+kMenuSize,[](auto b){return b==0;}))
        return fail("Title resource area differs from the supported ROM");
    for (unsigned i=0; i<6; ++i)
        if (read32(data+kSplashTable+i*4)!=kSplashPointers[i] ||
            read32(data+kMenuTable+i*4)!=kMenuPointers[i] ||
            read32(data+kOptionsTable+i*4)!=kMenuPointers[i])
            return fail("Title resource pointers differ from the supported ROM");
    std::copy(splash.begin(),splash.end(),data+kStorage);
    std::copy(menu.begin(),menu.end(),data+kStorage+kSplashSize);
    for (unsigned i=0; i<6; ++i) {
        write32(data+kSplashTable+i*4,kRomBase+kStorage);
        write32(data+kMenuTable+i*4,kRomBase+kStorage+kSplashSize);
        write32(data+kOptionsTable+i*4,kRomBase+kStorage+kSplashSize);
    }
    return gbarecomp::ModRomDataResult::Prepared;
}
} // namespace sims::title_resources
