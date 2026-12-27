// kabarık bulut panoraması: R sabah ışığı, G öğle, B akşam, A örtme
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
#define NB 64
typedef struct{float x,y,z;}V;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V norm(V a){float l=1.f/sqrtf(dot(a,a));return v(a.x*l,a.y*l,a.z*l);}
static uint32_t S=12345; static float R(){S^=S<<13;S^=S>>17;S^=S<<5;return (S&0xffffff)/16777216.f;} static float RR(float a,float b){return a+(b-a)*R();}
static float W[NB*NB*NB], W2[NB*NB*NB]; // kabarcık gürültüsü (döşenir)
static void worley(float*T,int c){ float*P=malloc(c*c*c*12); for(int i=0;i<c*c*c*3;i++)P[i]=R();
 #pragma omp parallel for
 for(int z=0;z<NB;z++)for(int y=0;y<NB;y++)for(int x=0;x<NB;x++){ float m=9; float X=(x+.5f)/NB*c,Y=(y+.5f)/NB*c,Z=(z+.5f)/NB*c; int ix=X,iy=Y,iz=Z; for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int d=-1;d<2;d++){ int p=((ix+a+c)%c)+c*(((iy+b+c)%c)+c*((iz+d+c)%c)); float dx=ix+a+P[p*3]-X,dy=iy+b+P[p*3+1]-Y,dz=iz+d+P[p*3+2]-Z; float q=dx*dx+dy*dy+dz*dz; if(q<m)m=q; } T[x+NB*(y+NB*z)]=1.f-fminf(1.f,m*1.05f); } free(P); }
static inline float tri(const float*T,float x,float y,float z){ x*=NB;y*=NB;z*=NB; float fx=floorf(x),fy=floorf(y),fz=floorf(z); int a=((int)fx)&(NB-1),b=((int)fy)&(NB-1),c=((int)fz)&(NB-1),a1=(a+1)&(NB-1),b1=(b+1)&(NB-1),c1=(c+1)&(NB-1); x-=fx;y-=fy;z-=fz;
 #define G(i,j,k) T[(i)+NB*((j)+NB*(k))]
 float p=G(a,b,c)*(1-x)+G(a1,b,c)*x,q=G(a,b1,c)*(1-x)+G(a1,b1,c)*x,r=G(a,b,c1)*(1-x)+G(a1,b,c1)*x,s=G(a,b1,c1)*(1-x)+G(a1,b1,c1)*x; return (p*(1-y)+q*y)*(1-z)+(r*(1-y)+s*y)*z; }
#define NX 240
#define NY 128
#define NZ 240
#define IX(x,y,z) ((x)+NX*((y)+NY*(z)))
typedef struct{ float*s; uint8_t*l; float ox,oy,oz; }BU; // s: imzalı uzaklık (içeride +), kutu [-1,1]x[-.06,1]x[-1,1] ( y ölçeği NY/NX*2 )
static float yuk=(2.f*NY/NX);
static inline float tv(const float*s,float x,float y,float z){ if(x<0||y<0||z<0||x>=NX-1||y>=NY-1||z>=NZ-1)return -1; int a=x,b=y,c=z; x-=a;y-=b;z-=c; const float*p=s+IX(a,b,c); const int dy=NX,dz=NX*NY; float q=(p[0]*(1-x)+p[1]*x)*(1-y)+(p[dy]*(1-x)+p[dy+1]*x)*y,r=(p[dz]*(1-x)+p[dz+1]*x)*(1-y)+(p[dz+dy]*(1-x)+p[dz+dy+1]*x)*y; return q*(1-z)+r*z; }
static inline float tl(const uint8_t*s,int k,float x,float y,float z){ if(x<0||y<0||z<0||x>=NX-1||y>=NY-1||z>=NZ-1)return 255; int a=x,b=y,c=z; x-=a;y-=b;z-=c; const uint8_t*p=s+(size_t)IX(a,b,c)*4+k; const int dy=NX*4,dz=NX*NY*4; float q=(p[0]*(1-x)+p[4]*x)*(1-y)+(p[dy]*(1-x)+p[dy+4]*x)*y,r=(p[dz]*(1-x)+p[dz+4]*x)*(1-y)+(p[dz+dy]*(1-x)+p[dz+dy+4]*x)*y; return q*(1-z)+r*z; }
static V GU[3];
static void yap(BU*B,int tip){ // tip 0 küçük yassı, 1 orta, 2 kule
 int n= tip==0?34:tip==1?70:95; float*P=malloc(n*48); float ax=tip==0?.74:tip==1?.76:.74, az=ax*RR(.6,.95), H=tip==0?.28:tip==1?.52:.86; float mx[4],mz[4],mh[4]; int nm=tip==0?2:tip==1?3:3; for(int i=0;i<nm;i++){mx[i]=RR(-.45,.45)*ax;mz[i]=RR(-.4,.4)*az;mh[i]=i?RR(.45,.85):1.f;}
 for(int i=0;i<n;i++){ float a=RR(0,6.2832),r=sqrtf(R())*.95f,x=cosf(a)*r*ax,z=sinf(a)*r*az; float k=0; for(int j=0;j<nm;j++){float dx=(x-mx[j])/(ax*.55f),dz=(z-mz[j])/(az*.6f);float q=mh[j]*expf(-(dx*dx+dz*dz));if(q>k)k=q;} float ust=H*(.14f+.86f*k); float y=ust*powf(R(),.7f); float rad=(tip==0?.10f:.125f)*RR(.65,1.35)*(1.15f-.45f*y/H)*(1.f-.45f*r*r); if(y<rad*.5f)y=rad*.5f; P[i*4]=x;P[i*4+1]=y;P[i*4+2]=z;P[i*4+3]=rad; }
 { int n0=n; for(int i=0;i<n0;i++){ float y=P[i*4+1],r=P[i*4+3]; for(int q=1;q<3;q++){ float yy=y-r*.95f*q; if(yy<r*.3f)break; P[n*4]=P[i*4]*(1-.05f*q)+r*RR(-.55,.55);P[n*4+1]=yy;P[n*4+2]=P[i*4+2]*(1-.05f*q)+r*RR(-.55,.55);P[n*4+3]=r*(1.06f+.08f*q); n++; } } }
 B->s=malloc(sizeof(float)*NX*NY*NZ); B->l=malloc((size_t)NX*NY*NZ*4); float o1=R(),o2=R(),o3=R();
 #pragma omp parallel for schedule(dynamic,4)
 for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){ float x=(i+.5f)/NX*2-1,y=(j+.5f)/NY*yuk-.05f,z=(k+.5f)/NZ*2-1; float m=-1; for(int q=0;q<n;q++){ float dx=x-P[q*4],dy=y-P[q*4+1],dz=z-P[q*4+2],r=P[q*4+3]; float d=r-sqrtf(dx*dx+dy*dy+dz*dz); if(d>m)m=d; } 
   if(m>-.16f){ float b1=tri(W,x*.62f+o1,y*.62f+o2,z*.62f+o3),b2=tri(W,x*1.45f+o2,y*1.45f+o3,z*1.45f+o1),b3=tri(W2,x*1.6f+o3,y*1.6f+o1,z*1.6f+o2); float ta=y<.05f?.25f:1.f; m+=((b1-.62f)*.115f+(b2-.62f)*.062f+(b3-.6f)*.030f)*ta-.012f; }
   float tb=(y+.012f-.085f*tri(W,x*.7f+o3,.3f,z*.7f+o1)-.03f*tri(W2,x*1.1f+o3,.3f,z*1.1f+o1))*1.2f; if(tb<m)m=tb; B->s[IX(i,j,k)]=m; }
 // ışık hacmi
 for(int g=0;g<4;g++){ V L=g<3?GU[g]:v(0,1,0); float adim=2.2f; V D=v(L.x*adim,L.y*adim,L.z*adim); // voksel birimi
  #pragma omp parallel for schedule(dynamic,4)
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){ size_t c=IX(i,j,k); float s0=B->s[c]; uint8_t*o=B->l+c*4+g; if(s0<-.15f){*o=255;continue;} float t=0,x=i,y=j,z=k,ad=1; for(int q=0;q<34;q++){ x+=D.x*ad;y+=D.y*ad;z+=D.z*ad; if(x<0||y<0||z<0||x>=NX-1||y>=NY-1||z>=NZ-1)break; float s=tv(B->s,x,y,z); if(s>-.012f) t+=fminf(1.f,(s+.012f)*38.f)*ad; ad*=1.045f; if(t>40)break; }
    float a=g<3? .50f*expf(-t*.24f)+.32f*expf(-t*.055f)+.18f*expf(-t*.014f) : .55f*expf(-t*.16f)+.45f*expf(-t*.045f); *o=(uint8_t)(255*a); } }
 free(P); }
typedef struct{int b;float x,y,z,o,m,cs,sn,d;V yon;float ac;}IN; static int ci(const void*a,const void*b){float p=((IN*)a)->d,q=((IN*)b)->d;return p<q?-1:p>q;}
static float fb(float x,float y,float z){return tri(W,x,y,z)*.5f+tri(W,x*2.1f+.3f,y*2.1f,z*2.1f)*.27f+tri(W2,x*2.3f,y*2.3f+.4f,z*2.3f)*.15f+tri(W2,x*4.7f,y*4.7f,z*4.7f+.2f)*.08f;}
int main(int c,char**a){ int Wd=atoi(a[1]),Hd=atoi(a[2]),SS=atoi(a[3]); worley(W,8); worley(W2,16); double t0=omp_get_wtime();
 float ac[3]={.34f,1.5708f,3.1416f-.34f}; for(int i=0;i<3;i++)GU[i]=norm(v(cosf(ac[i])*.75f,sinf(ac[i])*.85f,.42f+.1f*sinf(ac[i])));
 #define NBU 11
 BU B[NBU]; int tp[NBU]={2,2,2,1,1,1,1,1,0,0,0}; for(int i=0;i<NBU;i++)yap(&B[i],tp[i]); fprintf(stderr,"hacim %.1f\n",omp_get_wtime()-t0);
 IN I[400]; int n=0; // yerleşim: taban 1.25 km, ufka doğru büyükler
 for(int den=0;den<20000&&n<128;den++){ float an=RR(0,6.2832),d=3.2f+44.f*powf(R(),1.1f); int tip=d<6?(R()<.75f?0:1):d<11?(R()<.40f?0:R()<.75f?1:2):(R()<.55f?2:1); int b; do b=(int)(R()*NBU); while(tp[b]!=tip); float ol=tip==0?RR(.55,1.1):tip==1?RR(1.2,2.1):RR(2.0,3.4); if(d>14)ol*=1.25f; float x=cosf(an)*d,z=sinf(an)*d; int ok=1; for(int i=0;i<n;i++){float q=hypotf(I[i].x-x,I[i].z-z);if(q<(I[i].o+ol)*(d>22?.95f:1.12f)){ok=0;break;} float da=fabsf(atan2f(I[i].z,I[i].x)-atan2f(z,x)); if(da>3.1416f)da=6.2832f-da; if(d>8&&I[i].d>8&&da<(I[i].o/I[i].d+ol/d)*.62f){ok=0;break;}} if(!ok)continue; IN*k=&I[n++]; k->b=b;k->x=x;k->y=1.25f+RR(-.06,.06);k->z=z;k->o=ol;k->m=1;k->d=d; V m=v(x,k->y+ol*.4f,z); float u=sqrtf(dot(m,m)); k->yon=norm(m); k->ac=cosf(fminf(1.5f,atanf(ol*1.55f/u))); }
 qsort(I,n,sizeof(IN),ci); fprintf(stderr,"%d bulut\n",n);
 float*O=calloc((size_t)Wd*Hd*4,4); int bit=0;
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<Hd;j++){ for(int i=0;i<Wd;i++){ float T4[4]={0}; for(int s=0;s<SS*SS;s++){ float u=(i+((s%SS)+.5f)/SS)/Wd,w=(j+((s/SS)+.5f)/SS)/Hd; // w: 0 üst (90 derece) .. 1 ufuk
   float el=powf(1.f-w,1.55f)*1.5708f,az=u*6.2832f; V d=v(cosf(el)*cosf(az),sinf(el),cosf(el)*sinf(az)); float A=0,C[3]={0};
   for(int q=0;q<n&&A<.995f;q++){ IN*k=&I[q]; if(dot(d,k->yon)<k->ac)continue; BU*b=&B[k->b]; float io=1.f/k->o; // kutu: x,z [-1,1], y [-.05, yuk-.05]
     V o=v(-k->x*io,-k->y*io,-k->z*io); float t0=0,t1=1e9; float oo[3]={o.x,o.y,o.z},dd[3]={d.x*io,d.y*io,d.z*io},lo[3]={-1,-.05f,-1},hi[3]={1,yuk-.05f,1}; for(int e=0;e<3;e++){float iv=1.f/(fabsf(dd[e])<1e-9f?1e-9f:dd[e]);float p=(lo[e]-oo[e])*iv,r=(hi[e]-oo[e])*iv;if(p>r){float y=p;p=r;r=y;} if(p>t0)t0=p; if(r<t1)t1=r;} if(t0>=t1)continue;
     float st=k->o*(2.f/NX)*1.0f; float jt=fmodf(sinf(i*12.9898f+j*78.233f+s*37.7f)*43758.5453f,1.f);if(jt<0)jt+=1; float t=t0+jt*st; float pus=1.f-expf(-powf(k->d/30.f,1.6f)*1.0f); float son=0;
     while(t<t1){ float x=o.x+dd[0]*t,y=o.y+dd[1]*t,z=o.z+dd[2]*t; float X=(x+1)*.5f*NX-.5f,Y=(y+.05f)/yuk*NY-.5f,Z=(z+1)*.5f*NZ-.5f; float sd=tv(b->s,X,Y,Z); if(sd<-.05f){ t+=fmaxf(st,(-sd-.04f)*k->o*.30f); continue; }
        sd+=(tri(W2,x*4.1f+q*.37f,y*4.1f,z*4.1f)-.6f)*.017f; if(sd>0){ float de=fminf(1.f,sd*30.f); float al=1.f-expf(-de*(st*io)*95.f); float m=(1-A)*al; float am=tl(b->l,3,X,Y,Z)/255.f; for(int g=0;g<3;g++){ float l=tl(b->l,g,X,Y,Z)/255.f; C[g]+=m*(l*(.80f+.20f*am)); } A+=m; son+=m; if(A>.995f)break; } t+=st; }
     (void)pus; }
   // tüy bulutlar (arkada)
   if(A<.995f&&el>.05f){ float h=1.f/(sinf(el)+.06f); float px=d.x*h,pz=d.z*h; float rx=px*.86f+pz*.5f,rz=-px*.5f+pz*.86f; float wx=fb(rx*.06f,.1f,rz*.06f)*.9f,wz=fb(rx*.05f+.4f,.7f,rz*.05f)*.5f; float f=(fb(rx*.030f+wx*.16f,.33f,rz*.22f+wz*.22f)*.7f+fb(rx*.07f+wx*.2f,.73f,rz*.75f+wz*.4f)*.3f),g=fb(rx*.022f+.6f,.2f,rz*.022f); float k=powf(fmaxf(0,fminf(1,(f-.47f)*3.6f)),1.6f)*fmaxf(0,fminf(1,(g-.50f)*4.f))*.36f*fminf(1.f,(el-.05f)*4.f); float m=(1-A)*k; for(int g2=0;g2<3;g2++)C[g2]+=m*.92f; A+=m; }
   for(int g=0;g<3;g++)T4[g]+=C[g]; T4[3]+=A; }
  float*o=O+((size_t)j*Wd+i)*4; float is=1.f/(SS*SS); o[3]=T4[3]*is; for(int g=0;g<3;g++)o[g]=T4[3]>1e-4f?T4[g]/T4[3]:0; }
  if(omp_get_thread_num()==0&&++bit%100==0)fprintf(stderr,"%d %.0f\n",j,omp_get_wtime()-t0); }
 uint8_t*E=malloc((size_t)Wd*Hd*4); for(size_t i=0;i<(size_t)Wd*Hd*4;i++)E[i]=(uint8_t)fminf(255.f,fmaxf(0,O[i]*255.f+.5f)); FILE*f=fopen(a[4],"wb"); fwrite(E,1,(size_t)Wd*Hd*4,f); fclose(f); fprintf(stderr,"bitti %.0f\n",omp_get_wtime()-t0); }
