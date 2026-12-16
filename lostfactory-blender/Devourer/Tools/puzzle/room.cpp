// Decode the 48 puzzle resources using SDL2_image. No engine changes.
// Palette entry 0 is the non-drawn extent. Print a coverage report.
#include <SDL2/SDL.h>
#include <SDL2/SDL_image.h>
#include <array>
#include <string>
#include <vector>
#include <cstdio>
#include <cassert>
#include <fstream>
#include <algorithm>
#include <filesystem>
using namespace std;
using Surface=SDL_Surface;
int main(int n,char**args){
    if(n<3 || n>6){
        fprintf(stderr,"Usage: room stock-directory/ result-base [revealed-count [overlay-directory/ [integer-scale]]]\n");
        return 2;
    }
    const int W=592,H=544;
    const string stock=string(args[1])+"/",tag=args[2];
    const int revealed=n>3?atoi(args[3]):0;
    const string path=n>4?string(args[4])+"/":stock;
    auto *screen=SDL_CreateRGBSurfaceWithFormat(0,W,H,32,SDL_PIXELFORMAT_RGBA32);
    assert(screen);
    SDL_FillRect(screen,nullptr,0);
    vector<uint8_t> owner(W*H,255),volume(W*H,0);
    int k=0,x=0,y=0,l=0,tile=0,coverage=0, overlap=0;
    while(scanf("%d%d%d%d",&k,&x,&y,&l)==4){
        assert(tile++==k && l==k+1);
        char name[22];
        snprintf(name,sizeof(name),"PUZFAC%02d.png",k);
        string file=filesystem::exists(path+name)?path+name:stock+name;
        auto *s=IMG_Load(file.c_str());assert(s);
        bool indexed=s->format->BytesPerPixel==1;
        if(indexed){
            SDL_SetColorKey(s,1,0);
            auto *c=s->format->palette->colors;
            assert(c[0].r==0 && c[0].g==255 && c[0].b==255);
        }else{
            auto *rgba=SDL_ConvertSurfaceFormat(s,SDL_PIXELFORMAT_RGBA32,0);assert(rgba);
            SDL_FreeSurface(s);s=rgba;
            SDL_SetSurfaceBlendMode(s,SDL_BLENDMODE_BLEND);
        }
        int used=0,total=0,ov=0,direct=0;
        for(int r=0;r<s->h;++r){
            auto q=static_cast<const uint8_t*>(s->pixels)+r*s->pitch;
            for(int col=0;col<s->w;++col){
                if(!indexed)assert(q[col*4+3]==255 || q[col*4+3]==0);
                if(!(indexed?q[col]:q[col*4+3]))continue;
                int px=x+col,py=y+r;
                assert(px>=0 && px<W && py>=0 && py<H);
                ++total;
                if(px>=257&&px<416&&py>=189&&py<372)++used;
                if(indexed && k==47 && q[col]<8)++direct;
                if(l>revealed){
                    int a=py*W+px;
                    owner[a]=k;
                    if(volume[a]++){ov++;++overlap;}else ++coverage;
                }
            }
        }
        if(l>revealed){
            SDL_Rect at{x,y,s->w,s->h};SDL_BlitSurface(s,nullptr,screen,&at);
        }
        if(used)printf("%02d  %3d,%3d %3dx%-3d  ink=%5d   centre=%5d   overlap=%d  low=%d\n",k,x,y,s->w,s->h,total,used,ov,direct);
        SDL_FreeSurface(s);
    }
    assert(tile==48);
    printf("Visible %d / %d   overlap %d\n",coverage,W*H,overlap);
    assert(IMG_SavePNG(screen,(tag+".png").c_str())==0);
    ofstream(tag+".idx",ios::binary).write((const char*)owner.data(),owner.size());
    if(n>5){
        int z=atoi(args[5]);assert(z>0&&z<=6);
        SDL_Rect area{258,192,162,182};
        auto* crop=SDL_CreateRGBSurfaceWithFormat(0,area.w*z,area.h*z,32,SDL_PIXELFORMAT_RGBA32);
        assert(crop);
        SDL_SetSurfaceBlendMode(screen,SDL_BLENDMODE_NONE);
        assert(SDL_BlitScaled(screen,&area,crop,nullptr)==0);
        assert(IMG_SavePNG(crop,(tag+"-loupe.png").c_str())==0);
        SDL_FreeSurface(crop);
    }
    SDL_FreeSurface(screen);
}
