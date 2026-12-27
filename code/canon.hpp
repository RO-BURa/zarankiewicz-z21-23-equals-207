// Canonical form of a multiset of blocks on at most 16 points (own implementation, no external library).
// Individualisation-refinement on the points; the result is the lexicographically least sorted block list
// among all leaves of an isomorphism-invariant search tree. Interchangeable points (transposition symmetric)
// are branched on once.
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <set>
#include <stdexcept>
#include <vector>
#ifndef WORDSIZE
#define WORDSIZE 64
#endif
using Blocks = std::vector<unsigned>;

namespace canon_detail {
inline uint64_t mix(uint64_t x) {
    x += 0x9e3779b97f4a7c15ULL; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return x ^ (x >> 31);
}
struct Search {
    int n, m; unsigned blk[40]; Blocks best; bool have = false;
    uint64_t best_trace[20]; int twin[16];
    using Col = std::array<uint8_t, 16>;
    // colours are 0..k-1 where colour = number of points in smaller cells (cell start)
    int refine(Col& c, uint64_t& trace) const {
        int cells = 0; { unsigned s = 0; for (int i = 0; i < n; ++i) s |= 1u << c[i]; cells = std::popcount(s); }
        while (true) {
            uint64_t pc[16], h[16]{};
            for (int i = 0; i < n; ++i) pc[i] = mix(c[i] + 1);
            uint64_t tot = 0;
            for (int b = 0; b < m; ++b) {
                uint64_t s = 0;
                for (unsigned x = blk[b]; x; x &= x - 1) s += pc[std::countr_zero(x)];
                s = mix(s); tot += s;
                for (unsigned x = blk[b]; x; x &= x - 1) h[std::countr_zero(x)] += s;
            }
            trace = mix(trace ^ tot);
            std::array<int, 16> ord; for (int i = 0; i < n; ++i) ord[i] = i;
            std::sort(ord.begin(), ord.begin() + n, [&](int a, int b) { return c[a] != c[b] ? c[a] < c[b] : h[a] < h[b]; });
            Col d{}; int k = 0;
            for (int i = 0; i < n; ++i) {
                if (i == 0 || c[ord[i]] != c[ord[i-1]] || h[ord[i]] != h[ord[i-1]]) { ++k; d[ord[i]] = i; }
                else d[ord[i]] = d[ord[i-1]];
                trace = mix(trace + h[ord[i]] + d[ord[i]]);
            }
            c = d;
            if (k == cells) return k;
            cells = k;
            if (k == n) return k;
        }
    }
    void leaf(const Col& c) {
        Blocks r(m, 0u);
        for (int b = 0; b < m; ++b) for (unsigned x = blk[b]; x; x &= x - 1) r[b] |= 1u << c[std::countr_zero(x)];
        std::sort(r.begin(), r.end());
        if (!have || r < best) { best = std::move(r); have = true; }
    }
    // Return after exploring; only children with the least trace at each depth are kept.
    void go(Col c, int k, int depth) {
        if (k == n) { leaf(c); return; }
        int size[17]{}; for (int i = 0; i < n; ++i) ++size[c[i]];
        // first smallest non-singleton cell
        int cell = -1; for (int s = 0; s < n; ++s) if (size[s] > 1 && (cell < 0 || size[s] < size[cell])) cell = s;
        Col child[16]; int kk[16]; uint64_t tr[16]; int cnt = 0; unsigned done = 0; uint64_t mn = ~0ULL;
        for (int i = 0; i < n; ++i) if (c[i] == cell) {
            if (done >> twin[i] & 1) continue;
            done |= 1u << twin[i];
            Col d = c;
            for (int j = 0; j < n; ++j) if (j != i && c[j] == cell) d[j] = cell + 1;
            uint64_t t = 1; kk[cnt] = refine(d, t); child[cnt] = d; tr[cnt] = t; mn = std::min(mn, t); ++cnt;
        }
        for (int a = 0; a < cnt; ++a) if (tr[a] == mn) go(child[a], kk[a], depth + 1);
    }
};
}

inline Blocks canonical_blocks(int points, const Blocks& blocks) {
    using namespace canon_detail;
    if (points > 16 || blocks.size() > 40) throw std::logic_error("canon size");
    Search s; s.n = points; s.m = blocks.size();
    std::copy(blocks.begin(), blocks.end(), s.blk);
    std::sort(s.blk, s.blk + s.m);
    // twin classes: i ~ j iff swapping i and j preserves the multiset of blocks
    for (int i = 0; i < points; ++i) s.twin[i] = i;
    for (int j = 1; j < points; ++j) for (int i = 0; i < j; ++i) if (s.twin[i] == i) {
        unsigned a[40]; int na = 0; unsigned both = 1u << i | 1u << j; bool cand = true; unsigned o[40];
        for (int b = 0; b < s.m; ++b) { unsigned x = s.blk[b] & both; if (x && x != both) { o[na] = s.blk[b]; a[na++] = s.blk[b] ^ both; } }
        if (na & 1) cand = false;
        if (cand) { std::sort(a, a + na); cand = std::equal(a, a + na, o); }
        if (cand) { s.twin[j] = i; break; }
    }
    Search::Col c{}; uint64_t t = 1; int k = s.refine(c, t);
    s.go(c, k, 0);
    return s.best;
}
inline bool fits(unsigned mask, const Blocks& blocks) {
    for (unsigned b : blocks) if (std::popcount(mask & b) > 2) return false;
    return true;
}
