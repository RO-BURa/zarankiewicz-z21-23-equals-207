// Families of blocks of size 5 and 6 (pairwise meeting in <=2 points) up to isomorphism with #5 + 2*#6 >= need.
#include "canon.hpp"
#include <iostream>
#include <string>
int main(int argc,char**argv){int n=std::stoi(argv[1]),need=std::stoi(argv[2]);int only6=argc>3?std::stoi(argv[3]):0;Blocks pool;
 for(unsigned b=0;b<(1u<<n);++b){int s=std::popcount(b);if(s==5||s==6)pool.push_back(b);}
 std::set<Blocks> level{Blocks{}};
 while(!level.empty()){for(auto&f:level){int g=0,s6=0;for(auto b:f){g+=std::popcount(b)-4;s6+=std::popcount(b)==6;}if(g>=need&&s6>=only6){for(auto b:f)std::cout<<b<<' ';std::cout<<'\n';}}
  std::set<Blocks> nx;for(auto&f:level)for(auto b:pool){if(!fits(b,f))continue;auto e=f;e.push_back(b);nx.insert(canonical_blocks(n,e));}level.swap(nx);}}
