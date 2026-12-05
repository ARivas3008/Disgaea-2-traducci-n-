#include <cstdint>
#include <iostream>
#include <vector>
#include <array>
#include <iterator>
#include <algorithm>
#include <limits>
// Optimal-cost tokenization with the same marker, nonoverlap rule and >=4-byte matches as S02.
int main(int argc,char**argv){
 if(argc!=2)return 2;int marker=std::stoi(argv[1]);if(marker<0||marker>255)return 2;
 std::vector<unsigned char>a((std::istreambuf_iterator<char>(std::cin)),{}),out;
 int n=a.size(); std::vector<int> head(65536,-1);std::array<int,256>prev;prev.fill(-1);
 std::vector<uint8_t> maxlen(n,0),dist(n,0),step(n,1);
 auto hash=[&](int p){return ((a[p]*251+a[p+1])*251+a[p+2])&65535;};
 for(int p=0;p+2<n;++p){int best=0,d=0,lim=std::min(254,n-p);int h=hash(p);
  for(int q=head[h];q>=0&&p-q<=254;q=prev[q&255]){
   if(q>=p)return 3;int cap=std::min(lim,p-q);if(cap<=best||cap<4)continue;
   if(a[q]!=a[p]||a[q+1]!=a[p+1]||a[q+2]!=a[p+2])continue;
   int k=3;while(k<cap&&a[q+k]==a[p+k])++k;
   if(k>best){best=k;d=p-q;if(k==lim)break;}
  }
  if(best>=4){maxlen[p]=best;dist[p]=d;}
  prev[p&255]=head[h];head[h]=p;
 }
 // Segment tree over next 256 DP positions. Track both cost and tie-break longer token.
 using Pair=std::pair<int,int>;const Pair inf={std::numeric_limits<int>::max()/4,0};std::array<Pair,512> tree;tree.fill(inf);
 auto put=[&](int p,int cost){int i=(p&255)+256;tree[i]={cost,-p};while(i>1){i/=2;tree[i]=std::min(tree[i*2],tree[i*2+1]);}};
 auto query=[&](int l,int r){Pair z=inf;for(l+=256,r+=256;l<=r;l/=2,r/=2){if(l&1)z=std::min(z,tree[l++]);if(!(r&1))z=std::min(z,tree[r--]);}return z;};
 put(n,0);int next=0;
 for(int p=n-1;p>=0;--p){int cost=next+1+(a[p]==marker);if(maxlen[p]>=4){int l=(p+4)&255,r=(p+maxlen[p])&255;Pair q=l<=r?query(l,r):std::min(query(l,255),query(0,r));if(q.first+3<=cost){int k=-q.second-p;if(k<4||k>maxlen[p])return 4;cost=q.first+3;step[p]=k;}}put(p,cost);next=cost;}
 out.reserve(next);
 for(int p=0;p<n;){int k=step[p];if(k>=4){int d=dist[p];if(k>d||d>254)return 5;out.push_back(marker);out.push_back(d+(d>=marker));out.push_back(k);}else{out.push_back(a[p]);if(a[p]==marker)out.push_back(marker);}p+=k;}
 if(out.size()!=size_t(next))return 6;
 std::cout.write(reinterpret_cast<char*>(out.data()),out.size());
}
