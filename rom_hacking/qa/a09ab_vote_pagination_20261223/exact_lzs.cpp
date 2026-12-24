#include <vector>
#include <algorithm>
#include <fstream>
#include <iostream>
#include <cstdint>
using namespace std;
struct T{int p,n,d,o,e;};
vector<unsigned char> read(char* p){ifstream f(p,ios::binary);return vector<unsigned char>((istreambuf_iterator<char>(f)),{});}
int main(int ac,char**av){
 if(ac!=5)return 1;auto a=read(av[1]),b=read(av[2]);int key=b[12],target=stoi(av[4]);int P=0,i=16;vector<T> ts;
 while(i<(int)b.size()){int o=i,d=0,n=1,c=b[i++];if(c==key){d=b[i++];if(d==key)d=0;else{if(d>key)--d;n=b[i++];}}ts.push_back({P,n,d,o,i});P+=n;}
 if(P!=(int)a.size())return 2;
 int need=(int)b.size()-target;if(need<0)return 3;
 vector<unsigned char> out(b.begin(),b.begin()+16);int sz=ts.size(),ix=0;
 auto lit=[&](vector<unsigned char>&o,int x){o.push_back(a[x]);if(a[x]==key)o.push_back(key);};
 while(ix<sz){
  if(!need){out.insert(out.end(),b.begin()+ts[ix].o,b.end());break;}
  int en=ix+1;while(en<sz&&ts[en].p<ts[ix].p+65536)en++;
  int lo=ts[ix].p,hi=ts[en-1].p+ts[en-1].n,N=hi-lo;
  vector<int> head(65536,-1),prev(N+255,-1),ml(N),md(N);
  int low=max(0,lo-254);
  auto h=[&](int p){return ((a[p]*251+a[p+1])*251+a[p+2])&65535;};
  for(int p=low;p<hi;p++){if(p+2>=hi)break;int z=h(p);
   if(p>=lo){int limit=min(255,hi-p),best=0,d=0;for(int j=head[z];j>=low&&p-j<=254;j=prev[j-low]){int n=0;while(n<limit&&a[p+n]==a[j+n])++n;if(n>best){best=n;d=p-j;if(n==limit)break;}}ml[p-lo]=best;md[p-lo]=d;}
   prev[p-low]=head[z];head[z]=p;
  }
  vector<int> dp(N+1),take(N);for(int p=N-1;p>=0;p--){dp[p]=dp[p+1]+1+(a[lo+p]==key);take[p]=1;
    for(int n=3;n<=ml[p];n++)if(dp[p+n]+3<dp[p]){dp[p]=dp[p+n]+3;take[p]=n;}
  }
  int old=ts[en-1].e-ts[ix].o,save=old-dp[0];if(save<=0){out.insert(out.end(),b.begin()+ts[ix].o,b.begin()+ts[en-1].e);ix=en;continue;}
  int want=min(save,need),extra=save-want;vector<unsigned char> q;
  for(int p=0;p<N;){int n=take[p],d=md[p];if(n==1){lit(q,lo+p);p++;continue;}
    int end=p+n;while(extra&&n>3){int c=1+(a[lo+p]==key);if(c>extra)break;lit(q,lo+p);p++;n--;extra-=c;}
    q.push_back(key);q.push_back(d+(d>=key));q.push_back(n);p=end;
  }
  if(extra||int(q.size())!=old-want){out.insert(out.end(),b.begin()+ts[ix].o,b.begin()+ts[en-1].e);ix=en;continue;}
  out.insert(out.end(),q.begin(),q.end());need-=want;cerr<<lo<<" saved "<<want<<" remaining "<<need<<"\n";ix=en;
 }
 if(need||int(out.size())!=target){cerr<<"failure "<<need;return 4;}
 uint32_t n=target-4;for(int k=0;k<4;k++)out[8+k]=(n>>(8*k))&255;
 ofstream f(av[3],ios::binary);f.write((char*)out.data(),out.size());
}


