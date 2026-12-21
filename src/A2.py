import numpy as np

def check_symmetric(graph: np.ndarray) -> bool:
    if graph.shape[0] != graph.shape[1]:
        return False

    for i in range(graph.shape[0]):
        for j in range(graph.shape[1]):
            if graph[i, j] != graph[j, i]:
                return False
    return True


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
    
    # determine if the graph is strongly connected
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

        print("debug: cur_path: ", cur_path)
        
        if stuck and len(cur_path) >= 1:
            circuit.append(cur_path.pop())
        elif stuck and len(cur_path) == 0:
            break
    
    print("debug: circuit: ", circuit)
    circuit.reverse()

    return circuit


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

        print("debug: cur_path: ", cur_path)
        
        if stuck and len(cur_path) >= 1:
            circuit.append(cur_path.pop())
        elif stuck and len(cur_path) == 0:
            break
    
    print("debug: circuit: ", circuit)
    circuit.reverse()

    return circuit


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
            print("Invalid input. Please enter valid input.")
            print("Please try again.")
            continue

        break

    # check if the graph is eulerian
    if directed:
        eulerian = check_eulerian_directed(curr_graph, True)
        path = heirholzer_directed(curr_graph, True)
    else:
        eulerian = check_eulerian_undirected(curr_graph, True)
        path = heirholzer_undirected(curr_graph, True)

    if eulerian:
        print("The graph is a Eulerian graph.")
    else:
        print("The graph is not a Eulerian graph.")

    if eulerian and path is not None:
        print("A Eulerian circuit is:")
        print(path)
    else:
        print("No Eulerian circuit found.")
