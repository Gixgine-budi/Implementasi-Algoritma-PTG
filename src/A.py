import numpy as np
from collections import deque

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


def validasi_matriks(A):
    """Memastikan A adalah matriks ketetanggaan graf tak berarah."""
    n = len(A)
    if n == 0:
        raise ValueError("Matriks kosong: graf minimal memiliki 1 simpul.")
    if any(len(baris) != n for baris in A):
        raise ValueError("Matriks ketetanggaan harus persegi (n x n).")
    for i in range(n):
        for j in range(n):
            if int(A[i][j]) != A[i][j] or A[i][j] < 0:
                raise ValueError("Elemen matriks harus bilangan bulat >= 0.")
            if A[i][j] != A[j][i]:
                raise ValueError("Matriks harus simetris (graf tak berarah).")
    return n

def bfs(A, awal=0):
    """Mengembalikan daftar simpul yang terjangkau."""
    n = len(A)
    dikunjungi = [False] * n
    dikunjungi[awal] = True
    antrean = deque([awal])
    urutan = []

    while antrean:
        u = antrean.popleft()
        urutan.append(u)
        for v in range(n):
            if A[u][v] > 0 and not dikunjungi[v]:
                dikunjungi[v] = True
                antrean.append(v)
    return urutan

def graf_terhubung(A):
    """ALGORITMA 1: True jika graf terhubung."""
    n = validasi_matriks(A)
    return len(bfs(A)) == n

def jumlah_sisi(A):
    """Menghitung sisi dari segitiga atas matriks, termasuk diagonal (loop)."""
    n = len(A)
    return sum(A[i][j] for i in range(n) for j in range(i, n))

def graf_pohon(A):
    """ALGORITMA 2: True jika graf terhubung dan memiliki tepat v - 1 sisi."""
    if not graf_terhubung(A):          # memakai Algoritma 1
        return False
    return jumlah_sisi(A) == len(A) - 1


def check_eulerian_directed(graph: np.ndarray, ignore_isolated: bool = True) -> bool:
    eulerian = True
    num_vertices = graph.shape[0]

    if graph.shape[0] != graph.shape[1]:
        return False

    # determine if indegree and outdegree are equal for all vertices
    for i in range(num_vertices):
        indegree  = 0
        outdegree = 0

        for j in range(num_vertices):
            outdegree += graph[i, j]
            indegree  += graph[j, i]

        if indegree != outdegree:
            eulerian = False
            break
    
    # determine if the graph is weakly connected
    strongly_connected = check_weakly_connected(graph, ignore_isolated)
    if not strongly_connected:
        eulerian = False
    
    return eulerian


def check_eulerian_undirected(graph: np.ndarray, ignore_isolated: bool = True) -> bool:
    eulerian = True
    num_vertices = graph.shape[0]

    if graph.shape[0] != graph.shape[1]:
        return False

    # determine if the graph is connected
    connected = check_connected(graph, ignore_isolated)
    if not connected:
        eulerian = False
    
    # determine if all vertices have even degree
    for i in range(num_vertices):
        degree = 0
        for j in range(num_vertices):
            if i == j:
                continue
            degree += graph[i, j]
        if degree % 2 != 0:
            eulerian = False
            break
    
    return eulerian


def heirholzer_directed(graph: np.ndarray, ignore_isolated: bool = True) -> np.ndarray:
    if not check_eulerian_directed(graph, ignore_isolated):
        return None

    ignored_vertices = []
    if ignore_isolated:
        for i in range(graph.shape[0]):
            if np.sum(graph[i]) == 0 and np.sum(graph[:, i]) == 0:
                ignored_vertices.append(i)


    new_graph = graph.copy()

    start = None
    for i in range(new_graph.shape[0]):
        if i not in ignored_vertices:
            start = i
            break
    if start is None:
        return None

    cur_path = [start]
    circuit = []

    while cur_path:
        stuck = True
        current = cur_path[-1]

        for i in range(new_graph.shape[0]):
            if new_graph[current, i] != 0:
                cur_path.append(i)
                new_graph[current, i] -= 1
                stuck = False
                break
        
        if stuck and len(cur_path) >= 1:
            circuit.append(cur_path.pop())
        elif stuck and len(cur_path) == 0:
            break

    circuit.reverse()

    return np.array(circuit, dtype=int)


def heirholzer_undirected(graph: np.ndarray, ignore_isolated: bool = True) -> np.ndarray:
    if not check_eulerian_undirected(graph, ignore_isolated):
        return None

    ignored_vertices = []
    if ignore_isolated:
        for i in range(graph.shape[0]):
            if np.sum(graph[i]) == 0 and np.sum(graph[:, i]) == 0:
                ignored_vertices.append(i)


    new_graph = graph.copy()

    start = None
    for i in range(new_graph.shape[0]):
        if i not in ignored_vertices:
            start = i
            break
    if start is None:
        return None

    cur_path = [start]
    circuit = []

    while cur_path:
        stuck = True
        current = cur_path[-1]

        for i in range(new_graph.shape[0]):
            if new_graph[current, i] != 0:
                cur_path.append(i)
                new_graph[current, i] -= 1
                if current != i:
                    new_graph[i, current] -= 1
                stuck = False
                break

        if stuck and len(cur_path) >= 1:
            circuit.append(cur_path.pop())
        elif stuck and len(cur_path) == 0:
            break
    
    circuit.reverse()

    return np.array(circuit, dtype=int)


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
        
        print("Enter the adjacency matrix:")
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
            print("Invalid input. Please enter valid input.")
            print("Please try again.")
            continue

        break

    adj_list = to_adjacency_list(adj_matrix)

    # check if the graph is connected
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

        adj_list_matrix = adj_matrix.astype(int).tolist()
        if graf_terhubung(adj_list_matrix):
            print("A1: The graph is connected.")
        else:
            print("A1: The graph is not connected.")
        if graf_pohon(adj_list_matrix):
            print("A1: The graph is a tree.")
        else:
            print("A1: The graph is not a tree.")

    # check if the graph is eulerian
    if directed:
        eulerian = check_eulerian_directed(adj_matrix, True)
        path = heirholzer_directed(adj_matrix, True)
    else:
        eulerian = check_eulerian_undirected(adj_matrix, True)
        path = heirholzer_undirected(adj_matrix, True)

    if eulerian:
        print("The graph is a Eulerian graph.")
    else:
        print("The graph is not a Eulerian graph.")

    if eulerian and path is not None:
        print("A Eulerian circuit is:")
        print(path)
    else:
        print("No Eulerian circuit found.")