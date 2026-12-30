"""
Wavelet Matrix + BIT（座標圧縮・一点加算・矩形和）
GitHub: https://github.com/mogobon/mogobon-s-library/blob/main/library/data_structure/WaveletMatrixBIT.py

points に今後加算する座標 (x, y)、initial に初期点 (x, y, 重み) を渡す。
初期点の座標も自動で登録する。同じ点の重みは合算する。矩形の境界は登録不要。
負の座標・負の加算も可。FenwickTree2D と同じ引数で add / sum を使える。

>>> wm = WaveletMatrixBIT([(1, 2), (3, 4)])
>>> wm.add(1, 2, 5)
>>> wm.add(3, 4, 7)
>>> wm.sum(0, 0, 3, 5)  # [0, 3) × [0, 5)
5
>>> wm.prefix_sum(4, 5)
12
>>> wm = WaveletMatrixBIT([(2, 1)], initial=[(1, 2, 5), (1, 2, 8)])
>>> wm.add(2, 1, -3)
>>> wm.sum(1, 1, 3, 3)
10

登録点数 N、異なる y の個数 M。ハッシュ操作は平均 O(1) とする。
構築 O(N log(N+1))、空間 O(N log(M+2))、加算・矩形和 O(log²(N+2))。

類題（下に実装例あり）
- Library Checker - Point Add Rectangle Sum
  https://judge.yosupo.jp/problem/point_add_rectangle_sum
  加算座標だけ先読みし、重みは時系列順に反映する。このまま提出可能。
- Library Checker - Rectangle Sum
  https://judge.yosupo.jp/problem/rectangle_sum
  初期点だけ渡せばよい。更新がなければ各段の BIT を累積和に置き換えられる。
- ABC106 D - AtCoder Express 2
  https://atcoder.jp/contests/abc106/tasks/abc106_d
  列車を点 (L, R) として数える。閉区間の右端は 1 を足す。
"""

from bisect import bisect_left


class WaveletMatrixBIT:
    def __init__(self, points=(), initial=()):
        weights = dict.fromkeys(points, 0)
        for x, y, w in initial:
            weights[x, y] = weights.get((x, y), 0) + w

        # x の範囲を添字区間に変換できるよう、同じ x の点を連続させる。
        coords = sorted(weights, key=lambda p: p[0])
        self.xs = [x for x, y in coords]
        self.ys = sorted({y for x, y in coords})
        # 読み出した重みの辞書を、座標から添字への辞書に再利用する。
        self.pos = weights
        rank = {y: i for i, y in enumerate(self.ys)}
        values = [rank[y] for x, y in coords]
        ws = [weights[p] for p in coords]
        for i, p in enumerate(coords):
            self.pos[p] = i
        n = len(coords)
        del coords, rank
        self.levels = []
        next_values, next_ws = [0] * n, [0] * n

        # 上限が全 y を含む場合の境界値 M も表現できる桁数にする。
        for k in reversed(range(len(self.ys).bit_length())):
            # zero[i] = 現在の並びの先頭 i 個のうち、第 k ビットが 0 の個数
            zero = [0] * (n + 1)
            for i in range(n):
                zero[i + 1] = zero[i] + 1 - ((values[i] >> k) & 1)

            # 0 側は先頭、1 側は mid から。作業配列は全段で使い回す。
            mid = zero[n]
            for i in range(n):
                j = zero[i] if zero[i] != zero[i + 1] else mid + i - zero[i]
                next_values[j] = values[i]
                next_ws[j] = ws[i]
            values, next_values = next_values, values
            ws, next_ws = next_ws, ws
            bit = [0] + ws[:mid]
            # y < 上限 の集計で足すのは 0 側だけ。初期 BIT は線形構築。
            for i in range(1, len(bit)):
                j = i + (i & -i)
                if j < len(bit):
                    bit[j] += bit[i]
            self.levels.append((k, zero, bit))

    def add(self, x, y, delta):
        """登録済みの点に加算。未登録なら KeyError。"""
        i = self.pos[x, y]
        for k, zero, bit in self.levels:
            j = zero[i]
            if zero[i + 1] == j:  # 1 側
                i = zero[-1] + i - j
            else:  # 0 側
                i = j
                j += 1
                while j < len(bit):
                    bit[j] += delta
                    j += j & -j

    def _less(self, l, r, upper):
        """添字区間 [l, r) で、圧縮した y が upper 未満の重みの和。"""
        ans = 0
        for k, zero, bit in self.levels:
            if l == r:
                break
            a, b = zero[l], zero[r]
            if upper >> k & 1:
                # 0 側はすべて条件を満たす。1 側だけ次の桁を調べる。
                l, r = zero[-1] + l - a, zero[-1] + r - b
                while b:
                    ans += bit[b]
                    b -= b & -b
                while a:
                    ans -= bit[a]
                    a -= a & -a
            else:
                l, r = a, b
        return ans

    def prefix_sum(self, x, y):
        """x 未満かつ y 未満の点の重みの総和。"""
        return self._less(0, bisect_left(self.xs, x), bisect_left(self.ys, y))

    def sum(self, l, d, r, u):
        """半開矩形 [l, r) × [d, u) の重みの総和。"""
        if l >= r or d >= u:
            return 0
        i, j = bisect_left(self.xs, l), bisect_left(self.xs, r)
        lo, hi = bisect_left(self.ys, d), bisect_left(self.ys, u)
        if i == j or lo == hi:
            return 0
        return self._less(i, j, hi) - self._less(i, j, lo)


def solve_point_add_rectangle_sum():
    from sys import stdin
    read = iter(map(int, stdin.buffer.read().split())).__next__
    N, Q = read(), read()
    initial = [(read(), read(), read()) for _ in range(N)]
    queries = []
    points = []
    for _ in range(Q):
        if read() == 0:
            x, y, w = read(), read(), read()
            points.append((x, y))
            queries.append((0, x, y, w))
        else:
            queries.append((1, read(), read(), read(), read()))

    # 座標だけ先に登録する。未来の加算はまだ反映しない。
    del read
    wm = WaveletMatrixBIT(points, initial)
    del points, initial
    ans = []
    for q in queries:
        if q[0] == 0:
            _, x, y, w = q
            wm.add(x, y, w)
        else:
            _, l, d, r, u = q
            ans.append(str(wm.sum(l, d, r, u)))
    if ans:
        print("\n".join(ans))


def solve_rectangle_sum():
    from sys import stdin
    input = stdin.buffer.readline

    N, Q = map(int, input().split())
    wm = WaveletMatrixBIT(initial=(map(int, input().split()) for _ in range(N)))
    for _ in range(Q):
        print(wm.sum(*map(int, input().split())))


def solve_abc106_d():
    from sys import stdin
    input = stdin.buffer.readline

    N, M, Q = map(int, input().split())
    trains = [tuple(map(int, input().split())) for _ in range(M)]
    wm = WaveletMatrixBIT(trains)
    for L, R in trains:
        wm.add(L, R, 1)
    for _ in range(Q):
        p, q = map(int, input().split())
        print(wm.sum(p, p, q + 1, q + 1))


if __name__ == "__main__":
    solve_point_add_rectangle_sum()
    # solve_rectangle_sum()
    # solve_abc106_d()
