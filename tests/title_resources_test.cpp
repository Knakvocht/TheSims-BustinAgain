#include "sims_title_resources.h"
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>

#define CHECK(x) do { if (!(x)) { std::fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#x); return 1; } } while(0)
namespace fs=std::filesystem;

static std::vector<std::uint8_t> bytes(const fs::path& path) {
    std::ifstream in(path,std::ios::binary);
    return {std::istreambuf_iterator<char>(in),{}};
}
int main(int argc,char** argv) {
    CHECK(argc==4);
    const fs::path rom=fs::u8path(argv[1]), empty=fs::u8path(argv[2]), resources=fs::u8path(argv[3]);
    auto original=bytes(rom);
    CHECK(original.size()==0x01000000 && gba::sha1(original.data(),original.size()).hex()==sims::title_resources::kRomSha1);
    // A literal scan is not proof against computed references, but it does
    // guard the evidence used to choose this otherwise zero-filled region.
    const auto start=sims::title_resources::kRomBase+sims::title_resources::kStorage;
    const auto end=start+sims::title_resources::kSplashSize+sims::title_resources::kMenuSize;
    for (std::size_t i=0;i+4<=original.size();i+=4) {
        const auto value=sims::title_resources::read32(original.data()+i);
        CHECK(value<start || value>=end);
    }
    auto image=original;
    const char* error=nullptr;
    CHECK(_wputenv_s(L"SIMS_TITLE_RESOURCE_DIR",L"")==0);
    CHECK(sims::title_resources::prepare(image.data(),image.size(),&error)==gbarecomp::ModRomDataResult::Unchanged);
    CHECK(image==original);
    CHECK(_wputenv_s(L"SIMS_TITLE_RESOURCE_DIR",empty.c_str())==0);
    CHECK(sims::title_resources::prepare(image.data(),image.size(),&error)==gbarecomp::ModRomDataResult::Unchanged);
    CHECK(image==original);
    CHECK(_wputenv_s(L"SIMS_TITLE_RESOURCE_DIR",resources.c_str())==0);
    CHECK(sims::title_resources::prepare(image.data(),image.size(),&error)==gbarecomp::ModRomDataResult::Prepared);
    CHECK(image!=original);
    for(unsigned i=0;i<6;++i) {
        CHECK(sims::title_resources::read32(image.data()+sims::title_resources::kSplashTable+i*4)==0x08fe2808);
        CHECK(sims::title_resources::read32(image.data()+sims::title_resources::kMenuTable+i*4)==0x08fe5a98);
        CHECK(sims::title_resources::read32(image.data()+sims::title_resources::kOptionsTable+i*4)==0x08fe5a98);
    }
    CHECK(bytes(rom)==original);
    auto modified=original; modified[0]^=1; auto before=modified;
    CHECK(sims::title_resources::prepare(modified.data(),modified.size(),&error)==gbarecomp::ModRomDataResult::Failed);
    CHECK(modified==before);
    std::puts("PASS: missing resources fall back; supported ROM prepares all tables; changed ROM rejected; file unchanged");
}
