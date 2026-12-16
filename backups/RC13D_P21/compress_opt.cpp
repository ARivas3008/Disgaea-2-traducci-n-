#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <iterator>
#include <vector>
int main(int argc,char**argv){
 if(argc!=2)return 2; int m=std::stoi(argv[1]); if(m<0||m>255)return 2;
 std::vector<unsigned char>a((std::istreambuf_iterator<char>(std::cin)),{});
 if(a.size()>100000000)return 2;
 int n=a.size(); std::vector<unsigned char>len(n),dist(n),step(n);
 std::vector<int>head(65536,-1);std::array<int,256>prev;prev.fill(-1);
 auto hash=[&](int p){return ((a[p]*251+a[p+1])*251+a[p+2])&65535;};
 for(int p=0;p+2<n;++p){
  int h=hash(p),best=0,bd=0;
  int maxlen=std::min(254,n-p);
  for(int q=head[h];q>=0&&p-q<=254;q=prev[q&255]){
   if(q>=p)return 3;
   int cap=std::min(maxlen,p-q);
   if(cap<=best||cap<4||a[q]!=a[p]||a[q+1]!=a[p+1]||a[q+2]!=a[p+2])continue;
   int k=3;while(k<cap&&a[q+k]==a[p+k])++k;
   if(k>best){best=k;bd=p-q;if(k==maxlen)break;}
  }
  len[p]=best;dist[p]=bd;prev[p&255]=head[h];head[h]=p;
 }
 std::vector<uint32_t> dp(n+1);
 for(int p=n-1;p>=0;--p){
  uint32_t best=dp[p+1]+1+(a[p]==m);int k=1;
  for(int j=4;j<=len[p];++j){
   uint32_t cost=3+dp[p+j];
   if(cost<=best){best=cost;k=j;}
  }
  dp[p]=best;step[p]=k;
 }
 std::vector<unsigned char>out;out.reserve(dp[0]);
 for(int p=0;p<n;){
  int k=step[p];if(k==1){out.push_back(a[p]);if(a[p]==m)out.push_back(m);}
  else{int d=dist[p];if(k<4||k>d||d<1||d>254)return 3;out.push_back(m);out.push_back(d+(d>=m));out.push_back(k);}
  p+=k;
 }
 if(out.size()!=dp[0])return 4;
 std::cout.write(reinterpret_cast<char*>(out.data()),out.size());
}
