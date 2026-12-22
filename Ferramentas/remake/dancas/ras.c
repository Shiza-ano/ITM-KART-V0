// rasterizador pequeno: triangulos com normal e cor por vertice, luz + contraluz + sombra no chao
#include <math.h>
#include <stdlib.h>
void ras(int W,int H,float*zb,unsigned char*im,int nt,const int*T,const float*P,const float*N,const float*C,const float*L,int sombra){
 for(int t=0;t<nt;t++){ const int*q=T+3*t; const float*a=P+3*q[0],*b=P+3*q[1],*c=P+3*q[2];
  if(a[2]<.1||b[2]<.1||c[2]<.1) continue;
  float A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(A)<1e-6) continue;
  int x0=floorf(fminf(a[0],fminf(b[0],c[0]))),x1=ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))),y0=floorf(fminf(a[1],fminf(b[1],c[1]))),y1=ceilf(fmaxf(a[1],fmaxf(b[1],c[1])));
  if(x0<0)x0=0;if(y0<0)y0=0;if(x1>W-1)x1=W-1;if(y1>H-1)y1=H-1;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){ float X=x+.5f,Y=y+.5f; float w0=((b[0]-X)*(c[1]-Y)-(b[1]-Y)*(c[0]-X))/A,w1=((c[0]-X)*(a[1]-Y)-(c[1]-Y)*(a[0]-X))/A,w2=1-w0-w1;
   if(w0<0||w1<0||w2<0) continue; float z=w0*a[2]+w1*b[2]+w2*c[2]; int i=y*W+x;
   if(sombra){ if(z<zb[i]-.0f && im[3*i+2]!=1){ zb[i]=z; for(int k=0;k<3;k++) im[3*i+k]=im[3*i+k]*.62f; im[3*i+2]|=0; } continue; }
   if(z>=zb[i]) continue; zb[i]=z; float n[3],m=0; for(int k=0;k<3;k++){ n[k]=w0*N[3*q[0]+k]+w1*N[3*q[1]+k]+w2*N[3*q[2]+k]; m+=n[k]*n[k]; } m=1/sqrtf(m+1e-9f);
   float d=(n[0]*L[0]+n[1]*L[1]+n[2]*L[2])*m; float s=d>0?d:0, sk=.5f+.5f*n[1]*m; float e=.30f+.22f*sk+.62f*s;
   for(int k=0;k<3;k++){ float v=(w0*C[3*q[0]+k]+w1*C[3*q[1]+k]+w2*C[3*q[2]+k])*e*255; im[3*i+k]=v>255?255:v; } } } }
