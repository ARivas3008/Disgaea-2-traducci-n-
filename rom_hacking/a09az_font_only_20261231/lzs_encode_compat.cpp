#include <vector>
#include <fstream>
#include <iostream>
#include <algorithm>
using namespace std;
vector<unsigned char> read(char *p){ifstream f(p,ios::binary);return vector<unsigned char>((istreambuf_iterator<char>(f)),{});}
int main(int argc,char**argv){if(argc!=4)return 1;auto b=read(argv[1]),old=read(argv[2]);if(old.size()<16)return 2;unsigned key=old[12];vector<unsigned char> o(old.begin(),old.begin()+16);vector<int> head(1<<16,-1),prev(b.size(),-1);auto hash=[&](int p){return ((b[p]*251+b[p+1])*251+b[p+2])&65535;};int n=b.size();auto add=[&](int p){if(p+2<n){int h=hash(p);prev[p]=head[h];head[h]=p;}};for(int p=0;p<n;){int best=0,dist=0,limit=min(255,n-p);if(p+2<n){int h=hash(p);for(int q=head[h];q>=0&&p-q<=254;q=prev[q]){int l=0;int safe=min(limit,p-q);while(l<safe&&b[q+l]==b[p+l])++l;if(l>best){best=l;dist=p-q;if(l==limit)break;}}}if(best>=4){o.push_back(key);o.push_back(dist+(dist>=key));o.push_back(best);for(int j=0;j<best;j++)add(p+j);p+=best;}else{unsigned x=b[p];o.push_back(x);if(x==key)o.push_back(key);add(p++);}}unsigned z=o.size()-4;for(int j=0;j<4;j++){o[4+j]=(n>>(8*j))&255;o[8+j]=(z>>(8*j))&255;}ofstream f(argv[3],ios::binary);f.write((char*)o.data(),o.size());cerr<<n<<" -> "<<o.size()<<"\n";}




