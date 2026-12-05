
#include <cstdint>
#include <iostream>
#include <vector>
#include <array>
#include <iterator>
#include <algorithm>
int main(int argc,char**argv){
 if(argc!=2)return 2; int marker=std::stoi(argv[1]); 
 std::vector<unsigned char> a((std::istreambuf_iterator<char>(std::cin)),{}),out;
 std::vector<int> head(65536,-1); std::array<int,256> prev;prev.fill(-1);
 auto hash=[&](int p){return ((a[p]*251+a[p+1])*251+a[p+2])&65535;};
 int n=a.size(),limit=marker==0?254:254;
 auto insert=[&](int p){if(p+2<n){int h=hash(p);prev[p&255]=head[h];head[h]=p;}};
 for(int p=0;p<n;){
  int best=0,dist=0;
  if(p+2<n){int maxlen=std::min(254,n-p);
   for(int q=head[hash(p)];q>=0 && p-q<=limit;q=prev[q&255]){
    if(q>=p)return 3;
    int cap=std::min(maxlen,p-q); if(cap<4)continue;
    if(a[q]!=a[p]||a[q+1]!=a[p+1]||a[q+2]!=a[p+2])continue;
    int k=3;while(k<cap&&a[q+k]==a[p+k])++k;
    if(k>best){best=k;dist=p-q;if(k==maxlen)break;}
   }
  }
  int step=1;
  if(best>=4){int d=dist+(dist>=marker);out.push_back(marker);out.push_back(d);out.push_back(best);step=best;}
  else{out.push_back(a[p]);if(a[p]==marker)out.push_back(marker);}
  for(int k=0;k<step;++k)insert(p+k);p+=step;
 }
 std::cout.write(reinterpret_cast<char*>(out.data()),out.size());
}
