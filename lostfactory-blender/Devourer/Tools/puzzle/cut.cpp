// RusMermaid | Assemble an indexed custom Factory puzzle part. C++17, SDL2_image and zlib.
// Input art is supplied separately. No VCMI sources are needed or modified.
// ink.png back.png owner.idx outdir x y w h outline saturation relight [exact-cut-source-directory]
// Palette index 0 stays cyan. Each original ID is measured in the engine's 592 x 544 space.
#include <SDL2/SDL.h>
#include <SDL2/SDL_image.h>
#include <zlib.h>
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Byte=unsigned char;
using Bytes=vector<Byte>;
struct Color{
    double r=0,g=0,b=0;
    double operator[](int k)const{return k? k==1?g:b:r;}
    Color operator+(Color q)const{return {r+q.r,g+q.g,b+q.b};}
    Color operator*(double t)const{return{r*t,g*t,b*t};}
    double tone()const{return .29*r+.60*g+.11*b;}
    double d2(Color q)const{double dr=r-q.r,dg=g-q.g,db=b-q.b;return dr*dr*.9+dg*dg*1.4+db*db*.7;}
};
struct Sample{Color p;double a=0;};
struct Rect{int x,y,w,h;};
Sample bilinear(const Sample& u,const Sample& v,double t){return {u.p*(1-t)+v.p*t,u.a*(1-t)+v.a*t};}
int bounded(int a,int n){return min(max(0,a),n-1);}
struct Art{
    int w,h;
    vector<Sample> grid;
    Art(string path){
        auto *im=IMG_Load(path.c_str()); if(!im){cerr<<path<<" "<<IMG_GetError()<<"\n";exit(2);}
        auto *rgba=SDL_ConvertSurfaceFormat(im,SDL_PIXELFORMAT_RGBA32,0);assert(rgba);
        w=im->w;h=im->h;
        SDL_FreeSurface(im);grid.resize(w*h);
        for(int y=0;y<h;y++){
            auto p=(Byte*)rgba->pixels+rgba->pitch*y;
            for(int x=0;x<w;x++,p+=4){double a=p[3]/255.;grid[y*w+x]={{p[0]*a,p[1]*a,p[2]*a},a};}
        }
        SDL_FreeSurface(rgba);
    }
    Sample sample(double x,double y)const{
        int u=floor(x),v=floor(y);
        auto at=[&](int c,int r){return grid[bounded(r,h)*w+bounded(c,w)];};
        return bilinear(bilinear(at(u,v),at(u+1,v),x-u),bilinear(at(u,v+1),at(u+1,v+1),x-u),y-v);
    }
    // Area averaging in premultiplied colour. Each game pixel maps to a box in the drawing.
    Sample box(double u,double v,double w0,double h0,int n)const{
        Sample t;
        for(int i=0;i<n;++i)for(int j=0;j<n;++j){
            Sample r=sample(u+((i+.5)/n-.5)*w0-.5,v+((j+.5)/n-.5)*h0-.5);
            t.p=t.p+r.p;t.a+=r.a;
        }
        return{t.p*(1./(n*n)),t.a/(n*n)};
    }
};
void beint(Bytes&buf,unsigned int n){
    for(int b=24;b>=0;b-=8)buf.push_back(Byte((n>>b)&255));
}
void chunk(Bytes&dst,string k,const Bytes&v){
    beint(dst,v.size());auto at=dst.size();
    dst.insert(dst.end(),k.begin(),k.end());dst.insert(dst.end(),v.begin(),v.end());
    beint(dst,crc32(0,dst.data()+at,4+v.size()));
}
Byte val(double a){return Byte(clamp<int>(lround(a),0,255));}
void save(string name,int w,int h,const vector<Color>&pal,const Bytes&pix){
    assert(pal.size()<=256&&pix.size()==size_t(w*h));
    Bytes data{137,80,78,71,13,10,26,10},h0,clut;
    beint(h0,w);beint(h0,h);h0.insert(h0.end(),{8,3,0,0,0});
    chunk(data,"IHDR",h0);
    for(auto c:pal)clut.insert(clut.end(),{val(c.r),val(c.g),val(c.b)});
    chunk(data,"PLTE",clut);chunk(data,"tRNS",Bytes{0});
    Bytes raster;
    for(int y=0;y<h;y++){raster.push_back(0);raster.insert(raster.end(),pix.begin()+y*w,pix.begin()+(y+1)*w);}
    uLongf bound=compressBound(raster.size());Bytes deflated(bound);
    assert(compress2(deflated.data(),&bound,raster.data(),raster.size(),9)==Z_OK);
    deflated.resize(bound);chunk(data,"IDAT",deflated);chunk(data,"IEND",{});
    ofstream f(name,ios::binary);f.write((const char*)data.data(),data.size());f.close();assert(f.good());
}
struct Bucket {
    vector<Color> v;
    Color centre;
    double loss;
    int split;
    void measure(){
        Color s,ss;
        for(auto&c:v){s=s+c;ss=ss+Color{c.r*c.r,c.g*c.g,c.b*c.b};}
        centre=s*(1./v.size());loss=0;double high=-1;
        for(int i=0;i<3;i++){
            double r=(ss[i]-s[i]*centre[i])*(i==0?.9:i==1?1.4:.7);loss+=r;
            if(r>high){high=r;split=i;}
        }
    }
};
int nearest(const vector<Color>&p,Color c){
    int which=1;double best=1e30;
    for(size_t i=1;i<p.size();i++){
        double ds=p[i].d2(c);if(ds<best){which=int(i);best=ds;}
    }
    return which;
}
vector<Color> palette(const vector<Color>&c){
    vector<Bucket>b(1);b[0].v=c;b[0].measure();
    while(b.size()<255){
        auto&i=*max_element(b.begin(),b.end(),[](auto&u,auto&v){return u.loss<v.loss;});if(i.loss<.0001)break;
        stable_sort(i.v.begin(),i.v.end(),[k=i.split](auto&l,auto&r){return l[k]<r[k];});
        Bucket other;auto m=i.v.begin()+i.v.size()/2;
        other.v.assign(m,i.v.end());i.v.erase(m,i.v.end());i.measure();other.measure();b.push_back(move(other));
    }
    vector<Color> p{{0,255,255}};for(auto&i:b)p.push_back(i.centre);
    for(int i=0;i<5;i++){
        vector<int> counts(p.size());vector<Color> sums(p.size());
        for(auto v:c){int at=nearest(p,v);counts[at]++;sums[at]=sums[at]+v;}
        for(size_t j=1;j<p.size();j++)if(counts[j])p[j]=sums[j]*(1./counts[j]);
    }
    stable_sort(p.begin()+1,p.end(),[](Color a,Color b){return a.tone()<b.tone();});
    return p;
}
constexpr int W=592,H=544,X=279,Y=211,OldW=97,OldH=145;
// All masks must remain a single piece even with four-way connectivity.
// Move scraps enclosed by the boom or exhaust into the central piece.
vector<vector<int>> regions(const Bytes& owner,int k){
    vector<Byte> seen(owner.size());
    vector<vector<int>> islands;
    for(int i=0;i<int(owner.size());++i){
        if(seen[i]||owner[i]!=k)continue;
        vector<int> q{i};seen[i]=1;
        for(size_t j=0;j<q.size();++j){
            int p=q[j];
            for(int v:{p-1,p+1,p-W,p+W}){
                if(v<0||v>=int(owner.size())||abs(v%W-p%W)>1||seen[v]||owner[v]!=k)continue;
                seen[v]=1;q.push_back(v);
            }
        }
        islands.push_back(move(q));
    }
    sort(islands.begin(),islands.end(),[](const auto&a,const auto&b){return a.size()>b.size();});
    return islands;
}
string part(int k){return "PUZFAC"+(k<10?string("0"):string(""))+to_string(k)+".png";}

// Tones of the painted character. Keep firmer accents on the crane and eye at native size.
Color glaze(Color c,double sat,double gain){
    double l=c.tone();
    return (Color{l,l*.972,l*.93}*(1.-sat)+c*sat)*gain;
}
#ifndef PUZZLE_ART_ONLY
int main(int n,char**args){
    if(n!=12 && n!=13){cerr<<"ink.png fill.png owner.idx folder x y w h contour saturation light [neighbours/]\n";return 2;}
    Art art(args[1]),street(args[2]);
    Bytes id(W*H);ifstream mask(args[3],ios::binary);mask.read((char*)id.data(),id.size());assert(mask&&count(id.begin(),id.end(),47)==7458);
    string to=string(args[4])+"/";filesystem::create_directories(to);
    Rect fit{atoi(args[5]),atoi(args[6]),atoi(args[7]),atoi(args[8])};
    double ink=atof(args[9]),sat=atof(args[10]),light=atof(args[11]);
    int h=max(OldH,fit.y+fit.h-Y+3),w=max(OldW,fit.x+fit.w-X+3);
    assert(art.w==1024 && art.h==1536 && street.w==270 && street.h==340);
    double dx=975./fit.w,dy=1294./fit.h;
    // Trim only clear margins of the full-size printed illustration.
    auto sample=[&](double x,double y){
        return art.box(26+(x-fit.x+.5)*dx,134+(y-fit.y+.5)*dy,dx,dy,10);
    };
    vector<Sample> layer(w*h);
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        auto r=sample(X+x,Y+y);
        // Discard sparse dust in the cutout, keep the paired wisps.
        double a=clamp((r.a-.042)*1.11,0.,1.);
        layer[y*w+x]={r.p*(1./max(r.a,.0001)),a};
    }
    vector<Color> pixel(w*h),swatches;
    vector<double> paint(w*h);
    auto streetAt=[&](int u,int v){
        double ux=(u+.5)*1309./W-610.,uy=(v+.5)*1201./H-460.;
        assert(ux>=2&&ux<=street.w-2&&uy>=2&&uy<=street.h-2);
        return street.box(ux,uy,1309./W,1201./H,4).p;
    };
    Bytes stamp(w*h);
    array<int,48> added{};
    int st=0;
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int u=X+x,v=Y+y,k=id[v*W+u];
        bool original=k==47;
        // The child in red and the entire group of foreground figures are in front.
        bool protect=k!=40&&k!=42&&k!=47;
        auto s=layer[x+y*w];
        double a=s.a,neigh=a;
        Color smooth;double total=0;
        for(int j=max(y-3,0);j<=min(y+3,h-1);++j)
        for(int i=max(x-3,0);i<=min(x+3,w-1);++i){
            auto t=layer[j*w+i];double r=hypot(x-i,y-j);
            if(r<=1.45){total+=t.a;smooth=smooth+t.p*t.a;}
            neigh=max(neigh,t.a*clamp(ink+1.-r,0.,1.));
        }
        if(protect || (!original&&neigh<.35))continue;
        Color photo=glaze(s.p,sat,light);
        if(total>.03)photo=photo+(s.p+smooth*(-1./total))*.08;
        // Keep a dark warm edge like the other jigsaw pieces. Fill the old silhouette below.
        Color fill=streetAt(u,v);
        Color edge{18,9,6};
        double coverage=clamp(neigh*1.35,0.,1.);
        if(!original)coverage=1.;
        Color bg=fill*(1.-coverage)+edge*coverage;
        Color final=bg*(1.-a)+photo*a;
        st+=a>.5;
        stamp[y*w+x]=1;
        paint[y*w+x]=a;
        pixel[y*w+x]=final;
    }
    Bytes layout=id;
    for(int y=0;y<h;y++)for(int x=0;x<w;x++)
        if(stamp[y*w+x])layout[(Y+y)*W+X+x]=47;
    for(int k:{40,42,47}){
        auto parts=regions(layout,k);
        for(size_t j=1;j<parts.size();++j)for(int t:parts[j]){
            int x=t%W-X,y=t/W-Y;assert(x>=0 && y>=0 && x<w && y<h);
            if(k==47){
                assert(id[t]!=47);
                layout[t]=id[t];stamp[y*w+x]=0;
            }else{
                layout[t]=47;stamp[y*w+x]=1;pixel[y*w+x]=streetAt(x+X,y+Y);
            }
        }
    }
    for(int k:{40,42,47})assert(regions(layout,k).size()==1);
    // Match the soft ink around the other forty-seven illustration pieces.
    Color inkEdge{20,9,5};
    vector<Color> screen=pixel;
    int activew=0,activeh=0;
    for(int y=0;y<h;y++)for(int x=0;x<w;x++)if(stamp[y*w+x]){
        int i=y*w+x,u=X+x,v=Y+y,t=v*W+u;
        if(id[t]!=47)added[id[t]]++;
        activew=max(activew,x+1);activeh=max(activeh,y+1);
        double dist=5;
        for(int j=-3;j<=3;j++)for(int r=-3;r<=3;r++)
            if(layout[t+j*W+r]!=47)dist=min(dist,hypot(j,r));
        double outline=clamp((2.54-dist)/1.65,0.,1.)*(1.-paint[i]*.74);
        // The boiler's weight rests on the street just behind the child.
        double contact=exp(-pow((u-358.)/15.,2)-pow((v-351.)/4.5,2))*.85;
        double shade=max(outline,(1.-paint[i])*contact);
        screen[i]=pixel[i]*(1.-shade)+inkEdge*shade;
    }
    for(int y=0;y<h;y++)for(int x=0;x<w;x++)if(stamp[y*w+x]){
        int i=y*w+x;
        Color s=screen[i];double t=1;
        for(int j=max(0,y-1);j<=min(h-1,y+1);j++)for(int r=max(0,x-1);r<=min(w-1,x+1);r++){
            auto k=j*w+r;if(!stamp[k]||k==i)continue;
            double b=(r==x||j==y)?.063:.009;
            s=s+screen[k]*b;t+=b;
        }
        pixel[i]=s*(1./t);swatches.push_back(pixel[i]);
    }
    auto p=palette(swatches);
    for(size_t i=0;i<stamp.size();i++)if(stamp[i])stamp[i]=nearest(p,pixel[i]);
    Bytes trimmed;
    for(int y=0;y<activeh;y++)trimmed.insert(trimmed.end(),stamp.begin()+y*w,stamp.begin()+y*w+activew);
    save(to+part(47),activew,activeh,p,trimmed);
    cout<<"card "<<activew<<"x"<<activeh<<", pixels "<<swatches.size()<<", painted image "<<st<<" plus coverage of old mask and outline.\n";
    for(int k=0;k<47;k++)if(added[k])cout<<"touches "<<k<<" "<<added[k]<<"\n";
    if(n==13){
        int k,tx,ty,turn;
        while(cin>>k>>tx>>ty>>turn){
            if(!added[k])continue;
            auto*s=IMG_Load((string(args[12])+part(k)).c_str());
            assert(s&&s->format->BytesPerPixel==1);
            auto pal=s->format->palette;
            vector<Color> same(pal->ncolors);
            for(int i=0;i<pal->ncolors;i++){auto c=pal->colors[i];same[i]={double(c.r),double(c.g),double(c.b)};}
            Bytes tile(s->w*s->h);int sub=0;
            for(int y=0;y<s->h;y++)for(int x=0;x<s->w;x++){
                int u=tx+x-X,v=ty+y-Y;
                Byte t=((Byte*)s->pixels)[s->pitch*y+x];
                if(u>=0&&v>=0&&u<w&&v<h&&stamp[v*w+u]&&t){t=0;sub++;}
                tile[y*s->w+x]=t;
            }
            assert(sub==added[k]);
            save(to+part(k),s->w,s->h,same,tile);
            SDL_FreeSurface(s);
        }
    }
}

#endif
