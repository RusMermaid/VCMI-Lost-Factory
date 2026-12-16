// Export each of the 50 illustrated shapes as a precisely registered RGBA layer.
// Usage: layers Complete.png Overlay/art.ids Layers
#include <SDL2/SDL.h>
#include <SDL2/SDL_image.h>
#include <array>
#include <algorithm>
#include <vector>
#include <fstream>
#include <filesystem>
#include <cassert>
#include <cstdint>
#include <string>
#include <iostream>
#include <cstring>
int main(int argc,char**argv){
    assert(argc==4);
    constexpr int w=592,h=544;
    auto*raw=IMG_Load(argv[1]);assert(raw&&raw->w==w&&raw->h==h);
    auto*canvas=SDL_ConvertSurfaceFormat(raw,SDL_PIXELFORMAT_RGBA32,0);assert(canvas);SDL_FreeSurface(raw);
    std::vector<uint8_t> id(w*h),seen(w*h);
    std::ifstream in(argv[2],std::ios::binary);
    in.read((char*)id.data(),id.size());assert(in.gcount()==int(id.size()));
    std::string dir=std::string(argv[3])+"/";std::filesystem::create_directories(dir);
    std::ofstream reg(dir+"Registration.csv");reg<<"piece,visit,left,top,width,height,painted_pixels,filename\n";
    int total=0;
    for(int n=0;n<50;n++){
        int left=w,top=h,x1=0,y1=0,start=0,count=0;
        for(int i=0;i<w*h;i++)if(id[i]==n){
            left=std::min(left,i%w);top=std::min(top,i/w);
            x1=std::max(x1,i%w);y1=std::max(y1,i/w);
            start=i;count++;
        }
        assert(count>0);
        int visit=(n==44?32:n==42?41:n==48?44:n==49?42:n)+1;
        std::vector<int> q{start};seen[start]=1;
        for(size_t j=0;j<q.size();++j)for(int s:{-w,w,-1,1}){
            int t=q[j]+s;
            if(t>=0&&t<w*h&&std::abs(q[j]%w-t%w)<=1&&id[t]==n&&!seen[t]){
                seen[t]=1;q.push_back(t);
            }
        }
        assert(int(q.size())==count);
        auto dst=SDL_CreateRGBSurfaceWithFormat(0,x1+1-left,y1+1-top,32,SDL_PIXELFORMAT_RGBA32);
        SDL_FillRect(dst,nullptr,0);
        auto ptr=[](SDL_Surface*s,int x,int y){return static_cast<uint8_t*>(s->pixels)+s->pitch*y+x*4;};
        for(int t:q){
            auto*px=ptr(canvas,t%w,t/w);assert(px[3]==255);
            std::memcpy(ptr(dst,t%w-left,t/w-top),px,4);
        }
        std::string name="Piece-"+std::to_string(101+n).substr(1);
        if(n==47)name+="-Chassis";
        if(n==48)name+="-Lantern-crane";
        if(n==49)name+="-Jaws";
        if(n==40)name+="-Rear-street";
        name+=".png";
        if(IMG_SavePNG(dst,(dir+name).c_str())!=0)return 2;
        reg<<n+1<<","<<visit<<","<<left<<","<<top<<","<<dst->w<<","<<dst->h<<","<<count<<","<<name<<"\n";
        auto *hold=IMG_Load((dir+name).c_str());assert(hold);
        auto *stored=SDL_ConvertSurfaceFormat(hold,SDL_PIXELFORMAT_RGBA32,0);assert(stored);
        for(int v=0;v<dst->h;v++)for(int u=0;u<dst->w;u++)
            assert(std::memcmp(ptr(dst,u,v),ptr(stored,u,v),4)==0);
        SDL_FreeSurface(stored);SDL_FreeSurface(hold);SDL_FreeSurface(dst);total+=count;
    }
    assert(total==w*h);SDL_FreeSurface(canvas);
    std::cout<<"PASS 50 connected layers, "<<total<<" native RGBA pixels, no holes or shared pixels\n";
}
