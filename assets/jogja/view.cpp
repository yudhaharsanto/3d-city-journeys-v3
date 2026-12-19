#include <vector>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <algorithm>
#include <cstdint>
#include <omp.h>
using namespace std;
struct V{
 float x,y,z;
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(float t)const{return {x*t,y*t,z*t};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit()const{return *this*(1.f/sqrtf(dot(*this)+1e-21f));}
};
struct Face{ V a,b,c;float col,t,id;};
struct Raster{V a,b,c;int index;};
struct Attr{V N,rgb;int type;};
struct Cam{V c,u,v,d;float zoom;int W,H;bool ortho;
 V to(V p)const{p=p-c;return {p.dot(u),p.dot(v),p.dot(d)};}
 V screen(V p)const{float a=ortho?1:1/p.z;return {W*.5f+p.x*zoom*a,H*.5f+p.y*zoom*a,ortho?1700.f-p.z:a};}
};
const int K=48;const int threads=8;
struct Buffer{
 vector<float>Z;vector<int>I;int w,h;
 void clear(int W,int H,bool col){w=W;h=H;Z.assign(w*h,0);if(col)I.assign(w*h,-1);}
};
vector<Face> F;vector<Attr>A;int nstat;
void draw(Cam cam,Buffer &buf,int start,int end){
 int W=cam.W,H=cam.H,ny=(H+K-1)/K;
 vector<vector<Raster>> bin(threads*ny);
 #pragma omp parallel num_threads(threads)
 {
 int tid=omp_get_thread_num();
 auto insert=[&](V X,V Y,V Z,int i){
 V a=cam.screen(X),b=cam.screen(Y),c=cam.screen(Z);
 if(max({a.x,b.x,c.x})<0||min({a.x,b.x,c.x})>=W)return;
 int y0=max(0,(int)min({a.y,b.y,c.y})),y1=min(H-1,(int)max({a.y,b.y,c.y}));
 if(y1<y0)return;
 if(fabs((b.x-a.x)*(c.y-a.y)-(c.x-a.x)*(b.y-a.y))<.023f)return;
 for(int k=y0/K;k<=y1/K;k++)bin[tid*ny+k].push_back({a,b,c,i});
 };
 #pragma omp for schedule(static)
 for(int i=start;i<end;i++){
 auto &f=F[i];V a=cam.to(f.a),b=cam.to(f.b),c=cam.to(f.c);
 if(cam.ortho){insert(a,b,c,i);continue;}
 const float near=.21f;
 if(max({a.z,b.z,c.z})<near)continue;
 if(min({a.z,b.z,c.z})<near){
 V p[]={a,b,c,a},v[5];int m=0;
 for(int j=0;j<3;j++){
 V x=p[j],y=p[j+1];if(x.z>=near)v[m++]=x;
 if((x.z>=near)!=(y.z>=near))v[m++]=x+(y-x)*((near-x.z)/(y.z-x.z));
 }
 for(int j=2;j<m;j++)insert(v[0],v[j-1],v[j],i);
 }else insert(a,b,c,i);
 }
 #pragma omp for schedule(dynamic)
 for(int k=0;k<ny;k++){
 for(int n=0;n<threads;n++)
 for(auto &r:bin[n*ny+k]){
 V a=r.a,b=r.b,c=r.c;
 int y0=max(k*K,(int)ceilf(min({a.y,b.y,c.y}))),y1=min({H-1,k*K+K-1,(int)max({a.y,b.y,c.y})});
 V e=b-a,g=c-a;
 float det=e.x*g.y-e.y*g.x;
 float dzdx=(e.z*g.y-e.y*g.z)/det,dzdy=(e.x*g.z-e.z*g.x)/det;
 if(a.y>b.y)swap(a,b);if(a.y>c.y)swap(a,c);if(b.y>c.y)swap(b,c);
 float ac=(c.x-a.x)/(c.y-a.y),ab=(b.x-a.x)/(b.y-a.y+1e-25f),bc=(c.x-b.x)/(c.y-b.y+1e-25f);
 for(int y=y0;y<=y1;y++){
 float x=a.x+(y-a.y)*ac,u=y<b.y?a.x+(y-a.y)*ab:b.x+(y-b.y)*bc;
 if(x>u)swap(x,u);
 int x0=max(0,(int)ceilf(x)),x1=min(W-1,(int)u);
 float z0=a.z+(y-a.y)*dzdy;
 int off=y*W;
 for(int j=x0;j<=x1;j++){
 float z=z0+(j-a.x)*dzdx;int h=off+j;
 if(z>buf.Z[h]){buf.Z[h]=z;if(!cam.ortho)buf.I[h]=r.index;}
 }
 }
 }
 }
 }
}
V rgb(int c){return {float(c>>16&255),float(c>>8&255),float(c&255)};}
V sun=V{.78,-.62,1.1}.unit(),su=sun.cross({0,0,1}).unit(),sv=su.cross(sun);
struct Shadow{
 Buffer b;Cam cam;
 void init(int N,float length,V origin,int start,int end){
 cam={origin+sun*1300,su,sv,sun*(-1),N/length,N,N,true};
 b.clear(N,N,false);draw(cam,b,start,end);
 }
 float visibility(V p,float nd){
 V a=cam.screen(cam.to(p));int x=int(a.x),y=int(a.y);
 if(x<2||x>b.w-3||y<2||y>b.h-3)return 1;
 float z=a.z+(.48f+1.1f*(1-nd))/cam.zoom+.009f;
 auto f=b.Z.data()+y*b.w+x;
 float u=a.x-x,v=a.y-y;
 return ((f[0]<=z)*(1-u)+(f[1]<=z)*u)*(1-v)+((f[b.w]<=z)*(1-u)+(f[b.w+1]<=z)*u)*v;
 }
}wide,mid,nearby,mov;
void attrs(int start,int end){
 A.resize(end);
 for(int j=start;j<end;j++){
 auto &f=F[j];A[j]={(f.b-f.a).cross(f.c-f.a).unit(),rgb(int(f.col)),int(f.t)};
 }
}
extern "C" void setup(Face*data,int n){
 F.assign(data,data+n);nstat=n;attrs(0,n);
 wide.init(5120,1380,{53,-19,0},0,n);
 mid.init(5376,478,{146,-12,0},0,n);
 nearby.init(3584,115,{5,-7,0},0,n);
}
float sat(float f){return max(0.f,min(1.f,f));}
float fract(float f){return f-floorf(f);}
float phash(int x,int y){
 uint32_t h=uint32_t(x)*0x9e3779b9u+uint32_t(y)*0x5bd1e995u;h=(h^(h>>16))*0x21f0aaadu;return (h^(h>>15))*(1.f/4294967296.f);
}
float noise(float a,float b){
 float x=floorf(a),y=floorf(b);float u=a-x,v=b-y;
 return ((1-u)*phash(x,y)+u*phash(x+1,y))*(1-v)+((1-u)*phash(x,y+1)+u*phash(x+1,y+1))*v-.5f;
}
Buffer img;
extern "C" void render(Face*data,int count,V *view,int W,int H,float lens,uint8_t *pix,float*depth,int shot){
 F.resize(nstat+count);memcpy(F.data()+nstat,data,count*sizeof(Face));attrs(nstat,F.size());
 if(count>0)mov.init(1728,203,F[nstat].a+V{76,0,0},nstat,F.size());
 Cam cam{view[0],view[1],view[2],view[3],lens*W,W,H,false};
 img.clear(W,H,true);draw(cam,img,0,F.size());
 int off[12][2]={{1,3},{-1,-3},{3,-1},{-3,1},{7,7},{-7,-7},{-7,7},{7,-7},{-18,2},{18,-2},{-2,-18},{2,18}};
 #pragma omp parallel for schedule(dynamic,12) num_threads(threads)
 for(int y=0;y<H;y++){
 for(int x=0;x<W;x++){
 int j=y*W+x,idx=img.I[j];V color;
 if(idx<0){
 if(shot==5||shot==0||shot==4)color={15,26,36};
 else{
 V d=(cam.d+cam.u*((x-W*.5f)/cam.zoom)+cam.v*((y-H*.5f)/cam.zoom)).unit();
 float u=(d.x*.61+d.y)*6.f,v=d.z*10.0f;
 float clouds=sat((noise(u,v)+.55f*noise(2*u,2*v)+.26f*noise(u*4,v*4)+.14f*noise(9*u,v*9)+.07f*noise(u*19,v*19)-.054f)*2.31f);
 float height=sat(d.z*3.6f);
 V sky=V{211,220,226}*(1-height)+V{99,160,209}*height;
 color=sky*(1-.77f*clouds)+V{241,240,237}*(.77f*clouds);
 }
 depth[j]=9999;}
 else{
 float z=1.f/img.Z[j];depth[j]=z;
 const auto &s=A[idx];V N=s.N;
 V dir=cam.d+cam.u*((x-W*.5f)/cam.zoom)+cam.v*((y-H*.5f)/cam.zoom);
 V p=cam.c+dir*z;
 if(N.dot(dir)>0)N=N*(-1);
 float n=max(0.f,N.dot(sun)),vis=1;
 if(n>0){
 if(fabs(p.x-5)<42&&fabs(p.y+7)<32)vis=nearby.visibility(p,n);
 else if(fabs(p.x-146)<213&&fabs(p.y+12)<88)vis=mid.visibility(p,n);
 else vis=wide.visibility(p,n);
 if(count>0)vis=min(vis,mov.visibility(p,n));
 }
 float sc=z/cam.zoom;
 float ao=0;
 if(x>18&&y>18&&x<W-19&&y<H-19){
 for(int k=0;k<12;k++){
 int h=j+off[k][1]*W+off[k][0];float dz=z-1.f/max(img.Z[h],.000001f);
 float sz=(k<4?3.16f:k<8?9.9f:18.f)*sc;
 float ds=sc*(off[k][0]*cam.u.dot(N)+off[k][1]*cam.v.dot(N))-dz*dir.dot(N);
 ao+=sat(ds/(sz*1.35f)-.04f)*sat(1-fabs(dz)/(3.5f+sz*3));
 }
 }
 V c=s.rgb;float vari=1;
 int t=s.type;
 float U=p.x+.587f*p.z,Wv=p.y+.921f*p.z;
 float big=noise(U*1.57f,Wv*1.57f),small=noise(U*11,Wv*11)*sat(1-6*sc);
 float grain=noise(U*47,Wv*47)*sat(1-25*sc);
 vari+=.023f*big+.025f*small+.035f*grain;
 if(t==1){
 vari+=.18f*big+.23f*small+.1f*noise(U*.41,Wv*.41);
 vari-=.27f*sat((.19f-fract(p.z*7.1f))*8)*sat(1-sc*4);
 }else if(t==2){vari+=.61f*big+.65f*small+.66f*noise(U*4,Wv*4)*sat(1-sc*2);n=.29f+.5f*n;}
 else if(t==3){vari+=.125f*big+.159f*small+.183f*grain+.11f*noise(U*.35,Wv*.35)+.126f*noise(U*.115,Wv*.115);}
 else if(t==4){vari+=.18f*big+.65f*small+1.11f*grain+.32f*noise(U*21,Wv*21)*sat(1-11*sc);}
 else if(t==5){
 float u=fabs(N.y)>fabs(N.x)?p.x:p.y;
 if(fract(p.z/3.25f)>.29f&&fract(p.z/3.25f)<.80f&&fract(u*.398f)<.68f)c=V{68,82,85}*(1+.48f*noise(floorf(u*.398f),int(p.z/3.25)));
 vari+=.09f*big;
 }else if(t==6){
 vari+=.16f*noise(U*.41,Wv*.41)+.13f*big-.115f*sat((.23f-fract(p.x*4.68f))*6)*sat(1-sc*5)-.106f*sat((.075f-fract(p.x*.61f))*24)*sat(1-sc*2);
 }else if(t==7){
 float reflect=.45f*noise(p.x*.57+p.z,p.y*2.1f+p.z)+.33f*big;
 c=c*(1.01f+reflect)+V{23,30,34}*sat(1-fabsf(N.dot(dir))+.27f);
 }else if(t==8){
 float a=fract(p.x*.685f),b=fract(p.y*1.31f);vari+=.113f*noise(floorf(p.x*.685f),floorf(p.y*1.31f))+.083f*small+.17f*grain;
 if(a<.011||b<.021)vari-=.21f*sat(1-sc*4);
 }else if(t==10){vari+=.047f*big+.064f*noise(p.x*.1f,p.y*2+p.z*4);}
 float gl=sat(.542f+.116f*N.z-.036f*ao);
 float dl=vis*n;
 float fade=shot==5?.012f:min(.30f,max(0.f,z-(shot==0||shot==4?395.f:19.f))*(shot==0||shot==4?.000205f:.00135f));
 float valley=1-.22f*sat(1-p.z*.55f)*(1-fabs(N.z));
 color=V{c.x*(gl*.922f+dl*.57f),c.y*(gl*.989f+dl*.49f),c.z*(gl*1.076f+dl*.40f)}*(vari*valley);
 if(idx>=nstat && t!=9){
  float fill=sat(-N.x*.87f-N.y*.19f);
  float red=sat((c.x-c.y)*.014f);
  color=color+c*(fill*(.104f+red*.199f));
  if(t==7){
   float wave=sin(dir.x*10+dir.z*18)*.25f+.5f;
   color=color+V{15,22,25}*(wave*sat((p.z-2.6f)*3.2f));
  }
  if(t==10){color=color+V{12,14,17}*(.5f+.5f*sin(9*p.z+dir.x*5));}
 }
 if(t==9)color=c*1.035f;
 color=color*(1-fade)+V{183,201,212}*fade; if((p.x-53)*(p.x-53)+(p.y+19)*(p.y+19)>638.1f*638.1f && (shot==0||shot>=4)){color=V{15,26,36};depth[j]=9999;}
 }
 pix[j*3]=min(255.f,max(0.f,color.x));pix[j*3+1]=min(255.f,max(0.f,color.y));pix[j*3+2]=min(255.f,max(0.f,color.z));
 }
 }
}
