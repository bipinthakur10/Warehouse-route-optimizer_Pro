"""
Comprehensive Graph Implementation with Multiple Algorithms
Includes: BFS, DFS, Dijkstra, Prim, Kruskal, and Floyd-Warshall
"""

from collections import deque, defaultdict
import heapq


class Graph:
    """A graph class supporting various graph algorithms."""
    
    def __init__(self, vertices):
        """Initialize graph with given number of vertices."""
        self.vertices = vertices
        self.adj_list = defaultdict(list)  # Adjacency list
        self.edges = []  # List of edges (for Kruskal's)
        
    def add_edge(self, u, v, weight=1, directed=False):
        """Add an edge to the graph."""
        self.adj_list[u].append((v, weight))
        if not directed:
            self.adj_list[v].append((u, weight))
        self.edges.append((u, v, weight))
    
    def bfs(self, start):
        """Breadth-First Search traversal."""
        visited = set()
        queue = deque([start])
        visited.add(start)
        result = []
        
        while queue:
            vertex = queue.popleft()
            result.append(vertex)
            
            for neighbor, _ in self.adj_list[vertex]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        
        return result
    
    def dfs(self, start):
        """Depth-First Search traversal."""
        visited = set()
        result = []
        
        def dfs_util(vertex):
            visited.add(vertex)
            result.append(vertex)
            for neighbor, _ in self.adj_list[vertex]:
                if neighbor not in visited:
                    dfs_util(neighbor)
        
        dfs_util(start)
        return result
    
    def dijkstra(self, start):
        """Dijkstra's shortest path algorithm."""
        distances = {v: float('inf') for v in range(self.vertices)}
        distances[start] = 0
        previous = {v: None for v in range(self.vertices)}
        pq = [(0, start)]
        visited = set()
        
        while pq:
            current_dist, current_vertex = heapq.heappop(pq)
            
            if current_vertex in visited:
                continue
            
            visited.add(current_vertex)
            
            for neighbor, weight in self.adj_list[current_vertex]:
                if neighbor not in visited:
                    new_dist = current_dist + weight
                    if new_dist < distances[neighbor]:
                        distances[neighbor] = new_dist
                        previous[neighbor] = current_vertex
                        heapq.heappush(pq, (new_dist, neighbor))
        
        return distances, previous
    
    def get_path(self, previous, start, end):
        """Reconstruct path from previous array."""
        path = []
        current = end
        while current is not None:
            path.append(current)
            current = previous[current]
        path.reverse()
        if path[0] == start:
            return path
        return []
    
    def prim(self, start=0):
        """Prim's Minimum Spanning Tree algorithm."""
        mst = []
        visited = set()
        min_heap = [(0, start, -1)]  # (weight, vertex, parent)
        total_weight = 0
        
        while min_heap and len(visited) < self.vertices:
            weight, vertex, parent = heapq.heappop(min_heap)
            
            if vertex in visited:
                continue
            
            visited.add(vertex)
            if parent != -1:
                mst.append((parent, vertex, weight))
                total_weight += weight
            
            for neighbor, edge_weight in self.adj_list[vertex]:
                if neighbor not in visited:
                    heapq.heappush(min_heap, (edge_weight, neighbor, vertex))
        
        return mst, total_weight
    
    def kruskal(self):
        """Kruskal's Minimum Spanning Tree algorithm."""
        # Sort edges by weight
        sorted_edges = sorted(self.edges, key=lambda x: x[2])
        
        # Union-Find data structure
        parent = list(range(self.vertices))
        rank = [0] * self.vertices
        
        def find(x):
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]
        
        def union(x, y):
            px, py = find(x), find(y)
            if px == py:
                return False
            if rank[px] < rank[py]:
                px, py = py, px
            parent[py] = px
            if rank[px] == rank[py]:
                rank[px] += 1
            return True
        
        mst = []
        total_weight = 0
        edges_count = 0
        
        for u, v, weight in sorted_edges:
            if union(u, v):
                mst.append((u, v, weight))
                total_weight += weight
                edges_count += 1
                if edges_count == self.vertices - 1:
                    break
        
        return mst, total_weight
    
    def floyd_warshall(self):
        """Floyd-Warshall all-pairs shortest path algorithm."""
        # Initialize distance matrix
        dist = [[float('inf')] * self.vertices for _ in range(self.vertices)]
        next_vertex = [[None] * self.vertices for _ in range(self.vertices)]
        
        # Distance to self is 0
        for i in range(self.vertices):
            dist[i][i] = 0
            next_vertex[i][i] = i
        
        # Initialize with direct edges
        for u in self.adj_list:
            for v, weight in self.adj_list[u]:
                dist[u][v] = weight
                next_vertex[u][v] = v
        
        # Floyd-Warshall algorithm
        for k in range(self.vertices):
            for i in range(self.vertices):
                for j in range(self.vertices):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
                        next_vertex[i][j] = next_vertex[i][k]
        
        return dist, next_vertex
    
    def get_fw_path(self, next_vertex, start, end):
        """Reconstruct path from Floyd-Warshall next_vertex matrix."""
        if next_vertex[start][end] is None:
            return []
        path = [start]
        while start != end:
            start = next_vertex[start][end]
            path.append(start)
        return path


def demonstrate_algorithms():
    """Demonstrate all graph algorithms with examples."""
    
    print("=" * 70)
    print("GRAPH ALGORITHMS DEMONSTRATION")
    print("=" * 70)
    
    # Create a sample graph
    g = Graph(6)
    
    # Add edges (undirected graph)
    g.add_edge(0, 1, 4, directed=False)
    g.add_edge(0, 2, 4, directed=False)
    g.add_edge(1, 2, 2, directed=False)
    g.add_edge(1, 3, 5, directed=False)
    g.add_edge(2, 3, 8, directed=False)
    g.add_edge(2, 4, 10, directed=False)
    g.add_edge(3, 4, 2, directed=False)
    g.add_edge(3, 5, 6, directed=False)
    g.add_edge(4, 5, 3, directed=False)
    
    print("\nGraph Structure:")
    print("Vertices: 0-5")
    print("Edges: (0,1,4), (0,2,4), (1,2,2), (1,3,5), (2,3,8),")
    print("       (2,4,10), (3,4,2), (3,5,6), (4,5,3)")
    
    # BFS
    print("\n" + "=" * 70)
    print("1. BREADTH-FIRST SEARCH (BFS)")
    print("=" * 70)
    bfs_result = g.bfs(0)
    print(f"BFS starting from vertex 0: {bfs_result}")
    
    # DFS
    print("\n" + "=" * 70)
    print("2. DEPTH-FIRST SEARCH (DFS)")
    print("=" * 70)
    dfs_result = g.dfs(0)
    print(f"DFS starting from vertex 0: {dfs_result}")
    
    # Dijkstra
    print("\n" + "=" * 70)
    print("3. DIJKSTRA'S SHORTEST PATH ALGORITHM")
    print("=" * 70)
    distances, previous = g.dijkstra(0)
    print(f"Shortest distances from vertex 0:")
    for vertex in range(g.vertices):
        path = g.get_path(previous, 0, vertex)
        print(f"  To vertex {vertex}: Distance = {distances[vertex]}, Path = {path}")
    
    # Prim's MST
    print("\n" + "=" * 70)
    print("4. PRIM'S MINIMUM SPANNING TREE")
    print("=" * 70)
    prim_mst, prim_weight = g.prim(0)
    print(f"MST Edges: {prim_mst}")
    print(f"Total MST Weight: {prim_weight}")
    
    # Kruskal's MST
    print("\n" + "=" * 70)
    print("5. KRUSKAL'S MINIMUM SPANNING TREE")
    print("=" * 70)
    kruskal_mst, kruskal_weight = g.kruskal()
    print(f"MST Edges: {kruskal_mst}")
    print(f"Total MST Weight: {kruskal_weight}")
    
    # Floyd-Warshall
    print("\n" + "=" * 70)
    print("6. FLOYD-WARSHALL ALL-PAIRS SHORTEST PATH")
    print("=" * 70)
    fw_dist, fw_next = g.floyd_warshall()
    print("Distance Matrix:")
    print("     ", end="")
    for j in range(g.vertices):
        print(f"{j:6}", end="")
    print()
    for i in range(g.vertices):
        print(f"{i:3}:", end="")
        for j in range(g.vertices):
            if fw_dist[i][j] == float('inf'):
                print("   inf", end="")
            else:
                print(f"{fw_dist[i][j]:6}", end="")
        print()
    
    print("\nExample paths:")
    print(f"  Path from 0 to 5: {g.get_fw_path(fw_next, 0, 5)}, Distance: {fw_dist[0][5]}")
    print(f"  Path from 1 to 4: {g.get_fw_path(fw_next, 1, 4)}, Distance: {fw_dist[1][4]}")
    
    print("\n" + "=" * 70)
    print("DEMONSTRATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    demonstrate_algorithms()
