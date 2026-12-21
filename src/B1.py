import numpy as np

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


def welsh_powell_ordering(graph: np.ndarray) -> list[int]:
    ordering = []
    for i in range(graph.shape[0]):
        ordering.append((i, np.sum(graph[i])))
    ordering.sort(key=lambda x: x[1], reverse=True)
    return [x[0] for x in ordering]


def random_ordering(graph: np.ndarray) -> list[int]:
    ordering = list(range(graph.shape[0]))
    np.random.shuffle(ordering)
    return ordering


def smallest_last_ordering(graph: np.ndarray) -> list[int]:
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
    return ordering


def greedy_coloring(graph: np.ndarray, ordering: list[int]) -> np.ndarray:
    colors = np.full(graph.shape[0], -1)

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
    colors     = np.full(graph.shape[0], -1)
    saturation = np.zeros(graph.shape[0])
    degree     = np.zeros(graph.shape[0])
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
        curr_graph = np.empty((num_vertices, num_vertices))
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

            curr_graph[i] = row
            
        if reset:
            continue

        if not directed and not check_symmetric(curr_graph):
            print("Invalid input. The graph is not symmetric.")
            print("Please try again.")
            continue

        if check_loop(curr_graph):
            print("Invalid input. The graph contains a loop.")
            print("Please try again.")
            continue

        break

    coloring = dsatur_coloring(curr_graph)
    print("DSATUR Coloring:", coloring)

    ordering = welsh_powell_ordering(curr_graph)
    coloring = greedy_coloring(curr_graph, ordering)
    print("Welsh-Powell Coloring:", coloring)

    ordering = smallest_last_ordering(curr_graph)
    coloring = greedy_coloring(curr_graph, ordering)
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
    color_counts = np.zeros(iterations)
    for i in range(iterations):
        ordering = random_ordering(curr_graph)
        coloring = greedy_coloring(curr_graph, ordering)
        color_counts[i] = np.max(coloring) + 1
        print(f"Random Coloring #{i+1}: {coloring}, Number of Colors: {color_counts[i]}")

    print("\nBest Result:", np.min(color_counts), "with", np.argmin(color_counts) + 1, "random orderings")