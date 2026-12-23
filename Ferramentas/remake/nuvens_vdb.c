// panorama (equirretangular) de um campo de nuvens VDB visto de dentro: luz do sol com várias ordens de espalhamento + luz do céu
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC nuvens_vdb.c -o /tmp/nuvens.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
static int NX,NY,NZ,LX,LY,LZ,CX,CY,CZ; static const float*G; static float*LU,*AM; static unsigned char*CO;
static inline float am(const float*g,int nx,int ny,int nz,float x,float y,float z){ if(x<0||y<0||z<0||x>=nx-1||y>=ny-1||z>=nz-1)return 0; int i=(int)x,j=(int)y,k=(int)z; float a=x-i,b=y-j,c=z-k; const float*p=g+((size_t)i*ny+j)*nz+k; size_t sy=nz,sx=(size_t)ny*nz;
 float c00=p[0]+(p[1]-p[0])*c,c01=p[sy]+(p[sy+1]-p[sy])*c,c10=p[sx]+(p[sx+1]-p[sx])*c,c11=p[sx+sy]+(p[sx+sy+1]-p[sx+sy])*c; float d0=c00+(c01-c00)*b,d1=c10+(c11-c10)*b; return d0+(d1-d0)*a; }
#define DEN(x,y,z) am(G,NX,NY,NZ,x,y,z)
static inline int vazio(float x,float y,float z){ int i=(int)(x/8),j=(int)(y/8),k=(int)(z/8); if(x<0||y<0||z<0||i>=CX||j>=CY||k>=CZ)return 1; return !CO[(i*CY+j)*CZ+k]; }
void prepara(const float*g,int nx,int ny,int nz,const float*sol,float sig){
 G=g;NX=nx;NY=ny;NZ=nz; CX=nx/8+1;CY=ny/8+1;CZ=nz/8+1; free(CO);CO=calloc((size_t)CX*CY*CZ,1);
 for(int i=0;i<nx;i++)for(int j=0;j<ny;j++)for(int k=0;k<nz;k++) if(g[((size_t)i*ny+j)*nz+k]>1e-4f) for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){int I=(i+a)/8,J=(j+b)/8,K=(k+c)/8; if(i+a>=0&&j+b>=0&&k+c>=0&&I<CX&&J<CY&&K<CZ)CO[(I*CY+J)*CZ+K]=1;}
 LX=nx/2+1;LY=ny/2+1;LZ=nz/2+1; free(LU);free(AM); LU=calloc((size_t)LX*LY*LZ,4);AM=calloc((size_t)LX*LY*LZ,4);
 if(sig<=0)return;
 #pragma omp parallel for schedule(dynamic,4)
 for(int i=0;i<LX;i++)for(int j=0;j<LY;j++)for(int k=0;k<LZ;k++){ float x=i*2,y=j*2,z=k*2; if(vazio(x,y,z)&&vazio(x+2,y+2,z+2)&&vazio(x-2,y-2,z-2))continue; float t=0,s=1.5f,d=s*.5f; for(int q=0;q<46;q++){ t+=DEN(x+sol[0]*d,y+sol[1]*d,z+sol[2]*d)*s; s*=1.07f; d+=s; }
  LU[((size_t)i*LY+j)*LZ+k]=t*sig; float u=0; s=2;d=1; for(int q=0;q<16;q++){ u+=(DEN(x,y+d,z)+DEN(x+d*.7f,y+d*.7f,z)+DEN(x-d*.7f,y+d*.7f,z)+DEN(x,y+d*.7f,z+d*.7f)+DEN(x,y+d*.7f,z-d*.7f))*.2f*s; s*=1.15f;d+=s; } AM[((size_t)i*LY+j)*LZ+k]=u*sig; }
}
static inline float hg(float c,float g){ float a=1+g*g-2*g*c; return (1-g*g)/(a*sqrtf(a)); }
// saida: W*H*4 = (sol, céu, alfa, distância média) ; bruma = distância a que se perde metade
void pano(float*out,int W,int H,const float*cam,const float*sol,float sig,float maxd,const float*jit){
 #pragma omp parallel for schedule(dynamic,4)
 for(int py=0;py<H;py++)for(int px=0;px<W;px++){ float lon=(.5f-(px+.5f)/W)*6.2831853f,lat=1.5707963f-(py+.5f)/H*3.14159265f; float*o=out+((size_t)py*W+px)*4; o[0]=o[1]=o[2]=o[3]=0; if(lat<.005f)continue;
  float dx=cosf(lat)*cosf(lon),dy=sinf(lat),dz=cosf(lat)*sinf(lon),co=dx*sol[0]+dy*sol[1]+dz*sol[2]; float f1=hg(co,.62f)*.55f+hg(co,-.18f)*.45f,f2=hg(co,.3f),f3=1;
  float t0=0,t1=maxd; float ny0=(0-cam[1])/dy,ny1=(NY-cam[1])/dy; if(ny0>t0)t0=ny0; if(ny1<t1)t1=ny1; if(t0>=t1)continue;
  float t=t0+jit[(py*W+px)&4095]*1.0f,T=1,S=0,A=0,D=0,wd=0; while(t<t1&&T>.01f){ float x=cam[0]+dx*t,y=cam[1]+dy*t,z=cam[2]+dz*t; if(vazio(x,y,z)){t+=5;continue;} float d=DEN(x,y,z),st=.7f+t*.0012f; if(d>1e-4f){ float e=d*sig,dt=1-expf(-e*st); float l=am(LU,LX,LY,LZ,x*.5f,y*.5f,z*.5f),a=am(AM,LX,LY,LZ,x*.5f,y*.5f,z*.5f);
    float L=f1*expf(-l)+.62f*f2*expf(-l*.36f)+.42f*f3*expf(-l*.12f); S+=T*dt*L; A+=T*dt*(.25f+.75f*expf(-a*.28f)); D+=T*dt*t; wd+=T*dt; T*=1-dt; } t+=st; }
  o[0]=S;o[1]=A;o[2]=1-T;o[3]=wd>1e-4f?D/wd:0; }
}
