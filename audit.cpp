// Cross-check the six-vertex inequality without identifying isomorphic systems.
// Each triple gets a bit, ordered by its six-bit vertex mask.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <vector>

using namespace std;

int index_of[64];
long long correction[16][64][64];

int triple(int a, int b, int c) {
    return 1 << index_of[(1 << a) | (1 << b) | (1 << c)];
}

struct Order {
    int root[4];
    int pairs[2][6];
};

vector<Order> make_orders() {
    vector<Order> orders;
    array<int, 6> p = {0, 1, 2, 3, 4, 5};
    do {
        Order w;
        int pair = 0, face = 0;
        for (int i = 0; i < 4; ++i) {
            for (int j = i + 1; j < 4; ++j) {
                for (int k = j + 1; k < 4; ++k)
                    w.root[face++] = triple(p[i], p[j], p[k]);
                for (int k = 4; k < 6; ++k)
                    w.pairs[k - 4][pair] = triple(p[i], p[j], p[k]);
                ++pair;
            }
        }
        assert(pair == 6 && face == 4);
        orders.push_back(w);
    } while (next_permutation(p.begin(), p.end()));
    return orders;
}

void read_squares() {
    int g, rows = 0;
    while (cin >> g) {
        assert(0 <= g && g < 16);
        long long v[64];
        for (auto &x : v) {
            cin >> x;
            assert(cin && x > -100000000 && x < 100000000);
        }
        for (int i = 0; i < 64; ++i)
            for (int j = 0; j < 64; ++j)
                correction[g][i][j] += v[i] * (v[i] + 15 * v[j]);
        ++rows;
    }
    assert(rows == 54);
}

int main() {
    vector<int> edges, quartets;
    for (int t = 0; t < 64; ++t) {
        if (__builtin_popcount(t) != 3) continue;
        index_of[t] = edges.size();
        edges.push_back(t);
    }
    for (int t = 0; t < 64; ++t) {
        if (__builtin_popcount(t) != 4) continue;
        int mask = 0;
        for (int e : edges)
            if ((e & t) == e) mask |= 1 << index_of[e];
        quartets.push_back(mask);
    }
    read_squares();
    const auto orders = make_orders();
    assert(edges.size() == 20 && quartets.size() == 15 && orders.size() == 720);

    long long best = 0;
    int total = 0;
    for (int x = 0; x < (1 << 20); ++x) {
        int bad = 0;
        bool complete = false;
        for (int q : quartets) {
            int count = __builtin_popcount(q & x);
            if (count == 4) {
                complete = true;
                break;
            }
            if (count == 3) ++bad;
        }
        if (complete) continue;
        ++total;
        long long score = (285LL * __builtin_popcount(x) - 323LL * bad)
                          * 1000000000000LL;
        for (const auto &w : orders) {
            int g = 0, i = 0, j = 0;
            for (int k = 3; k >= 0; --k)
                g = 2 * g + bool(x & w.root[k]);
            for (int k = 5; k >= 0; --k) {
                i = 2 * i + bool(x & w.pairs[0][k]);
                j = 2 * j + bool(x & w.pairs[1][k]);
            }
            score += 5 * correction[g][i][j];
        }
        best = max(best, score);
    }
    assert(total == 477965);
    assert(best == 62739475353LL * 32000LL);
    cout << "Checked " << total << " labeled systems.\n"
         << "Maximum corrected score = " << best << "/5000000000000 < 402.\n";
}
