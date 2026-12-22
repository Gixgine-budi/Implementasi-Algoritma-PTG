import numpy as np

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


def check_connected(graph: np.ndarray, ignore_isolated: bool = True) -> bool:
    if graph.shape[0] != graph.shape[1]:
        return False

    n = graph.shape[0]
    if n == 0:
        return True

    ignored_vertices = []
    if ignore_isolated:
        for i in range(n):
            if np.sum(graph[i]) == 0 and np.sum(graph[:, i]) == 0:
                ignored_vertices.append(i)

    start = None
    for i in range(n):
        if i not in ignored_vertices:
            start = i
            break
    if start is None:
        return True

    # use DFS, starting at the first non-ignored vertex
    visited = np.zeros(n)
    stack = [start]
    visited[start] = 1
    while stack:
        current = stack.pop()
        for i in range(n):
            if ignore_isolated and i in ignored_vertices:
                continue
            if graph[current, i] != 0 and visited[i] == 0:
                visited[i] = 1
                stack.append(i)

    for i in range(n):
        if i in ignored_vertices:
            continue
        if visited[i] == 0:
            return False
    return True


def check_weakly_connected(graph: np.ndarray, ignore_isolated: bool = True) -> bool:
    new_graph = graph.copy()
    if new_graph.shape[0] != new_graph.shape[1]:
        return False

    for i in range(new_graph.shape[0]):
        for j in range(new_graph.shape[1]):
            if new_graph[i, j] != 0:
                new_graph[j, i] = 1
    
    return check_connected(new_graph, ignore_isolated)


def check_strongly_connected(graph: np.ndarray, ignore_isolated: bool = True) -> bool:
    if graph.shape[0] != graph.shape[1]:
        return False

    n = graph.shape[0]
    if n == 0:
        return True

    ignored_vertices = []
    if ignore_isolated:
        for i in range(n):
            if np.sum(graph[i]) == 0 and np.sum(graph[:, i]) == 0:
                ignored_vertices.append(i)

    start = None
    for i in range(n):
        if i not in ignored_vertices:
            start = i
            break
    if start is None:
        return True

    # use DFS, starting at the first non-ignored vertex
    forward_visited = np.zeros(n)
    stack = [start]
    forward_visited[start] = 1
    
    # forward from the start vertex
    while stack:
        current = stack.pop()
        for i in range(n):
            if graph[current, i] != 0 and forward_visited[i] == 0:
                forward_visited[i] = 1
                stack.append(i)
    
    # backward from the start vertex
    backward_visited = np.zeros(n)
    stack = [start]
    backward_visited[start] = 1
    while stack:
        current = stack.pop()
        for i in range(n):
            if graph[i, current] != 0 and backward_visited[i] == 0:
                backward_visited[i] = 1
                stack.append(i)
    
    strongly_connected = True
    for i in range(n):
        if ignore_isolated and i in ignored_vertices:
            continue
        if forward_visited[i] == 0 or backward_visited[i] == 0:
            strongly_connected = False
            break
    
    return strongly_connected


def is_tree(graph: np.ndarray) -> bool:
    if not check_connected(graph, False):
        return False
    if check_loop(graph):
        return False
    
    edges = 0
    for i in range(graph.shape[0]):
        for j in range(graph.shape[1]):
            if graph[i, j] > 1:
                return False
            if graph[i, j] != 0 and i != j:
                edges += 1

    return edges == 2 * (graph.shape[0] - 1)

if __name__ == "__main__":
    # directed or undirected
    while True:
        directed = input("Is the graph directed? (y/n): ")
        if directed == "":
            continue
        else:
            directed = directed.lower()
        if directed == "y":
            directed = True
        elif directed == "n":
            directed = False
        else:
            print("Invalid input. Please enter valid input.")
            print("Please try again.")
            continue
        break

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
        
        print("Enter the adjacency matrix of the graph:")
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

        break

    adjacency_list = to_adjacency_list(adj_matrix)

    strongly_connected = None
    weakly_connected = None
    connected = None

    if directed:
        strongly_connected = check_strongly_connected(adj_matrix, False)
        weakly_connected = check_weakly_connected(adj_matrix, False)

        if strongly_connected:
            print("The graph is strongly connected.")
        else:
            print("The graph is not strongly connected.")

        if weakly_connected:
            print("The graph is weakly connected.")
        else:
            print("The graph is not weakly connected.")
    else:
        connected = check_connected(adj_matrix, False)

        if connected:
            print("The graph is connected.")
        else:
            print("The graph is not connected.")

        if is_tree(adj_matrix):
            print("The graph is a tree.")
        else:
            print("The graph is not a tree.")