// RusMermaid. Game exporter for Copperjaw's three separately revealed puzzle sections.
// Uses the same illustrator's plate and shape as cut.cpp. The shared marks go on the cut,
// never across an unrelated character or building. Input coordinates are native puzzle pixels.
#define PUZZLE_ART_ONLY
#include "cut.cpp"
struct P { double x,y; };
using Path=vector<P>;
double side(P a,P b,P s){return (b.x-a.x)*(s.y-a.y)-(b.y-a.y)*(s.x-a.x);}
bool inside(P p,const Path& polygon){
    bool hit=false;
    for(size_t i=0,j=polygon.size()-1;i<polygon.size();j=i++){
        auto a=polygon[j],b=polygon[i];
        if((a.y>p.y)!=(b.y>p.y) && (side(a,b,p)>0)==(b.y>a.y))hit=!hit;
    }
    return hit;
}
double distanceTo(P p,const Path& seam){
    double d=1000.;
    for(size_t i=1;i<seam.size();i++){
        auto a=seam[i-1],b=seam[i];
        double u=b.x-a.x,v=b.y-a.y;
        double t=clamp(((p.x-a.x)*u+(p.y-a.y)*v)/(u*u+v*v),0.,1.);
        d=min(d,hypot(p.x-a.x-t*u,p.y-a.y-t*v));
    }
    return d;
}
// Preserve the original colours of paired backgrounds exactly. Over 255 colours across
// each pair, so these two game files use straight alpha (0 or 255) and 8 bit RGB.
void rgbaPNG(string path,int w,int h,const vector<Color>& pixels,const Bytes& mask){
    Bytes out{137,80,78,71,13,10,26,10},header,lines;
    beint(header,w);beint(header,h);
    header.insert(header.end(),{8,6,0,0,0});
    chunk(out,"IHDR",header);
    for(int y=0;y<h;++y){
        lines.push_back(0);
        for(int x=0;x<w;++x){
            int t=y*w+x;auto c=pixels[t];
            if(mask[t])lines.insert(lines.end(),{val(c.r),val(c.g),val(c.b),255});
            else lines.insert(lines.end(),{0,0,0,0});
        }
    }
    uLongf len=compressBound(lines.size());Bytes stream(len);
    if(compress2(stream.data(),&len,lines.data(),lines.size(),9)!=Z_OK)abort();
    stream.resize(len);chunk(out,"IDAT",stream);chunk(out,"IEND",{});
    ofstream f(path,ios::binary);f.write((const char*)out.data(),out.size());f.close();assert(f.good());
}
int main(int argc,char**argv){
    if(argc<3){cerr<<"segments uncut-base output-dir [inner-width outer-width] < layout.txt\n";return 1;}
    const string input=argv[1],out=string(argv[2])+"/";
    filesystem::create_directories(out);
    Art art(input+".png");assert(art.w==W&&art.h==H);
    Bytes old(W*H);
    ifstream file(input+".idx",ios::binary);file.read((char*)old.data(),old.size());assert(file.gcount()==int(old.size()));
    Bytes drawing=old,game=old;
    const double inner=argc>=4?atof(argv[3]):2.52,outer=argc>=5?atof(argv[4]):1.80;
    array<vector<Color>,48> locked;
    for(int pass:{0,1}){
    // Match the existing swatches so this edit touches only the junction under the truss.
    bool adjusted=pass==1;
    // Upper edge of the brow, under the lamp and around the boom heel.
    Path deck={{280,275},{289,279.1},{292.5,279.05},{295.7,277.6},{297.5,275.5},
        {298.8,271.1},{301,268.5},{305.7,265.2},{309.5,264.2},{310.1,261.2},
        {313.2,256.5},{316.7,253.9},{318.2,254.1},{321,257.9},{329.8,258.2},
        {336.1,258.5},{340.3,258.95},{343.8,260.8},{346.0,263.24},{348.45,266.28},
        {350.62,267.75},{353.3,268.40},{356.3,268.64},{360.35,268.17},
        {361.96,265.27},{362.15,262.2},{358.6,257.5},{357.4,255.1},
        {357.5,248.3},{359.9,242.9},{356.6,239.4},{357.2,233.6},{354,227},{355,217},{352,205}};
    // The line under the lower stringer flows into the existing brow joint.
    const Path stringer={{335.1,254.1},{337.9,256.91},{340.3,258.95}};
    if(!adjusted){
        auto pos=deck.erase(deck.begin()+15,deck.begin()+26);
        deck.insert(pos,{{338.5,259.1},{344.4,260.2},{350.0,263.6},{353.1,268.4},{357.4,270.1},
                         {360.9,268.4},{362.4,265.3},{362.2,262.2}});
    }
    Path crane=deck;
    if(adjusted){
        // Follow the marked underside from the lower stringer to the heel.
        auto pos=crane.erase(crane.begin()+15,crane.begin()+16);
        crane.insert(pos,{{332.9,258.13},{334.1,257.1},{334.8,254.2},{335.1,254.1},{337.9,256.91}});
    }
    crane.insert(crane.end(),{{340,196},{250,196},{250,281}});
    // Joint behind the lens. Keep both tooth rows, the socket and mandible on one cut.
    Path pivot={{340.35,258.93},{342.5,261.9},{344.3,264.1},{345.6,269.7},
        {345.2,276.5},{343.7,278.7},{345.4,283.2},{349,285.5},
        {349.2,290.9},{350.1,294.4},{349.4,300.1},{346.4,303.7},
        {342.2,305.2},{337.4,304.6},{331.8,306.3},{324,311.2},{317.2,316.2},
        {310.4,318.6},{304,321.5},{300.8,325.5},{296.6,327.9},{286,329.1}};
    if(!adjusted){pivot[0]={341,254};pivot[1]={341.1,259.5};pivot[2]={344.7,263.3};}
    Path face=pivot;face.insert(face.end(),{{268,332},{268,247},{336,247}});
    vector<Color> image(W*H);
    for(int i=0;i<W*H;i++){
        auto s=art.grid[i];assert(s.a==1.);
        image[i]=s.p;
        if(old[i]!=47)continue;
        int x=i%W,y=i/W;
        P p{x+.5,y+.5};
        drawing[i]=inside(p,crane)?48:inside(p,face)?49:47;
        // Follow each cut continuously in sub-pixel coordinates, feathering just
        // the outside half pixel. The warm-black core matches the other joints.
        double d=distanceTo(p,deck),e=distanceTo(p,pivot);
        if(inside(p,crane)&&p.y<259.3)e=100.;
        double seam=adjusted?min(min(d,e),distanceTo(p,stringer)):min(d,e);
        double ext=10.;
        for(int a=-3;a<=3;a++)for(int b=-3;b<=3;b++)if(old[i+a*W+b]!=47)ext=min(ext,hypot(a,b)-.5);
        double w=inner*.5+.115*sin(x*.33+y*.25)+.064*sin(y*.87-x*.43);
        double black=clamp((w+.78-seam)/1.41,0.,1.);
        double rim=clamp((outer+.46-ext)/1.44,0.,1.);
        double mix=max(.965*black,.925*rim);
        auto ink=Color{10.2,5.3,3.6};
        image[i]=s.p*(1.-mix)+ink*mix;
    }
    for(int i=0;i<W*H;++i){
        int n=drawing[i];
        game[i]=n==44?32:n==42?41:n==48?44:n==49?42:n;
    }
    if(!adjusted){
        for(int k:{42,44,47}){
            vector<Color> oldColours;
            for(int i=0;i<W*H;i++)if(game[i]==k)oldColours.push_back(image[i]);
            locked[k]=palette(oldColours);
        }
        continue;
    }
    for(int k:{40,41,42,44,47,48,49}){
        auto cc=regions(drawing,k);
        cout<<"art "<<k<<" components";
        for(auto& c:cc)cout<<" "<<c.size();
        assert(cc.size()==1);
        cout<<"\n";
    }
    vector<int> patch{32,40,41,42,44,47};
    int k,x,y,index;
    while(cin>>k>>x>>y>>index){
        if(find(patch.begin(),patch.end(),k)==patch.end())continue;
        assert(k==index-1);
        int w=0,h=0;
        for(int i=0;i<W*H;++i)if(game[i]==k){
            int a=i%W-x,b=i/W-y;
            if(a<0||b<0){cerr<<"Out of range "<<k<<" "<<a<<" "<<b<<"\n";return 2;}
            w=max(w,a+1);h=max(h,b+1);
        }
        if(k==40){w=96;h=137;}
        vector<Color> raster(w*h),colours;Bytes mask(w*h);
        for(int i=0;i<W*H;i++)if(game[i]==k){
            int t=(i/W-y)*w+(i%W-x);assert(t>=0 && t<w*h);
            mask[t]=255;raster[t]=image[i];colours.push_back(image[i]);
        }
        cout<<"game "<<k<<" "<<w<<" "<<h<<" "<<colours.size()<<"\n";
        if(k==32||k==41)rgbaPNG(out+part(k),w,h,raster,mask);
        else if(k==40)filesystem::copy_file(input+"/"+part(40),out+part(40),filesystem::copy_options::overwrite_existing);
        else{
            auto& ink=locked[k];
            for(int t=0;t<w*h;t++)if(mask[t])mask[t]=nearest(ink,raster[t]);
            save(out+part(k),w,h,ink,mask);
        }
    }
    ofstream(out+"art.ids",ios::binary).write((const char*)drawing.data(),drawing.size());
    ofstream(out+"game.ids",ios::binary).write((const char*)game.data(),game.size());
    }
}
