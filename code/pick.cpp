// pick p file-type: keep catalogue lines whose full degree (load+1) counts over 8..12 equal argv[2..6]
#include <iostream>
#include <string>
#include <cstdlib>
int main(int c,char**v){int p=atoi(v[1]);int w[5];for(int i=0;i<5;++i)w[i]=atoi(v[2+i]);std::string s;std::ios::sync_with_stdio(false);while(std::getline(std::cin,s)){int L[13]{};unsigned x=0;bool in=false;for(char ch:s){if(ch>='0'&&ch<='9'){x=x*10+ch-'0';in=true;}else if(in){for(int j=0;j<p;++j)L[j]+=x>>j&1;x=0;in=false;}}if(in)for(int j=0;j<p;++j)L[j]+=x>>j&1;int k[5]{};bool ok=true;for(int j=0;j<p;++j){int d=L[j]+1-8;if(d<0||d>4)ok=false;else ++k[d];}for(int i=0;i<5;++i)ok&=k[i]==w[i];if(ok)std::cout<<s<<'\n';}}
