"""Vectorise the compatibility rows of borders.cpp (same result, faster).  usage: patch_borders.py in out"""
import sys
s=open(sys.argv[1]).read()
a=s.index("                for (int j = 0; j < V; ++j) {\n                    if (j == i) continue;"); b=s.index("        return rows[i].data();")
new='''                const __m512i two = _mm512_set1_epi32(2);
                for (int j = 0; j < V; j += 16) {
                    __mmask16 ok = V - j >= 16 ? 0xffff : (1u << (V - j)) - 1;
                    __m512i x = _mm512_maskz_loadu_epi32(ok, lines.data() + j);
                    for (int k = 0; k < nh && ok; ++k)
                        ok = _mm512_mask_cmple_epu32_mask(ok, _mm512_popcnt_epi32(_mm512_and_si512(x, _mm512_set1_epi32(hits[k]))), two);
                    row_i[j >> 6] |= uint64_t(ok) << (j & 63);
                }
                row_i[i >> 6] &= ~(1ULL << (i & 63));
            }
        }
'''
s=s[:a]+new+s[b:]
open(sys.argv[2],'w').write(s.replace("#include <vector>","#include <vector>\n#include <immintrin.h>",1))
