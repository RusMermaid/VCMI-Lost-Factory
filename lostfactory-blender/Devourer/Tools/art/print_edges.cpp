// Hidden-line drawing of native mesh edges, excluding triangulation diagonals.
// Compile with c++ -std=c++17 -O3 print_edges.cpp -o print_edges
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using std::min;
using std::max;
using u8=unsigned char;
struct Vec { float x,y,z;
    Vec operator-(Vec a) const {return {x-a.x,y-a.y,z-a.z};}
    Vec operator+(Vec a) const {return {x+a.x,y+a.y,z+a.z};}
    Vec operator*(float f) const {return {x*f,y*f,z*f};}
    float len() const{return std::sqrt(x*x+y*y+z*z);}
    float dot(Vec b) const{return x*b.x+y*b.y+z*b.z;}
    float flat() const{return std::sqrt(x*x+y*y);}
    Vec cross(Vec a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
};
static float sat(float v){return min(1.f,max(0.f,v));}
struct Face {int a,b,c,style;};
struct Pix {u8 r,g,b;};
static Pix pixel(Vec c){
    return {u8(sat(c.x/255)*255+.5f),u8(sat(c.y/255)*255+.5f),u8(sat(c.z/255)*255+.5f)};
}
struct Raster {
    std::vector<float> z;
    std::vector<Pix> out;
    int n,form;
    Raster(int side,int grade):z(side*side,-100000),out(side*side,Pix{10,14,20}),n(side),form(grade){}
    void draw(Vec a,Vec b,Vec c,int bits,float width){
        Vec bc=c-b,ca=a-c,ab=b-a;
        Vec norm=ab.cross(c-a);
        // Retain both orientations. Front surfaces hide all edges behind.
        if(std::abs(norm.z)<.001f)return;
        int l=max(0,int(std::floor(min({a.x,b.x,c.x}))));
        int r=min(n-1,int(std::ceil(max({a.x,b.x,c.x}))));
        int t=max(0,int(std::floor(min({a.y,b.y,c.y}))));
        int d=min(n-1,int(std::ceil(max({a.y,b.y,c.y}))));
        float den=1.f/norm.z;
        Vec normal=norm*(std::copysign(1.f,norm.z)/norm.len());
        float diff=.5f+.5f*normal.dot({-.41f,-.797f,.445f});
        float edge=.4f+.6f*diff;
        float hue=0.f;
        int material=bits>>8;
        if(material>=6 && material<=10)hue=.83f;
        if(material==9||material>=12)hue=1.f;
        if(material==17||material==18)hue=.35f;
        if(form && material==5)hue=.62f;
        Vec base=(Vec{31,47,63}*(1-hue)+Vec{63,44,34}*hue)*(.55f+diff*.43f);
        Vec line=(Vec{196,222,243}*(1-hue)+Vec{255,197,136}*hue)*edge;
        float wa=bits&1?width*bc.flat()*std::abs(den):0;
        float wb=bits&2?width*ca.flat()*std::abs(den):0;
        float wc=bits&4?width*ab.flat()*std::abs(den):0;
        auto fill=pixel(base);
        auto ink=pixel(line);
        for(int y=t;y<=d;y++){
            for(int x=l;x<=r;x++){
                float u=((y+.5f-b.y)*bc.x-(x+.5f-b.x)*bc.y)*den;
                float v=((y+.5f-c.y)*ca.x-(x+.5f-c.x)*ca.y)*den;
                float w=1-u-v;
                if(min({u,v,w}) < -1.e-5f)continue;
                int j=y*n+x;
                float depth=a.z*u+b.z*v+c.z*w;
                if(depth<z[j])continue;
                z[j]=depth;
                out[j]=u<wa||v<wb||w<wc ? ink:fill;
            }
        }
    }
    void contact(){
        // Slight ambient recess shading. Each output pixel reads depth only.
        struct Sample{int r,offset;};
        std::vector<Sample> readings;
        for(int r:{1,5,17,45}){
            for(int k=0;k<8;k++){
                int a=int(std::round(r*std::cos(k*.785398163f+.107f*r)));
                int b=int(std::round(r*std::sin(k*.785398163f+.107f*r)));
                readings.push_back({r,b*n+a});
            }
        }
        for(int y=46;y<n-46;y++)for(int x=46;x<n-46;x++){
            int j=y*n+x;
            if(z[j]<-90000)continue;
            float shade=0;int silhouette=0;
            for(auto sample: readings){
                float dz=z[j+sample.offset]-z[j];
                if(sample.r==1 && dz< -8)silhouette++;
                shade+=sat(dz/sample.r-.75f)*sat(1.f-(dz/sample.r)*.028f);
            }
            Pix q=out[j];
            Vec p{float(q.r),float(q.g),float(q.b)};
            p=p*(1-.72f*shade/32);
            if(silhouette>=1)p=p*.46f+Vec{231,222,195}*.54f;
            out[j]=pixel(p);
        }
    }
};
int main(int argc,char**argv){
    if(argc!=6)return 1;
    std::ifstream f(argv[1],std::ios::binary);
    int vcount=0,count=0;
    f.read((char*)&vcount,4);f.read((char*)&count,4);
    assert(f&&vcount>0&&count>0);
    std::vector<Vec> vertices(vcount);
    std::vector<Face> faces(count);
    f.read((char*)vertices.data(),sizeof(Vec)*vcount);f.read((char*)faces.data(),sizeof(Face)*count);
    assert(f);
    int full=std::atoi(argv[3]);
    Raster r(full,std::atoi(argv[4]));
    for(auto &v:vertices)v=v*float(full);
    float width=std::atof(argv[5]);
    for(auto face:faces)r.draw(vertices.at(face.a),vertices.at(face.b),vertices.at(face.c),face.style,width);
    r.contact();
    std::ofstream w(argv[2],std::ios::binary);
    w<<"P6\n"<<full<<" "<<full<<"\n255\n";
    w.write((char*)r.out.data(),sizeof(Pix)*r.out.size());
    assert(w);
}
