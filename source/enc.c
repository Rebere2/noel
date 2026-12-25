// images rgb24 (2C x 2S) -> différences de cellules "quadrant" en ANSI
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct{int m,f,b;}Cell; // couleurs : indice 256 ou 0xRRGGBB
// certaines polices laissent un vide en haut des blocs : GAP en tient compte
static const float GAP=.28f; static float W=.0f;static int pal[256][3]; static const char*G[16]={" ","▘","▝","▀","▖","▌","▞","▛","▗","▚","▐","▜","▄","▙","▟","█"};
static inline float D(const float*p,const int*q){float r=p[0]-q[0],g=p[1]-q[1],b=p[2]-q[2];return .24f*r*r+.42f*g*g+.14f*b*b+W*((r-g)*(r-g)+(g-b)*(g-b));}
static void rgb(int c,int tc,int*o){if(tc){o[0]=c>>16;o[1]=c>>8&255;o[2]=c&255;}else memcpy(o,pal[c],12);}
static float errc(float p[4][3],Cell c,int tc){int F[3],B[3];rgb(c.f,tc,F);rgb(c.b,tc,B);float e=0;for(int i=0;i<4;i++){if(c.m>>i&1){e+=i<2?(1-GAP)*D(p[i],F)+GAP*D(p[i],B):D(p[i],F);}else e+=D(p[i],B);}return e;}
int main(int n,char**v){int C=atoi(v[1]),S=atoi(v[2]),tc=atoi(v[3]);float tol=atof(v[4]),lr=atof(v[6]),lt=atof(v[7]),da=atof(v[8]);long runs=0;W=tc?.03f:.13f;int loop=atoi(v[5]);
 for(int i=16;i<232;i++){int k=i-16,l[6]={0,95,135,175,215,255};pal[i][0]=l[k/36];pal[i][1]=l[k/6%6];pal[i][2]=l[k%6];}
 for(int i=232;i<256;i++)pal[i][0]=pal[i][1]=pal[i][2]=8+10*(i-232);
 int W=2*C,H=2*S;unsigned char*im=malloc(W*H*3);Cell*cur=malloc(sizeof(Cell)*C*S),*sv=malloc(sizeof(Cell)*C*S),*nw=malloc(sizeof(Cell)*C*S);
 for(int i=0;i<C*S;i++)cur[i]=(Cell){0,tc?0:16,tc?0:16};
 static const float by[4][4]={{0,8,2,10},{12,4,14,6},{3,11,1,9},{15,7,13,5}};
 char*out=malloc(C*S*64+1000);int fr=0,more=1;
 while(more){ if(fread(im,1,W*H*3,stdin)!=(size_t)W*H*3){more=0;memcpy(nw,sv,sizeof(Cell)*C*S);}
  else for(int y=0;y<S;y++){int lb=-1,lf=-1;for(int x=0;x<C;x++){float p[4][3];for(int i=0;i<4;i++){int X=2*x+(i&1),Y=2*y+(i>>1);unsigned char*q=im+3*(Y*W+X);
     float lum=.3f*q[0]+.52f*q[1]+.18f*q[2],amp=tc?0:da,d=(by[Y&3][X&3]+.5f)/16-.5f;for(int k=0;k<3;k++){p[i][k]=q[k]+d*amp;if(p[i][k]<0)p[i][k]=0;if(p[i][k]>255)p[i][k]=255;}}
    Cell best={0,0,0};float be=1e18;
    if(tc){for(int m=0;m<15;m++){float a[2][3]={{0}};int c[2]={0};for(int i=0;i<4;i++){int s=m>>i&1;c[s]++;for(int k=0;k<3;k++)a[s][k]+=p[i][k];}
       int q[2]={0,0};for(int s=0;s<2;s++)if(c[s]){for(int k=0;k<3;k++){int z=((int)(a[s][k]/c[s]+2))&~3;if(z>255)z=255;q[s]=q[s]<<8|z;}}if(!c[1])q[1]=q[0];
       Cell t={m,q[1],q[0]};float e=errc(p,t,1)+(m?6:0);if(e<be){be=e;best=t;}}}
    else{int cd[12],nc=0;for(int i=0;i<4;i++){float b1=1e9,b2=1e9,b3=1e9;int c1=16,c2=16,c3=16;for(int c=16;c<256;c++){float e=D(p[i],pal[c]);if(e<b1){b3=b2;c3=c2;b2=b1;c2=c1;b1=e;c1=c;}else if(e<b2){b3=b2;c3=c2;b2=e;c2=c;}else if(e<b3){b3=e;c3=c;}}
        int t[3]={c1,c2,c3};for(int j=0;j<3;j++){int k=0;while(k<nc&&cd[k]!=t[j])k++;if(k==nc)cd[nc++]=t[j];}}
      for(int a=0;a<nc;a++)for(int b=0;b<nc;b++){int m=0;float e=0;for(int i=0;i<4;i++){float ea=D(p[i],pal[cd[a]]),eb=D(p[i],pal[cd[b]]);if(i<2)eb=(1-GAP)*eb+GAP*ea;if(eb<ea){m|=1<<i;e+=eb;}else e+=ea;}if(e<be){be=e;best=(Cell){m,cd[b],cd[a]};}}}
    if(best.f==best.b||best.m==0){best.m=0;best.f=best.b;} if(best.m==15){best.m=0;best.b=best.f;}
    // cohérence : on garde la cellule d'avant, ou les couleurs de gauche, si l'oeil n'y perd presque rien
    Cell o=cur[y*C+x],l=x?nw[y*C+x-1]:(Cell){0,-1,-1}; Cell pick=best; float pc=be+lr*((best.b!=lb)+(best.m&&best.f!=lf))+lt*!(best.m==o.m&&best.b==o.b&&(!best.m||best.f==o.f));
    {float c=errc(p,o,tc)+lr*((o.b!=lb)+(o.m&&o.f!=lf));if(fr&&c<pc){pc=c;pick=o;}}
    if(x){for(int m=0;m<16;m++){if(m&&lf<0)break;Cell t={m,m?lf:lb,lb};if(m==15)continue;float c=errc(p,t,tc)+lt*!(t.m==o.m&&t.b==o.b&&(!t.m||t.f==o.f));if(c<pc){pc=c;pick=t;}}
      Cell t=best;t.b=lb;if(best.m){for(int m=1;m<15;m++){t.m=m;float c=errc(p,t,tc)+lr+lt;if(c<pc){pc=c;pick=t;}}}}
    if(!pick.m)pick.f=pick.b; nw[y*C+x]=pick; runs+=(pick.b!=lb)||(pick.m&&pick.f!=lf); lb=pick.b; if(pick.m)lf=pick.f; }}
  int L=0,F=-1,B=-1;for(int y=0;y<S;y++){int at=-9;for(int x=0;x<C;x++){Cell c=nw[y*C+x],o=cur[y*C+x];if(fr&&c.m==o.m&&c.b==o.b&&(c.m==0||c.f==o.f))continue;
     if(at!=x){out[L++]=1;out[L++]=y+1;out[L++]=x+1;}
     int cf=c.m&&c.f!=F,cb=c.b!=B;if(cf||cb){L+=sprintf(out+L,"\033[");if(cf){L+=tc?sprintf(out+L,"38;2;%d;%d;%d",c.f>>16,c.f>>8&255,c.f&255):sprintf(out+L,"38;5;%d",c.f);F=c.f;}
       if(cb){if(cf)out[L++]=';';L+=tc?sprintf(out+L,"48;2;%d;%d;%d",c.b>>16,c.b>>8&255,c.b&255):sprintf(out+L,"48;5;%d",c.b);B=c.b;}out[L++]='m';}
     const char*g=G[c.m];while(*g)out[L++]=*g++;at=x+1;}}
  fwrite(&L,4,1,stdout);fwrite(out,1,L,stdout);memcpy(cur,nw,sizeof(Cell)*C*S);if(fr==loop)memcpy(sv,cur,sizeof(Cell)*C*S);fr++;}
 fprintf(stderr,"%ld plages/image",runs/fr); return 0;}
