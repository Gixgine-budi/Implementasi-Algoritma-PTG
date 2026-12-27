"number of faces in a planar graph"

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


if __name__ == "__main__":
    "main"
    order = int(input("Masukkan orde graf: "))
    g = Graph(order)
    adj = []
    for i in range(order):
        v = []
        for j in range(order):
            v.append(0)
        adj.append(v)


    checked = []
    epsilon = 0
    for i in range(order):
        for n in range(order):
            if ({i, n} not in checked):
                checked.append({i,n})
                e = int(input(f"Masukkan jumlah sisi yang menghubungkan titik {i+1} dan {n+1}: "))
                epsilon += e
                if (i == n and e > 0):
                    adj[i][n] = e + 1
                else:
                    adj[i][n] = e
                    adj[n][i] = e

    g.Adj_matrix(adj)

    print("\nBanyaknya titik ada", order)
    print("Banyaknya sisi ada", epsilon)
    print("Matriks ketetanggaan:", g.adj_matrix)
    print("Banyaknya muka ada", phi(g))
    print(f"{order} - {epsilon} + {phi(g)} = {order - epsilon + phi(g)}")
    if (order - epsilon + phi(g) == 2):
        print("Euler terpenuhi")
    else:
        print("Euler tidak terpenuhi")
