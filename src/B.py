import numpy as np
import heapq

def to_adjacency_list(graph: np.ndarray) -> list[list[int]]:
    """
    Convert the adjacency matrix to an adjacency list.
    
    Args:
        graph: The adjacency matrix of the graph.
    
    Returns:
        The adjacency list of the graph.

    Note:
        The adjacency list eliminates self-loops and multiple edges.
    """
    adj = []
    n = graph.shape[0]
    for i in range(n):
        adj.append([j for j in range(n) if graph[i, j] != 0 and i != j])
    return adj


def check_symmetric(graph: np.ndarray) -> bool:
    if graph.shape[0] != graph.shape[1]:
        return False

    for i in range(graph.shape[0]):
        for j in range(graph.shape[1]):
            if graph[i, j] != graph[j, i]:
                return False
    return True


def check_loop(graph: np.ndarray) -> bool:
    for i in range(graph.shape[0]):
        if graph[i, i] != 0:
            return True
    return False


def get_neighbors(graph: np.ndarray, vertex: int) -> list[int]:
    neighbors = []
    for i in range(graph.shape[0]):
        if graph[vertex, i] != 0:
            neighbors.append(i)
    return neighbors


def welsh_powell_ordering(graph: np.ndarray) -> np.ndarray:
    ordering = []
    for i in range(graph.shape[0]):
        ordering.append((i, np.sum(graph[i])))
    ordering.sort(key=lambda x: x[1], reverse=True)
    return np.array([x[0] for x in ordering], dtype=int)


def random_ordering(graph: np.ndarray) -> np.ndarray:
    ordering = np.arange(graph.shape[0], dtype=int)
    np.random.shuffle(ordering)
    return ordering


def smallest_last_ordering(graph: np.ndarray) -> np.ndarray:
    new_graph = graph.copy()
    ordering = []
    alive = np.ones(graph.shape[0])
    
    for _ in range(graph.shape[0]):
        best = None
        best_degree = None
        for v in range(graph.shape[0]):
            if not alive[v]:
                continue
            degree = int(np.sum(new_graph[v]))
            if best is None or degree < best_degree:
                best = v
                best_degree = degree
        ordering.append(best)
        alive[best] = 0
        new_graph[best, :] = 0
        new_graph[:, best] = 0
    
    ordering.reverse()
    return np.array(ordering, dtype=int)


def greedy_coloring(graph: np.ndarray, ordering: np.ndarray) -> np.ndarray:
    colors = np.full(graph.shape[0], -1, dtype=int)

    for i in ordering:
        neighbors = get_neighbors(graph, i)
        used_colors = set()
        for neighbor in neighbors:
            if colors[neighbor] != -1:
                used_colors.add(colors[neighbor])
        for color in range(graph.shape[0]):
            if color not in used_colors:
                colors[i] = color
                break

    return colors


def _update_saturation_degree(graph: np.ndarray, neighbors_of: int, colors: np.ndarray, saturation: np.ndarray) -> None:
    neighbors = get_neighbors(graph, neighbors_of)

    for neighbor in neighbors:
        my_neighbors = get_neighbors(graph, neighbor)
        used_colors = set()
        for my_neighbor in my_neighbors:
            if colors[my_neighbor] != -1:
                used_colors.add(colors[my_neighbor])
        saturation[neighbor] = len(used_colors)


def dsatur_coloring(graph: np.ndarray) -> np.ndarray:
    colors     = np.full(graph.shape[0], -1, dtype=int)
    saturation = np.zeros(graph.shape[0], dtype=int)
    degree     = np.zeros(graph.shape[0], dtype=int)
    for i in range(graph.shape[0]):
        degree[i] = int(np.sum(graph[i]))
    
    for _ in range(graph.shape[0]):
        best_vertex = None
        for i in range(graph.shape[0]):
            if colors[i] != -1:
                continue
            if best_vertex is None or (saturation[i] > saturation[best_vertex] or (saturation[i] == saturation[best_vertex] and degree[i] > degree[best_vertex])):
                best_vertex = i

        neighbors = get_neighbors(graph, best_vertex)
        used_colors = set()
        for neighbor in neighbors:
            if colors[neighbor] != -1:
                used_colors.add(colors[neighbor])
        for color in range(graph.shape[0]):
            if color not in used_colors:
                colors[best_vertex] = color
                break
        _update_saturation_degree(graph, best_vertex, colors, saturation)
    
    return colors

def _pop_best_vertex(heap: list[tuple[int, int, int]], colors: np.ndarray, saturation: np.ndarray, degree: np.ndarray) -> int:
    while heap:
        neg_sat, neg_deg, best_vertex = heapq.heappop(heap)
        if colors[best_vertex] != -1:
            continue
        if -neg_sat != saturation[best_vertex] or -neg_deg != degree[best_vertex]:
            continue
        return best_vertex
    return None


def dsatur_coloring_fast(graph: np.ndarray) -> np.ndarray:
    n = graph.shape[0]
    adj = to_adjacency_list(graph)

    degree      = np.array([len(adj[v]) for v in range(n)])
    saturation  = np.zeros(n, dtype=int)
    colors      = np.full(n, -1, dtype=int)
    seen_colors = np.full(n, set())
    colored     = np.zeros(n, dtype=bool)

    heap = []
    for v in range(n):
        heapq.heappush(heap, (-saturation[v], -degree[v], v))

    for _ in range(n):
        v = _pop_best_vertex(heap, colors, saturation, degree)

        used = set()
        for u in adj[v]:
            if colors[u] != -1:
                used.add(colors[u])

        color = 0
        while color in used:
            color += 1
        colors[v] = color

        colored[v] = True
        for u in adj[v]:
            if colored[u]:
                continue
            if color not in seen_colors[u]:
                seen_colors[u].add(color)
                saturation[u] += 1
                heapq.heappush(heap, (-saturation[u], -degree[u], u))

    return colors


class Graph:
    def __init__(self, order):
        self.order = order
        self.adj_matrix = []

    def Adj_matrix(self, matrix):
        self.adj_matrix = matrix



def phi(G=Graph):
    n_face = 1
    edges = []
    group = [0]
    
    i = 0
    while (i < G.order):
        if i >= len(group):
            for v in range(G.order):
                if v not in group:
                    group.append(v)
                    break
            else:
                break
            continue
        vertex = group[i]
        for n, edge in enumerate(G.adj_matrix[vertex]):
            if (edge > 0 and n != vertex):
                if ({vertex, n} not in edges):
                    edges.append({vertex, n})
                    if (n in group):
                        n_face += 1
                        
                    if (edge > 1):
                        
                        n_face += edge - 1
                if (n not in group):    
                    group.append(n)
            if (n == vertex and edge > 0):
                
                n_face += edge - 1
        i += 1
    
    return (n_face)


def count_edges(graph: np.ndarray) -> int:
    n = graph.shape[0]
    edges = 0
    for i in range(n):
        for j in range(i, n):
            edges += int(graph[i, j])
    return edges


def count_faces(graph: np.ndarray) -> int:
    adj = graph.astype(int).tolist()
    for i in range(len(adj)):
        if adj[i][i] > 0:
            adj[i][i] += 1
    g = Graph(len(adj))
    g.Adj_matrix(adj)
    return phi(g)


if __name__ == "__main__":
    directed = False
    # initialize adjacency matrix
    while True:
        num_vertices = input("Enter the number of vertices: ")

        # input validation
        try:
            num_vertices = int(num_vertices)
        except ValueError:
            print("Invalid input. Please enter valid integers.")
            print("Please try again.")
            continue
        
        print("Enter the adjacency matrix of undirected graph:")
        adj_matrix = np.empty((num_vertices, num_vertices))
        # ingest input
        reset = False
        for i in range(num_vertices):
            try:
                row = list(map(int, input().split()))
            except ValueError:
                print("Invalid input. Please enter valid integers.")
                print("Please try again.")
                reset = True
                break

            if len(row) != num_vertices:
                print("Invalid number of vertices. Please enter valid input.")
                print("Please try again.")
                reset = True
                break

            adj_matrix[i] = row
            
        if reset:
            continue

        if not directed and not check_symmetric(adj_matrix):
            print("Invalid input. The graph is not symmetric.")
            print("Please try again.")
            continue

        if check_loop(adj_matrix):
            print("Invalid input. The graph contains a loop.")
            print("Please try again.")
            continue

        break

    adjacency_list = to_adjacency_list(adj_matrix)

    coloring = dsatur_coloring_fast(adj_matrix)
    print("DSATUR Coloring:", coloring)

    ordering = welsh_powell_ordering(adj_matrix)
    coloring = greedy_coloring(adj_matrix, ordering)
    print("Welsh-Powell Coloring:", coloring)

    ordering = smallest_last_ordering(adj_matrix)
    coloring = greedy_coloring(adj_matrix, ordering)
    print("Smallest Last Coloring:", coloring)

    while True:
        iterations = input("Enter the number of iterations: ")
        try:
            iterations = int(iterations)
        except ValueError:
            print("Invalid input. Please enter valid integers.")
            print("Please try again.")
            continue
        break

    print(20*"=", f"{iterations} Random Orderings", 20*"=")
    color_counts = np.zeros(iterations, dtype=int)
    best_coloring = None
    for i in range(iterations):
        ordering = random_ordering(adj_matrix)
        coloring = greedy_coloring(adj_matrix, ordering)
        color_counts[i] = np.max(coloring) + 1
        print(f"Random Coloring #{i+1}: {coloring}, Number of Colors: {color_counts[i]}")
        if best_coloring is None or color_counts[i] < np.max(best_coloring) + 1:
            best_coloring = coloring

    print("\nBest Result:", np.min(color_counts), "with", np.argmin(color_counts) + 1, "random orderings")
    print("Best Coloring:", best_coloring)

    faces = count_faces(adj_matrix)
    edges = count_edges(adj_matrix)
    vertices = adj_matrix.shape[0]
    print("Banyaknya muka ada", faces)
    print(f"{vertices} - {edges} + {faces} = {vertices - edges + faces}")
    if vertices - edges + faces == 2:
        print("Euler terpenuhi")
    else:
        print("Euler tidak terpenuhi")