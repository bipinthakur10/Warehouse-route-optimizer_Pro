#include <emscripten/emscripten.h>
#include <vector>
#include <queue>
#include <stack>
#include <algorithm>
#include <climits>
#include <cmath>
#include <string>

using namespace std;

struct Edge {
    int u, v, weight;
};

// Global graph state
int V = 0;
vector<vector<int>> adjMatrix;
vector<vector<pair<int, int>>> adjList;
vector<Edge> edges;
vector<bool> visited;
vector<int> dist;
vector<int> parent;
vector<int> bfsOrder;
vector<int> dfsOrder;
vector<int> mstEdges; // Stores pairs encoded as u*1000 + v
vector<vector<int>> fwDist;
vector<vector<int>> fwNext;

extern "C" {

    EMSCRIPTEN_KEEPALIVE
    void initGraph(int numVertices) {
        V = numVertices;
        adjMatrix.assign(V, vector<int>(V, INT_MAX));
        adjList.assign(V, vector<pair<int, int>>());
        edges.clear();
        
        for (int i = 0; i < V; i++) {
            adjMatrix[i][i] = 0;
        }
    }

    EMSCRIPTEN_KEEPALIVE
    void addEdge(int u, int v, int w) {
        if (u >= V || v >= V) return;
        // Undirected graph assumption for MST, Directed for others usually, 
        // but we'll treat as undirected weighted for this demo
        adjMatrix[u][v] = w;
        adjMatrix[v][u] = w;
        adjList[u].push_back({v, w});
        adjList[v].push_back({u, w});
        edges.push_back({u, v, w});
    }

    EMSCRIPTEN_KEEPALIVE
    void clearResults() {
        bfsOrder.clear();
        dfsOrder.clear();
        mstEdges.clear();
        dist.assign(V, -1);
        parent.assign(V, -1);
    }

    // BFS Implementation
    EMSCRIPTEN_KEEPALIVE
    void runBFS(int start) {
        clearResults();
        visited.assign(V, false);
        queue<int> q;
        
        q.push(start);
        visited[start] = true;
        bfsOrder.push_back(start);
        
        while(!q.empty()){
            int u = q.front();
            q.pop();
            
            // Sort neighbors for deterministic output
            sort(adjList[u].begin(), adjList[u].end());
            
            for(auto& p : adjList[u]){
                int v = p.first;
                if(!visited[v]){
                    visited[v] = true;
                    parent[v] = u;
                    q.push(v);
                    bfsOrder.push_back(v);
                }
            }
        }
    }

    // DFS Implementation
    void dfsUtil(int u) {
        visited[u] = true;
        dfsOrder.push_back(u);
        sort(adjList[u].begin(), adjList[u].end());
        for(auto& p : adjList[u]){
            int v = p.first;
            if(!visited[v]){
                parent[v] = u;
                dfsUtil(v);
            }
        }
    }

    EMSCRIPTEN_KEEPALIVE
    void runDFS(int start) {
        clearResults();
        visited.assign(V, false);
        dfsUtil(start);
    }

    // Dijkstra Implementation
    EMSCRIPTEN_KEEPALIVE
    void runDijkstra(int start) {
        clearResults();
        dist.assign(V, INT_MAX);
        parent.assign(V, -1);
        dist[start] = 0;
        
        priority_queue<pair<int, int>, vector<pair<int, int>>, greater<pair<int, int>>> pq;
        pq.push({0, start});
        
        while(!pq.empty()){
            int u = pq.top().second;
            int d = pq.top().first;
            pq.pop();
            
            if(d > dist[u]) continue;
            
            for(auto& p : adjList[u]){
                int v = p.first;
                int w = p.second;
                if(dist[u] + w < dist[v]){
                    dist[v] = dist[u] + w;
                    parent[v] = u;
                    pq.push({dist[v], v});
                }
            }
        }
    }

    // Prim's MST
    EMSCRIPTEN_KEEPALIVE
    void runPrim(int start) {
        clearResults();
        vector<int> key(V, INT_MAX);
        vector<bool> inMST(V, false);
        parent.assign(V, -1);
        
        key[start] = 0;
        priority_queue<pair<int, int>, vector<pair<int, int>>, greater<pair<int, int>>> pq;
        pq.push({0, start});
        
        while(!pq.empty()){
            int u = pq.top().second;
            pq.pop();
            
            if(inMST[u]) continue;
            inMST[u] = true;
            
            if(parent[u] != -1) {
                mstEdges.push_back(parent[u] * 1000 + u);
            }
            
            for(auto& p : adjList[u]){
                int v = p.first;
                int w = p.second;
                if(!inMST[v] && w < key[v]){
                    key[v] = w;
                    parent[v] = u;
                    pq.push({key[v], v});
                }
            }
        }
    }

    // Kruskal's MST
    static bool compareEdges(Edge a, Edge b) {
        return a.weight < b.weight;
    }

    int findSet(vector<int>& parentDSU, int i) {
        if (parentDSU[i] == i)
            return i;
        return findSet(parentDSU, parentDSU[i]);
    }

    void unionSet(vector<int>& parentDSU, vector<int>& rank, int i, int j) {
        int root_i = findSet(parentDSU, i);
        int root_j = findSet(parentDSU, j);
        if (root_i != root_j) {
            if (rank[root_i] < rank[root_j])
                parentDSU[root_i] = root_j;
            else {
                parentDSU[root_j] = root_i;
                if (rank[root_i] == rank[root_j])
                    rank[root_i]++;
            }
        }
    }

    EMSCRIPTEN_KEEPALIVE
    void runKruskal() {
        clearResults();
        sort(edges.begin(), edges.end(), compareEdges);
        
        vector<int> parentDSU(V);
        vector<int> rank(V, 0);
        for(int i=0; i<V; i++) parentDSU[i] = i;
        
        int count = 0;
        for(const auto& e : edges){
            int root_u = findSet(parentDSU, e.u);
            int root_v = findSet(parentDSU, e.v);
            
            if(root_u != root_v){
                mstEdges.push_back(e.u * 1000 + e.v);
                unionSet(parentDSU, rank, root_u, root_v);
                count++;
            }
            if(count == V-1) break;
        }
    }

    // Floyd-Warshall
    EMSCRIPTEN_KEEPALIVE
    void runFloydWarshall() {
        clearResults();
        fwDist = adjMatrix;
        fwNext.assign(V, vector<int>(V, -1));
        
        for(int i=0; i<V; i++){
            for(int j=0; j<V; j++){
                if(fwDist[i][j] != INT_MAX && i != j) {
                    fwNext[i][j] = j;
                }
            }
        }

        for(int k=0; k<V; k++){
            for(int i=0; i<V; i++){
                for(int j=0; j<V; j++){
                    if(fwDist[i][k] != INT_MAX && fwDist[k][j] != INT_MAX) {
                        if(fwDist[i][k] + fwDist[k][j] < fwDist[i][j]){
                            fwDist[i][j] = fwDist[i][k] + fwDist[k][j];
                            fwNext[i][j] = fwNext[i][k];
                        }
                    }
                }
            }
        }
    }

    // Result Getters for JS
    EMSCRIPTEN_KEEPALIVE
    int getBFSOrder(int* outArray, int maxLen) {
        int len = min((int)bfsOrder.size(), maxLen);
        for(int i=0; i<len; i++) outArray[i] = bfsOrder[i];
        return len;
    }

    EMSCRIPTEN_KEEPALIVE
    int getDFSOrder(int* outArray, int maxLen) {
        int len = min((int)dfsOrder.size(), maxLen);
        for(int i=0; i<len; i++) outArray[i] = dfsOrder[i];
        return len;
    }

    EMSCRIPTEN_KEEPALIVE
    int getDistances(int* outArray, int maxLen) {
        int len = min(V, maxLen);
        for(int i=0; i<len; i++) {
            outArray[i] = (dist[i] == INT_MAX) ? -1 : dist[i];
        }
        return len;
    }

    EMSCRIPTEN_KEEPALIVE
    int getParentArray(int* outArray, int maxLen) {
        int len = min(V, maxLen);
        for(int i=0; i<len; i++) outArray[i] = parent[i];
        return len;
    }

    EMSCRIPTEN_KEEPALIVE
    int getMSTEdges(int* outArray, int maxLen) {
        int len = min((int)mstEdges.size(), maxLen);
        for(int i=0; i<len; i++) outArray[i] = mstEdges[i];
        return len;
    }
    
    EMSCRIPTEN_KEEPALIVE
    int getFWDist(int row, int col) {
        if(row >= V || col >= V) return -1;
        int val = fwDist[row][col];
        return (val == INT_MAX) ? -1 : val;
    }
}
