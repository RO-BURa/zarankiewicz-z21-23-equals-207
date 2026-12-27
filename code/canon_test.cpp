#include "canon.hpp"
#include <random>
#include <iostream>
#include <numeric>
int main(){std::mt19937 r(7);long bad=0,tot=0;for(int it=0;it<200000;++it){int n=6+r()%7,m=r()%23;Blocks b;int mode=r()%3;for(int i=0;i<m;++i){unsigned x=0;int sz=mode==0?4:3+r()%3;while(std::popcount(x)<sz)x|=1u<<r()%n;b.push_back(x);}if(mode==2)for(int i=0;i<m/2;++i)b[i]=((b[m-1-i]<<1)|(b[m-1-i]>>(n-1)))&((1u<<n)-1);
auto a=canonical_blocks(n,b);std::vector<int>p(n);std::iota(p.begin(),p.end(),0);std::shuffle(p.begin(),p.end(),r);Blocks c;for(auto x:b){unsigned y=0;for(int i=0;i<n;++i)if(x>>i&1)y|=1u<<p[i];c.push_back(y);}std::shuffle(c.begin(),c.end(),r);if(canonical_blocks(n,c)!=a)++bad;++tot;}std::cout<<bad<<" bad of "<<tot<<"\n";}
