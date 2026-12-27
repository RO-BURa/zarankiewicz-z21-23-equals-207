// heavy.cpp: exclude completions of a marked-line projection for given degree multisets of the missing lines.
// usage: heavy points n cmin cmax h  "a8 a9 a10 a11 a12" ["..." ...]   (stdin: projections, n block masks per line)
// The missing lines avoid the marked line.  For every multiset, all lines of degree >= h are searched for
// exhaustively (triple condition against marked lines and one another; every one of the n positions must be able to
// reach cmin and must not exceed cmax).  A projection for which some multiset has a feasible heavy part is printed as
// "open <line>"; it is then handed to the complete border search.  Otherwise it is excluded.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
#include <immintrin.h>
using Mask = uint32_t; using std::vector;
int P, n, cmin, cmax, H;
constexpr int MAXW = 256; // up to 16384 candidates
struct Gen { // all d-subsets of n positions meeting every pair-intersection in <=2 positions
    std::array<std::array<Mask,24>,24> forb{};
    Gen(const vector<Mask>& pairs) { for (Mask b : pairs) for (Mask s = b; s; s &= s-1) { int h = std::countr_zero(s);
        for (Mask t = s & (s-1); t; t &= t-1) { int i = std::countr_zero(t); forb[h][i] |= t & (t-1); } } }
    void go(Mask pool, Mask ch, int left, vector<Mask>& out) const {
        if (!left) { out.push_back(ch); return; }
        while (std::popcount(pool) >= left) { Mask bit = pool & -pool; pool ^= bit; int i = std::countr_zero(bit); Mask nx = pool;
            for (Mask s = ch; s; s &= s-1) nx &= ~forb[std::countr_zero(s)][i];
            go(nx, ch | bit, left-1, out); } }
};
struct Layer { int V = 0, W = 0; vector<Mask> v; vector<uint64_t> adj; vector<char> have; std::array<vector<uint64_t>,24> cover; };
vector<Mask> fixed_;
inline void row_against(const vector<Mask>& fx, Mask a, const vector<Mask>& v, uint64_t* out, int W) {
    // bit j set iff |a & v_j & f| <= 2 for all f in fx
    Mask hits[64]; int nh = 0; for (Mask f : fx) if (std::popcount(a & f) >= 3) hits[nh++] = a & f;
    std::fill(out, out + W, 0); const int V = v.size(); const __m512i two = _mm512_set1_epi32(2);
    for (int j = 0; j < V; j += 16) { int m = std::min(16, V - j); __mmask16 ok = m == 16 ? 0xffff : (1u << m) - 1;
        __m512i x = _mm512_maskz_loadu_epi32(ok, v.data() + j);
        for (int k = 0; k < nh && ok; ++k) ok = _mm512_mask_cmple_epu32_mask(ok, _mm512_popcnt_epi32(_mm512_and_si512(x, _mm512_set1_epi32(hits[k]))), two);
        out[j >> 6] |= uint64_t(ok) << (j & 63); }
}
Layer lay[25];
const uint64_t* adj(Layer& L, int i) { uint64_t* r = L.adj.data() + size_t(i) * L.W;
    if (!L.have[i]) { row_against(fixed_, L.v[i], L.v, r, L.W); r[i>>6] &= ~(1ULL << (i&63)); L.have[i] = 1; } return r; }
void build(Layer& L, vector<Mask>&& v) { L.v = std::move(v); L.V = L.v.size(); L.W = (L.V + 63) / 64; L.adj.assign(size_t(L.V) * L.W, 0); L.have.assign(L.V, 0);
    for (int j = 0; j < n; ++j) { L.cover[j].assign(L.W, 0); for (int i = 0; i < L.V; ++i) if (L.v[i] >> j & 1) L.cover[j][i>>6] |= 1ULL << (i&63); } }
long nodes = 0;
// choose k more lines from layer d inside cand, then go to the next lower layer
struct State { std::array<int,24> cur; vector<Mask> added; int cnt[25]; int light; };
bool descend(State& S, int d);
bool color_ok(Layer& L, const uint64_t* cand, int k) { // greedy colouring needs >= k colours
    uint64_t un[MAXW], av[MAXW]; int W = L.W; std::copy(cand, cand + W, un); int s = 0;
    for (int c = 0; ; ++c) { while (s < W && !un[s]) ++s; if (s == W) return c >= k; if (c + 1 >= k) return true;
        for (int w = s; w < W; ++w) av[w] = un[w];
        for (int w = s; w < W; ++w) while (av[w]) { int i = (w << 6) + std::countr_zero(av[w]); uint64_t b = av[w] & -av[w]; un[w] ^= b; av[w] ^= b; const uint64_t* r = adj(L, i); for (int x = w; x < W; ++x) av[x] &= ~r[x]; } }
}
bool pick(State& S, int d, int k, uint64_t* cand) {
    ++nodes; if (k == 0) return descend(S, d - 1);
    Layer& L = lay[d]; int W = L.W;
    int later = S.light; for (int e = H; e < d; ++e) later += S.cnt[e];
    int R = later + k; // lines still to come in total
    // positions: capacity and need
    for (int j = 0; j < n; ++j) { int need = cmin - S.cur[j]; if (need > R) return false;
        if (S.cur[j] >= cmax) for (int w = 0; w < W; ++w) cand[w] &= ~L.cover[j][w];
        if (need == R) for (int w = 0; w < W; ++w) cand[w] &= L.cover[j][w]; }
    int tot = 0; for (int w = 0; w < W; ++w) tot += std::popcount(cand[w]); if (tot < k) return false;
    // needed coverage by this layer
    int bj = -1, bc = tot + 1;
    for (int j = 0; j < n; ++j) { int need = cmin - S.cur[j] - later; if (need <= 0) continue; int c = 0; for (int w = 0; w < W; ++w) c += std::popcount(cand[w] & L.cover[j][w]);
        if (c < need) return false; c -= need - 1; if (c < bc) { bc = c; bj = j; } }
    if (k >= 2 && !color_ok(L, cand, k)) return false;
    uint64_t br[MAXW]; for (int w = 0; w < W; ++w) br[w] = bj >= 0 ? cand[w] & L.cover[bj][w] : cand[w];
    int branch = bj >= 0 ? bc : tot - k + 1;
    for (int w = 0; w < W && branch > 0; ++w) while (br[w] && branch > 0) { --branch;
        int i = (w << 6) + std::countr_zero(br[w]); br[w] &= br[w] - 1; cand[i>>6] &= ~(1ULL << (i&63)); Mask a = L.v[i];
        uint64_t nx[MAXW]; const uint64_t* r = adj(L, i); int c = 0; for (int x = 0; x < W; ++x) { nx[x] = cand[x] & r[x]; c += std::popcount(nx[x]); }
        if (c < k - 1) continue;
        if (k > 1) { Mask hs[32]; int nh = 0; for (Mask b : S.added) if (std::popcount(a & b) >= 3) hs[nh++] = a & b;
            if (nh) for (int x = 0; x < W; ++x) for (uint64_t t = nx[x]; t; t &= t-1) { int q = (x << 6) + std::countr_zero(t); for (int h = 0; h < nh; ++h) if (std::popcount(hs[h] & L.v[q]) > 2) { nx[x] &= ~(t & -t); break; } } }
        for (Mask t = a; t; t &= t-1) ++S.cur[std::countr_zero(t)]; S.added.push_back(a); --S.cnt[d];
        bool ok = pick(S, d, k - 1, nx);
        ++S.cnt[d]; S.added.pop_back(); for (Mask t = a; t; t &= t-1) --S.cur[std::countr_zero(t)];
        if (ok) return true; }
    return false;
}
bool descend(State& S, int d) {
    while (d >= H && !S.cnt[d]) --d;
    if (d < H) return true;
    Layer& L = lay[d]; if (L.V < S.cnt[d]) return false;
    uint64_t cand[MAXW]; std::fill(cand, cand + L.W, ~0ULL); if (L.V & 63) cand[L.W-1] = (1ULL << (L.V & 63)) - 1;
    uint64_t t[MAXW]; vector<Mask> fx = fixed_; // restrict by lines already added in other layers
    for (Mask a : S.added) { row_against(fixed_, a, L.v, t, L.W); for (int w = 0; w < L.W; ++w) cand[w] &= t[w]; }
    for (size_t i = 0; i < S.added.size(); ++i) for (size_t j = 0; j < i; ++j) { Mask ab = S.added[i] & S.added[j]; if (std::popcount(ab) < 3) continue;
        for (int w = 0; w < L.W; ++w) for (uint64_t b = cand[w]; b; b &= b-1) if (std::popcount(L.v[(w<<6)+std::countr_zero(b)] & ab) > 2) cand[w] &= ~(b & -b); }
    return pick(S, d, S.cnt[d], cand);
}
int main(int argc, char** argv) {
    P = atoi(argv[1]); n = atoi(argv[2]); cmin = atoi(argv[3]); cmax = atoi(argv[4]); H = atoi(argv[5]);
    vector<std::array<int,25>> goals; int top = 0;
    for (int i = 6; i < argc; ++i) { std::istringstream in(argv[i]); std::array<int,25> g{}; int d = 0; for (int x; in >> x; ++d) { g[d] = x; if (x) top = std::max(top, d); } goals.push_back(g); }
    std::string line; long done = 0, open = 0;
    while (std::getline(std::cin, line)) {
        std::istringstream in(line); vector<Mask> b; for (Mask x; in >> x;) b.push_back(x);
        if (int(b.size()) != n) { std::cerr << "bad length\n"; return 2; }
        fixed_.assign(P, 0); State S; S.cur.fill(0); for (int i = 0; i < n; ++i) { S.cur[i] = std::popcount(b[i]); for (int j = 0; j < P; ++j) fixed_[j] |= ((b[i] >> j) & 1u) << i; }
        vector<Mask> pr; for (int i = 0; i < P; ++i) for (int j = 0; j < i; ++j) pr.push_back(fixed_[i] & fixed_[j]);
        Gen g(pr); for (int d = H; d <= top; ++d) { vector<Mask> v; g.go((1u << n) - 1, 0, d, v); if (v.size() > MAXW * 64u) { std::cerr << "pool too large\n"; return 3; } build(lay[d], std::move(v)); }
        bool feas = false; for (auto& G : goals) { S.light = 0; S.added.clear(); for (int d = 0; d < 25; ++d) { S.cnt[d] = d >= H ? G[d] : 0; if (d < H) S.light += G[d]; } if (descend(S, top)) { feas = true; break; } }
        ++done; if (feas) { ++open; std::cout << "open " << line << '\n'; }
    }
    std::cout << "processed " << done << " open " << open << " nodes " << nodes << '\n';
}
