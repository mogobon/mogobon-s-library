"""
二次元 BIT（座標圧縮・一点加算・矩形和）
GitHub: https://github.com/mogobon/mogobon-s-library/blob/main/library/data_structure/FenwickTree2D.py

初期点と今後 add する点をまとめて渡す。初期値はすべて 0。
矩形の境界は未登録でもよい。負の座標や同じ点への複数回の加算にも対応。

>>> bit = FenwickTree2D([(1, 2), (3, 4)])
>>> bit.add(1, 2, 5)
>>> bit.add(3, 4, 7)
>>> bit.sum(0, 0, 3, 5)  # [0, 3) × [0, 5)
5
>>> bit.prefix_sum(4, 5)  # x < 4 かつ y < 5
12

登録点数 N に対して構築 O(N log N)（ハッシュ操作は平均 O(1)）、空間 O(N log N)、各操作 O(log² N)。

類題
- Library Checker - Point Add Rectangle Sum
  https://judge.yosupo.jp/problem/point_add_rectangle_sum
  クエリを先読みし、初期点と追加予定の点を登録してから順に処理する。
- Library Checker - Rectangle Sum
  https://judge.yosupo.jp/problem/rectangle_sum
  初期点の重みを add し、各矩形の和を sum で求める。
- ABC106 D - AtCoder Express 2
  https://atcoder.jp/contests/abc106/tasks/abc106_d
  列車を点 (L, R) として 1 加算する。[p, q] に収まる本数は sum(p, p, q+1, q+1)。
"""

from bisect import bisect_left


class FenwickTree2D:
    def __init__(self, points):
        points = set(points)
        self.xs = sorted({x for x, y in points})
        self.n = len(self.xs)
        self.ys = [[] for _ in range(self.n + 1)]

        # y 順に配ると、各ノードの y 座標を昇順かつ重複なしで作れる。
        for x, y in sorted(points, key=lambda p: p[1]):
            i = bisect_left(self.xs, x) + 1
            while i <= self.n:
                ys = self.ys[i]
                if not ys or ys[-1] != y:
                    ys.append(y)
                i += i & -i

        self.points = points
        self.data = [[0] * (len(ys) + 1) for ys in self.ys]

    def add(self, x, y, delta):
        """登録済みの点 (x, y) に delta を加算する。"""
        if (x, y) not in self.points:
            raise KeyError((x, y))

        i = bisect_left(self.xs, x) + 1
        while i <= self.n:
            row = self.data[i]
            j = bisect_left(self.ys[i], y) + 1
            while j < len(row):
                row[j] += delta
                j += j & -j
            i += i & -i

    def prefix_sum(self, x, y):
        """座標が x 未満かつ y 未満の点の総和を返す。"""
        total = 0
        i = bisect_left(self.xs, x)
        while i:
            row = self.data[i]
            j = bisect_left(self.ys[i], y)
            while j:
                total += row[j]
                j -= j & -j
            i -= i & -i
        return total

    def sum(self, l, d, r, u):
        """半開矩形 [l, r) × [d, u) の総和を返す。"""
        if l >= r or d >= u:
            return 0
        s = self.prefix_sum
        return s(r, u) - s(l, u) - s(r, d) + s(l, d)


# 使用例 1  ABC106 D - AtCoder Express 2
# https://atcoder.jp/contests/abc106/tasks/abc106_d
def solve_abc106_d():
    from sys import stdin
    input = stdin.buffer.readline

    N, M, Q = map(int, input().split())
    trains = [tuple(map(int, input().split())) for _ in range(M)]

    # 1 本の列車を 1 点 (L, R) とみなす。同じ区間の列車も 1 本ずつ数える。
    bit = FenwickTree2D(trains)
    for L, R in trains:
        bit.add(L, R, 1)

    for _ in range(Q):
        p, q = map(int, input().split())
        # p <= L <= R <= q ⇔ L, R がともに [p, q+1) に入る。
        print(bit.sum(p, p, q + 1, q + 1))


# 使用例 2  Library Checker - Rectangle Sum
# https://judge.yosupo.jp/problem/rectangle_sum
def solve_rectangle_sum():
    from sys import stdin
    input = stdin.buffer.readline

    N, Q = map(int, input().split())
    points = [tuple(map(int, input().split())) for _ in range(N)]

    # 座標の登録だけでは重みは 0。構築後に初期値を加算する。
    bit = FenwickTree2D((x, y) for x, y, w in points)
    for x, y, w in points:
        bit.add(x, y, w)

    for _ in range(Q):
        l, d, r, u = map(int, input().split())
        print(bit.sum(l, d, r, u))


# 使用例 3  Library Checker - Point Add Rectangle Sum
# https://judge.yosupo.jp/problem/point_add_rectangle_sum
def solve_point_add_rectangle_sum():
    from sys import stdin
    input = stdin.buffer.readline

    N, Q = map(int, input().split())
    points = [tuple(map(int, input().split())) for _ in range(N)]
    queries = [tuple(map(int, input().split())) for _ in range(Q)]

    # 先読みで登録するのは座標だけ。矩形の境界は登録不要。
    coords = [(x, y) for x, y, w in points]
    for query in queries:
        if query[0] == 0:
            _, x, y, w = query
            coords.append((x, y))

    bit = FenwickTree2D(coords)
    for x, y, w in points:
        bit.add(x, y, w)

    # 未来の加算を手前の質問に含めないよう、重みは入力順に反映する。
    for query in queries:
        if query[0] == 0:
            _, x, y, w = query
            bit.add(x, y, w)
        else:
            _, l, d, r, u = query
            print(bit.sum(l, d, r, u))


if __name__ == "__main__":
    # 解く問題に合わせて、呼び出す関数を 1 つ選ぶ。
    solve_abc106_d()
    # solve_rectangle_sum()
    # solve_point_add_rectangle_sum()
