#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <vector>
using namespace std;
int main(int argc,char**argv){
 if(argc!=4)return 2;
 ifstream fi(argv[1],ios::binary),hi(argv[2],ios::binary);vector<uint8_t>a((istreambuf_iterator<char>(fi)),{}), h((istreambuf_iterator<char>(hi)),{});if(h.size()<16)return 3;
 int n=a.size(),m=h[12];vector<int>head(65536,-1),prev(256,-1);auto hash=[&](int p){return ((int(a[p])*251+a[p+1])*251+a[p+2])&65535;};auto insert=[&](int p){if(p+2<n){int x=hash(p);prev[p&255]=head[x];head[x]=p;}};
 vector<uint8_t>o(h.begin(),h.begin()+16);
 for(int p=0;p<n;){int best=0,dist=0;if(p+2<n){int maxlen=min(254,n-p);for(int q=head[hash(p)];q>=0&&p-q<=254;q=prev[q&255]){if(q>=p)return 4;int cap=min(maxlen,p-q);if(cap<4||a[q]!=a[p]||a[q+1]!=a[p+1]||a[q+2]!=a[p+2])continue;int k=3;while(k<cap&&a[q+k]==a[p+k])k++;if(k>best){best=k;dist=p-q;if(k==maxlen)break;}}}int step=1;if(best>=4){int d=dist;if(dist>=m)d++;o.push_back(m);o.push_back(d);o.push_back(best);step=best;}else{o.push_back(a[p]);if(a[p]==m)o.push_back(m);}for(int k=0;k<step;k++)insert(p+k);p+=step;}
 auto put=[&](int p,uint32_t x){for(int i=0;i<4;i++)o[p+i]=(x>>(8*i))&255;};put(4,n);put(8,o.size()-4);ofstream fo(argv[3],ios::binary);fo.write((char*)o.data(),o.size());return !fo;
}
