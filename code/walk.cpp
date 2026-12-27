// walk.cpp: completeness test of a catalogue.  walk points total minload steps seed < catalogue
// Starts from random members, replaces two to four blocks by random admissible ones (total >= bound, every load >= minload),
// and looks every family reached up in the catalogue.
#include "canon.hpp"
#include <iostream>
#include <random>
#include <string>
#include <chrono>
static uint64_t h(const Blocks& b) { uint64_t x = 1469598103934665603ULL; for (unsigned v : b) x = canon_detail::mix(x ^ v); return x; }
int main(int c, char** v) {
    int p = atoi(v[1]), total = atoi(v[2]), ml = atoi(v[3]); double secs = atof(v[4]); std::mt19937_64 r(atoi(v[5]));
    std::vector<uint64_t> S; std::vector<Blocks> start; std::string s; std::ios::sync_with_stdio(false); size_t n = 0;
    while (std::getline(std::cin, s)) { Blocks b; unsigned x = 0; bool in = false; for (char ch : s) if (ch >= '0' && ch <= '9') { x = x*10 + ch - '0'; in = true; } else if (in) { b.push_back(x); x = 0; in = false; } if (in) b.push_back(x);
        S.push_back(h(b)); ++n; if (start.size() < 20000) start.push_back(b); else if (r() % n < 20000) start[r() % 20000] = b; }
    std::sort(S.begin(), S.end()); std::vector<unsigned> pool; for (unsigned b = 0; b < (1u << p); ++b) if (std::popcount(b) >= 2 && std::popcount(b) <= 5) pool.push_back(b);
    long ok = 0, miss = 0, moved = 0; auto t0 = std::chrono::steady_clock::now(); Blocks cur = start[r() % start.size()]; std::vector<uint64_t> seen;
    for (long it = 0; ; ++it) { if (it % 256 == 0 && std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count() > secs) break;
        if (r() % 50 == 0) cur = start[r() % start.size()];
        Blocks b = cur; int k = 2 + r() % 3; for (int i = 0; i < k; ++i) { size_t j = r() % b.size(); b[j] = b.back(); b.pop_back(); }
        for (int i = 0; i < k; ++i) { int t = 0; std::vector<unsigned> cand; int need = 0; for (unsigned q : b) need += std::popcount(q); need = total - need - 5 * (k - i - 1); if (need < 2) need = 2;
            for (unsigned q : pool) if (std::popcount(q) >= std::min(need, 5) && fits(q, b)) cand.push_back(q); if (cand.empty()) break; b.push_back(cand[r() % cand.size()]); (void)t; }
        if (b.size() != cur.size()) continue; int w = 0; int L[16]{}; for (unsigned q : b) { w += std::popcount(q); for (int j = 0; j < p; ++j) L[j] += q >> j & 1; }
        if (w < total) continue; bool good = true; for (int j = 0; j < p; ++j) good &= L[j] >= ml; if (!good) continue;
        Blocks z = canonical_blocks(p, b); uint64_t y = h(z); if (std::binary_search(S.begin(), S.end(), y)) ++ok; else { ++miss; if (miss < 4) { std::cout << "MISSING"; for (unsigned q : z) std::cout << ' ' << q; std::cout << '\n'; } }
        seen.push_back(y); cur = b; }
    std::sort(seen.begin(), seen.end()); seen.erase(std::unique(seen.begin(), seen.end()), seen.end());
    std::cout << "points " << p << " total>=" << total << ": catalogue " << n << ", families reached " << ok + miss << " (" << seen.size() << " different), missing " << miss << '\n'; }
