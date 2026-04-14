import sys


def solve_case(n, k, edges):
    graph = [[] for _ in range(n + 1)]
    for u, v in edges:
        graph[u].append(v)
        graph[v].append(u)

    parent = [0] * (n + 1)
    order = []
    stack = [1]
    parent[1] = -1

    while stack:
        v = stack.pop()
        order.append(v)
        for to in graph[v]:
            if to == parent[v]:
                continue
            parent[to] = v
            stack.append(to)

    subtree = [1] * (n + 1)
    for v in reversed(order):
        for to in graph[v]:
            if to == parent[v]:
                continue
            subtree[v] += subtree[to]

    threshold = n - k
    total_answer = 0

    for v in range(1, n + 1):
        valid_roots_for_v = 1

        for to in graph[v]:
            if to == parent[v]:
                component_size = n - subtree[v]
            else:
                component_size = subtree[to]

            if component_size <= threshold:
                valid_roots_for_v += component_size

        total_answer += valid_roots_for_v

    return total_answer


def solve():
    data = sys.stdin.read().replace("\x1a", "").split()
    if not data:
        return

    t = int(data[0])
    idx = 1
    answers = []

    for _ in range(t):
        n = int(data[idx])
        k = int(data[idx + 1])
        idx += 2

        edges = []
        for _ in range(n - 1):
            u = int(data[idx])
            v = int(data[idx + 1])
            idx += 2
            edges.append((u, v))

        answers.append(str(solve_case(n, k, edges)))

    sys.stdout.write("\n".join(answers))


if __name__ == "__main__":
    solve()