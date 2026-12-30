"""
Heavy-Light Decomposition（HL 分解）
GitHub: https://github.com/mogobon/mogobon-s-library/blob/main/library/data_structure/HLD.py

木の隣接リストを渡す。頂点番号と pos は 0 始まり、区間は半開区間 [l, r)。
pos[v] は頂点 v を配列に置く位置、order[i] は位置 i にある頂点。
head[v] は v と同じ heavy path の最上端の頂点。根の親は -1。

>>> hld = HLD([[1, 2], [0, 3, 4], [0], [1], [1]])
>>> hld.lca(3, 4)
1
>>> l, r = hld.subtree(1)
>>> sorted(hld.order[l:r])
[1, 3, 4]
>>> sorted(v for l, r in hld.path(3, 2) for v in hld.order[l:r])
[0, 1, 2, 3]

構築・空間 O(N)、LCA・パス分解 O(log N)、部分木の区間取得 O(1)。
BIT と併用すると一点加算・部分木和 O(log N)、パス和 O(log² N)。

類題（下に実装例あり）
- Library Checker - Lowest Common Ancestor
  https://judge.yosupo.jp/problem/lca
- Library Checker - Vertex Add Subtree Sum
  https://judge.yosupo.jp/problem/vertex_add_subtree_sum
- Library Checker - Vertex Add Path Sum
  https://judge.yosupo.jp/problem/vertex_add_path_sum
"""


class HLD:
    def __init__(self, g, root=0):
        n = len(g)
        parent = self.parent = [-1] * n
        depth = self.depth = [0] * n
        size = self.size = [1] * n
        head = self.head = [root] * n
        pos = self.pos = [0] * n
        order = self.order = []

        # 親から子の順に並べ、逆順に部分木サイズを集計する。
        nodes = [root]
        for v in nodes:
            for u in g[v]:
                if u != parent[v]:
                    parent[u] = v
                    depth[u] = depth[v] + 1
                    nodes.append(u)

        heavy = [-1] * n
        for v in reversed(nodes):
            p = parent[v]
            if p == -1:
                continue
            size[p] += size[v]
            if heavy[p] == -1 or size[v] > size[heavy[p]]:
                heavy[p] = v

        # 最大の子へ優先して潜る DFS。後回しにした子からは別の列を始める。
        stack = [root]
        while stack:
            h = stack.pop()
            v = h
            while v != -1:
                head[v] = h
                pos[v] = len(order)
                order.append(v)
                for u in g[v]:
                    if u != parent[v] and u != heavy[v]:
                        stack.append(u)
                v = heavy[v]

    def lca(self, u, v):
        """u と v の最深共通祖先を返す。"""
        head, depth = self.head, self.depth
        while head[u] != head[v]:
            if depth[head[u]] < depth[head[v]]:
                u, v = v, u
            u = self.parent[head[u]]
        return u if depth[u] < depth[v] else v

    def subtree(self, v):
        """v 自身を含む部分木を 1 区間で返す。"""
        l = self.pos[v]
        return l, l + self.size[v]

    def path(self, u, v, edge=False):
        """両端を含むパスを重複のない区間に分けて yield する。

        区間の順序は保証しない。和・最大値など、順序が影響しない演算向け。
        edge=True では各辺の値を深い側の頂点に置き、LCA の位置を除く。
        """
        head, depth, pos = self.head, self.depth, self.pos
        while head[u] != head[v]:
            if depth[head[u]] < depth[head[v]]:
                u, v = v, u
            # 深い側の列の先頭までを取り、その親へ移る。
            yield pos[head[u]], pos[u] + 1
            u = self.parent[head[u]]

        # 同じ列に入ったら浅い方が LCA。
        if depth[u] > depth[v]:
            u, v = v, u
        l, r = pos[u] + int(edge), pos[v] + 1
        if l < r:
            yield l, r


# 使用例 1  Library Checker - Lowest Common Ancestor
# https://judge.yosupo.jp/problem/lca
def solve_lca():
    from sys import stdin
    input = stdin.buffer.readline

    N, Q = map(int, input().split())
    g = [[] for _ in range(N)]
    for v, p in enumerate(map(int, input().split()), 1):
        g[p].append(v)  # 根から子への有向辺だけでもよい

    hld = HLD(g)
    for _ in range(Q):
        u, v = map(int, input().split())
        print(hld.lca(u, v))


# 使用例 2, 3 で共通の一次元 BIT。外側の添字は 0 始まり。
class BIT:
    def __init__(self, values):
        self.data = [0] + values
        for i in range(1, len(self.data)):
            j = i + (i & -i)
            if j < len(self.data):
                self.data[j] += self.data[i]

    def add(self, i, x):
        assert 0 <= i < len(self.data) - 1
        i += 1
        while i < len(self.data):
            self.data[i] += x
            i += i & -i

    def prefix_sum(self, r):
        total = 0
        while r > 0:
            total += self.data[r]
            r -= r & -r
        return total

    def sum(self, l, r):
        return self.prefix_sum(r) - self.prefix_sum(l)


# 使用例 2  Library Checker - Vertex Add Subtree Sum
# https://judge.yosupo.jp/problem/vertex_add_subtree_sum
def solve_vertex_add_subtree_sum():
    from sys import stdin
    input = stdin.buffer.readline

    N, Q = map(int, input().split())
    A = list(map(int, input().split()))
    g = [[] for _ in range(N)]
    for v, p in enumerate(map(int, input().split()), 1):
        g[p].append(v)

    hld = HLD(g)
    # 配列の i 番目には、頂点 order[i] の値を置く。
    bit = BIT([A[v] for v in hld.order])
    for _ in range(Q):
        t, v, *args = map(int, input().split())
        if t == 0:
            bit.add(hld.pos[v], args[0])
        else:
            l, r = hld.subtree(v)
            print(bit.sum(l, r))


# 使用例 3  Library Checker - Vertex Add Path Sum
# https://judge.yosupo.jp/problem/vertex_add_path_sum
def solve_vertex_add_path_sum():
    from sys import stdin
    input = stdin.buffer.readline

    N, Q = map(int, input().split())
    A = list(map(int, input().split()))
    g = [[] for _ in range(N)]
    for _ in range(N - 1):
        u, v = map(int, input().split())
        g[u].append(v)
        g[v].append(u)

    hld = HLD(g)
    bit = BIT([A[v] for v in hld.order])
    for _ in range(Q):
        t, u, x = map(int, input().split())
        if t == 0:
            bit.add(hld.pos[u], x)
        else:
            v = x
            # 部分木と違い、パスは複数の区間に分かれるので足し合わせる。
            ans = 0
            for l, r in hld.path(u, v):
                ans += bit.sum(l, r)
            print(ans)


if __name__ == "__main__":
    # 解く問題に合わせて、呼び出す関数を 1 つ選ぶ。
    # solve_lca()
    # solve_vertex_add_subtree_sum()
    solve_vertex_add_path_sum()
