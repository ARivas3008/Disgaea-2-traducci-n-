#include <fstream>
#include <vector>
#include <cstdint>
#include <iostream>
#include <algorithm>
using namespace std;
struct T{int p,n,d;};
int main(int argc,char**argv){
 if(argc!=6)return 1;
 ifstream f(argv[1],ios::binary);vector<unsigned char>a((istreambuf_iterator<char>(f)),{});
 int key=stoi(argv[3]), target=stoi(argv[4])-16;
 vector<int> head(65536,-1),prev(a.size(),-1);vector<T> ts;
 auto h=[&](int i){return ((a[i]*251+a[i+1])*251+a[i+2])&65535;};
 auto add=[&](int i){if(i+2<(int)a.size()){int z=h(i);prev[i]=head[z];head[z]=i;}};
 int size=0, prefix=stoi(argv[5]);
 for(int i=0;i<prefix;i++)add(i);
 for(int i=prefix;i<(int)a.size();){
   int best=0,d=0,limit=min(255,(int)a.size()-i);
   if(limit>=3)for(int j=head[h(i)];j>=0&&i-j<=254;j=prev[j]){
     int n=0;while(n<limit&&a[j+n]==a[i+n])++n;
     if(n>best){best=n;d=i-j;if(n==limit)break;}
   }
   if(best>=4){ts.push_back({i,best,d});size+=3;}
   else{best=1;ts.push_back({i,1,0});size+=1+(a[i]==key);}
   for(int k=0;k<best;k++)add(i+k);i+=best;
 }
 cerr<<"greedy "<<size+16<<" target "<<target+16<<"\n";
 if(size>target)return 2;
 vector<unsigned char>b; b.reserve(target);int extra=target-size;
 auto lit=[&](int p){b.push_back(a[p]);if(a[p]==key)b.push_back(key);};
 for(auto t:ts){
   if(!t.d){lit(t.p);continue;}
   while(extra&&t.n>3){
     int cost=1+(a[t.p]==key);
     if(cost>extra)break;
     lit(t.p++);t.n--;extra-=cost;
   }
   if(t.n>=1){b.push_back(key);b.push_back(t.d+(t.d>=key));b.push_back(t.n);}
 }
 if(extra||b.size()!=target){cerr<<"remaining "<<extra;return 3;}
 ofstream o(argv[2],ios::binary);o.write((char*)b.data(),b.size());
}
