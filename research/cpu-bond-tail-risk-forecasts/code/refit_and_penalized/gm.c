
#include <math.h>
#include <string.h>
#define K 12
#define MP 16
/* p: mu al be m eta lam (th w)*k ; Lm: k*nm*12 monthly lags; mi: month index per day */
static double dens(const double*e,const double*v,int n,double eta,double lam,double*dlv,double*dmu){
 double lc=lgamma((eta+1)/2)-lgamma(eta/2)-.5*log(M_PI*(eta-2));
 double a=4*lam*exp(lc)*(eta-2)/(eta-1),b=sqrt(1+3*lam*lam-a*a),c=(eta+1)/2,s=0,cut=-a/b;
 for(int t=0;t<n;t++){double sv=sqrt(v[t]),z=e[t]/sv,d=(z>=cut)?1+lam:1-lam,q=(b*z+a)/d,r=q*q/(eta-2);
  s+=.5*log(v[t])+c*log1p(r);
  if(dlv){double k=c*2*q/((eta-2)*(1+r));dlv[t]=.5-k*b*.5*z/d;dmu[t]=-k*b/(sv*d);}}
 return s-n*(lc+log(b));}
int gm(const double*p,int k,const double*r,int n,const int*mi,int nm,const double*Lm,double*val,double*grad,double*vout){
 double mu=p[0],al=p[1],be=p[2],eta=p[4],lam=p[5];int np=6+2*k;
 static __thread double lt[4000],D[MP][4000],e[20000],v[20000],dl[20000],dm[20000],LV[MP][20000];
 for(int m=0;m<nm;m++)lt[m]=p[3];
 for(int i=0;i<k;i++){double th=p[6+2*i],w=p[7+2*i],W=0,W1=0,wt[K],lg[K];
  for(int j=0;j<K;j++){lg[j]=log(1-(j+1)/13.0);wt[j]=exp((w-1)*lg[j]);W+=wt[j];W1+=wt[j]*lg[j];}
  for(int m=0;m<nm;m++){const double*x=Lm+(i*nm+m)*K;double s=0,s1=0;for(int j=0;j<K;j++){s+=x[j]*wt[j];s1+=x[j]*wt[j]*lg[j];}
   s/=W;s1=s1/W-s*W1/W;lt[m]+=th*s;D[2*i][m]=s;D[2*i+1][m]=th*s1;}}
 double g=1,dg[MP];memset(dg,0,sizeof dg); /* 0 mu 1 al 2 be 3 m 4.. */
 int nd=4+2*k;double x=0,tp=1,ep=0;int pm=0;
 for(int t=0;t<n;t++){int m=mi[t];double tau=exp(lt[m]);
  if(t){double gp=g;
   if(grad){dg[0]=-2*al*ep/tp+be*dg[0];dg[1]=-1+x+be*dg[1];dg[2]=-1+gp+be*dg[2];dg[3]=-al*x+be*dg[3];
    for(int i=0;i<2*k;i++)dg[4+i]=-al*x*D[i][pm]+be*dg[4+i];}
   g=1-al-be+al*x+be*gp;}
  if(!(g>0))return 1;
  e[t]=r[t]-mu;v[t]=tau*g;
  if(grad){for(int j=0;j<3;j++)LV[j][t]=dg[j]/g;LV[3][t]=1+dg[3]/g;for(int i=0;i<2*k;i++)LV[4+i][t]=D[i][m]+dg[4+i]/g;}
  x=e[t]*e[t]/tau;tp=tau;ep=e[t];pm=m;}
 if(vout)memcpy(vout,v,n*sizeof(double));
 *val=dens(e,v,n,eta,lam,grad?dl:0,dm);
 if(grad){double G[MP]={0};for(int j=0;j<nd;j++){double s=0;for(int t=0;t<n;t++)s+=dl[t]*LV[j][t];G[j]=s;}
  for(int t=0;t<n;t++)G[0]+=dm[t];
  double h=1e-5*eta,h2=1e-5;
  grad[0]=G[0];grad[1]=G[1];grad[2]=G[2];grad[3]=G[3];
  grad[4]=(dens(e,v,n,eta+h,lam,0,0)-dens(e,v,n,eta-h,lam,0,0))/(2*h);
  grad[5]=(dens(e,v,n,eta,lam+h2,0,0)-dens(e,v,n,eta,lam-h2,0,0))/(2*h2);
  for(int i=0;i<2*k;i++)grad[6+i]=G[4+i];}
 return 0;}
