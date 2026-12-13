// Encode locally prepared title inputs as native 8bpp GBA BG resources.
// Inputs and outputs contain private artwork or ROM-derived pixels; do not distribute them.
#define STB_IMAGE_IMPLEMENTATION
#include "stb_image.h"
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>

static void u16(std::vector<std::uint8_t>& out, unsigned n) {
    out.push_back(n & 255); out.push_back((n >> 8) & 255);
}
static bool encode(const char* artwork, const char* background_path, const char* palette_path,
                   const char* output, int x0, int y0, int pixels) {
    int w=0,h=0,channels=0;
    stbi_uc* image=stbi_load(artwork,&w,&h,&channels,4);
    int bw=0,bh=0,bc=0;
    stbi_uc* background=stbi_load(background_path,&bw,&bh,&bc,3);
    int cw=0,ch=0,cc=0;
    stbi_uc* clean=stbi_load("clean-background.png",&cw,&ch,&cc,3);
    std::array<stbi_uc*,6> locale_images{};
    const char* langs[]={"en","nl","fr","de","it","es"};
    bool locales_ok=true;
    for (int i=0;i<6;++i) {
        std::string path="decoded-";
        path += pixels==112 ? "splash-" : "menu-";
        path += langs[i]; path += ".png";
        int lw=0,lh=0,lc=0;
        locale_images[i]=stbi_load(path.c_str(),&lw,&lh,&lc,3);
        if(!locale_images[i] || lw!=pixels || lh!=pixels) locales_ok=false;
    }
    if (!image || w<=0 || h<=0 || !background || bw!=240 || bh!=160 || !clean || cw*2!=ch*3 || !locales_ok) {
        std::fprintf(stderr,"Cannot load wordmark or original background: %s / %s\n",artwork,background_path);
        for(auto* p:locale_images) stbi_image_free(p);
        stbi_image_free(clean);
        stbi_image_free(background);
        stbi_image_free(image); return false;
    }
    std::ifstream input(palette_path,std::ios::binary);
    std::vector<std::uint8_t> palette((std::istreambuf_iterator<char>(input)),{});
    if (palette.size()<512) { std::fprintf(stderr,"Missing palette: %s\n",palette_path); for(auto* p:locale_images) stbi_image_free(p); stbi_image_free(clean); stbi_image_free(background); stbi_image_free(image); return false; }
    std::array<std::array<int,3>,256> colors{};
    for (int i=0;i<256;++i) {
        unsigned c=palette[i*2] | (unsigned(palette[i*2+1])<<8);
        colors[i] = {int(c&31),int((c>>5)&31),int((c>>10)&31)};
    }
    int side=pixels/8, n=side*side;
    std::vector<std::uint8_t> data;
    data.reserve(8+n*2+n*64);
    data.push_back(0x98); data.push_back(0); u16(data,side); u16(data,side);
    for(int i=0;i<n;++i) u16(data,i);
    u16(data,n*64);
    unsigned recovered=0;
    for(int tile_y=0;tile_y<side;++tile_y) for(int tile_x=0;tile_x<side;++tile_x)
      for(int py=0;py<8;++py) for(int px=0;px<8;++px) {
        // Sample a clean background concept at the original screen location.
        // Blend its boundary to adjacent pixels of the original BG layer.
        int gx=x0+tile_x*8+px, gy=y0+tile_y*8+py;
        // A small weighted neighborhood smooths the generated gradient before
        // the GBA palette conversion; it does not blur the foreground wordmark.
        int sum[3]={}, sample_count=0;
        for(int oy=-1;oy<=1;++oy) for(int ox=-1;ox<=1;++ox) {
            int nx=std::clamp(gx+ox,0,239), ny=std::clamp(gy+oy,0,159);
            int sx0=nx*cw/240,sx1=std::max(sx0+1,(nx+1)*cw/240);
            int sy0=ny*ch/160,sy1=std::max(sy0+1,(ny+1)*ch/160);
            int sample_weight=(ox==0 ? 2 : 1)*(oy==0 ? 2 : 1);
            for(int sy=sy0;sy<sy1;++sy) for(int sx=sx0;sx<sx1;++sx) {
                const auto* p=clean+(sy*cw+sx)*3;
                for(int c=0;c<3;++c) sum[c]+=p[c]*sample_weight;
                sample_count+=sample_weight;
            }
        }
        int composed[3]={sum[0]/sample_count,sum[1]/sample_count,sum[2]/sample_count};
        // Recover original BG pixels when at least two locale resources agree
        // and the value is consistent with the estimated clean background.
        // Shared logo pixels may still agree, so this is a conservative visual
        // heuristic, not proof of the hidden original pixel.
        const int li=((gy-y0)*pixels+(gx-x0))*3;
        int best_votes=0,best_dist=901,best_locale=-1;
        for(int i=0;i<6;++i) {
            const auto* p=locale_images[i]+li;
            int d0=int(p[0])-composed[0],d1=int(p[1])-composed[1],d2=int(p[2])-composed[2];
            int dist=d0*d0+d1*d1+d2*d2;
            if(dist>900) continue;
            int votes=0;
            for(int j=0;j<6;++j) {
                const auto* q=locale_images[j]+li;
                if(p[0]==q[0] && p[1]==q[1] && p[2]==q[2]) ++votes;
            }
            if(votes>=2 && (votes>best_votes || (votes==best_votes && dist<best_dist))) {
                best_votes=votes; best_dist=dist; best_locale=i;
            }
        }
        if(best_locale>=0 && pixels!=64) {
            const auto* p=locale_images[best_locale]+li;
            for(int c=0;c<3;++c) composed[c]=p[c];
            ++recovered;
        }
        int dl=gx-x0,dr=x0+pixels-1-gx,dt=gy-y0,db=y0+pixels-1-gy;
        int side_distance=std::min(dl,dr);
        // Blend to the original pixel at the *same* coordinate, avoiding a
        // one-pixel shift at left/right edges. Reject clear old-logo pixels.
        if(side_distance<16) {
            const auto* original=background+(gy*240+gx)*3;
            int d0=int(original[0])-composed[0],d1=int(original[1])-composed[1],d2=int(original[2])-composed[2];
            if(d0*d0+d1*d1+d2*d2<=1600) {
                for(int c=0;c<3;++c) composed[c]=(original[c]*(16-side_distance)+composed[c]*side_distance)/16;
            }
        }
        // Preserve the existing top/bottom transition without taking pixels
        // from the original logo itself near the top edge.
        int vertical_distance=std::min(dt,db);
        if(vertical_distance<8) {
            int by=vertical_distance==dt ? y0-1 : y0+pixels;
            const auto* border=background+(by*240+gx)*3;
            for(int c=0;c<3;++c) composed[c]=(border[c]*(8-vertical_distance)+composed[c]*vertical_distance)/8;
        }
        // For the menu keep the smooth clean-background estimate and blend
        // its edges to the captured original layer above. The original base
        // contains a flat logo-sized rectangle and must not be used wholesale.
        // In the six bottom rows, preferentially recover the original dark
        // texture where at least four language variants agree. Avoid bright
        // pixels that could be part of an old localized title.
        if(pixels==64 && gy-y0>=58) {
            int winner=-1,votes_best=0;
            for(int i=0;i<6;++i) {
                const auto* p=locale_images[i]+li;
                if(std::max({p[0],p[1],p[2]})>48) continue;
                int votes=0;
                for(int j=0;j<6;++j) {
                    const auto* q=locale_images[j]+li;
                    if(p[0]==q[0] && p[1]==q[1] && p[2]==q[2]) ++votes;
                }
                if(votes>=4 && votes>votes_best) {winner=i;votes_best=votes;}
            }
            if(winner>=0) {
                const auto* p=locale_images[winner]+li;
                for(int c=0;c<3;++c) composed[c]=p[c];
            }
        }
        const int logo_size=pixels==112 ? 84 : 48;
        const int logo_x=(240-logo_size)/2;
        const int logo_y=pixels==112 ? 20 : 12;
        int logo_coverage=0;
        if(gx>=logo_x && gx<logo_x+logo_size && gy>=logo_y && gy<logo_y+logo_size) {
            int sx0=(gx-logo_x)*w/logo_size, sx1=std::max(sx0+1,(gx-logo_x+1)*w/logo_size);
            int sy0=(gy-logo_y)*h/logo_size, sy1=std::max(sy0+1,(gy-logo_y+1)*h/logo_size);
            long long premul[3]={}, alpha=0, count=0;
            for(int sy=sy0;sy<sy1;++sy) for(int sx=sx0;sx<sx1;++sx) {
                const auto* p=image+(sy*w+sx)*4;
                int a=(pixels==64 && p[3]<24) ? 0 : p[3];
                for(int c=0;c<3;++c) premul[c]+=int(p[c])*a;
                alpha+=a; ++count;
            }
            logo_coverage=int(alpha/count);
            // After downsampling, discard very faint isolated coverage in the
            // small logo; it otherwise quantizes to colored specks on dark BG.
            // Keep the large splash untouched and preserve stronger edges.
            if(pixels!=64 || logo_coverage>=56) {
                for(int c=0;c<3;++c) composed[c]=int((premul[c]+(255*count-alpha)*composed[c])/(255*count));
            } else {
                logo_coverage=0;
            }
        }
        // The small-logo background is nearly black here. Suppress isolated
        // dark chromatic specks only where the wordmark has no meaningful
        // coverage; do not desaturate the visible letters or tape.
        if(pixels==64 && logo_coverage==0 && gx>=92 && gx<150 && gy>=12 && gy<60 &&
           std::max({composed[0],composed[1],composed[2]})<60) {
            // Match the native menu's neutral dark base color. Other near-black
            // RGB values can map to colored GBA palette entries, creating dots.
            for(int c=0;c<3;++c) composed[c]=16;
        }
        // GBA colors are discrete; ordered dithering of the background only
        // distributes intermediate shades instead of producing hard bands.
        int best=1, second=1, score=1000000, second_score=1000000;
        for(int i=1;i<256;++i) {
            int r=composed[0]-colors[i][0]*255/31,g=composed[1]-colors[i][1]*255/31,b=composed[2]-colors[i][2]*255/31;
            int d=r*r+g*g+b*b;
            if(d<score){second=best;second_score=score;score=d;best=i;}
            else if(d<second_score && colors[i]!=colors[best]) {second=i;second_score=d;}
        }
        if(pixels!=64 && logo_coverage<16 && colors[best]!=colors[second]) {
            int dot=0, span=0;
            for(int c=0;c<3;++c) {
                int a=colors[best][c]*255/31, b=colors[second][c]*255/31;
                dot+=(composed[c]-a)*(b-a); span+=(b-a)*(b-a);
            }
            static constexpr int matrix[4][4]={{0,8,2,10},{12,4,14,6},{3,11,1,9},{15,7,13,5}};
            if(span>0 && dot>0 && dot*16>span*matrix[gy&3][gx&3]) best=second;
        }
        data.push_back(static_cast<std::uint8_t>(best));
      }
    stbi_image_free(image);
    stbi_image_free(background);
    stbi_image_free(clean);
    for(auto* p:locale_images) stbi_image_free(p);
    std::ofstream out(output,std::ios::binary);
    out.write(reinterpret_cast<const char*>(data.data()),data.size());
    if (!out) { std::fprintf(stderr,"Cannot write %s\n",output); return false; }
    std::printf("%s: %zu bytes, %dx%d source %dx%d, %u estimated original pixels\n",output,data.size(),pixels,pixels,w,h,recovered);
    return true;
}
int main() {
    return !(encode("wordmark.png", "splash-background.png", "splash.palette.bin",
                    "title-splash.resource",64,16,112) &&
             encode("wordmark.png", "menu-background.png", "menu.palette.bin",
                    "title-menu.resource",88,8,64));
}
