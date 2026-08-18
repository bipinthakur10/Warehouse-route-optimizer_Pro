# Graph Algorithms Visualizer

An interactive web-based graph algorithms visualizer with implementations in both **C++** (for Emscripten compilation) and **JavaScript**.

## Features

Visualize the following graph algorithms interactively:
- **BFS** (Breadth-First Search)
- **DFS** (Depth-First Search)
- **Dijkstra's Algorithm** (Single-Source Shortest Path)
- **Prim's Algorithm** (Minimum Spanning Tree)
- **Kruskal's Algorithm** (Minimum Spanning Tree)
- **Floyd-Warshall Algorithm** (All-Pairs Shortest Paths)

## Quick Start (JavaScript Version)

The easiest way to run the visualizer is using the pure JavaScript version:

1. Open `graph_visualizer.html` in any modern web browser
2. No server or installation required!

### How to Use:
1. Click **"Add Node Mode"** then click on the canvas to place nodes
2. Click **"Add Edge Mode"**, select two nodes (click source then destination), enter weight
3. Select a start node from the dropdown
4. Click any algorithm button to visualize it
5. Results appear in the output panel with highlighted edges/nodes on the graph

## C++ Version (Requires Emscripten)

The C++ implementation (`algorithms.cpp`) can be compiled to WebAssembly using Emscripten.

### Prerequisites

Install Emscripten SDK:
```bash
git clone https://github.com/emscripten-core/emsdk.git
cd emsdk
./emsdk install latest
./emsdk activate latest
source ./emsdk_env.sh
```

### Compilation

```bash
emcc algorithms.cpp -o algorithms.js \
    -s EXPORTED_FUNCTIONS="['_initGraph','_addEdge','_runBFS','_runDFS','_runDijkstra','_runPrim','_runKruskal','_runFloydWarshall','_getBFSOrder','_getDFSOrder','_getDistances','_getParentArray','_getMSTEdges','_getFWDist']" \
    -s EXPORTED_RUNTIME_METHODS="['ccall','cwrap','getValue','_malloc','_free']" \
    -s MODULARIZE=1 -s ENVIRONMENT=web -O2
```

Then run a local server:
```bash
python3 -m http.server 8080
# Visit http://localhost:8080/index.html
```

## File Structure

```
/workspace
├── algorithms.cpp        # C++ implementation with Emscripten bindings
├── index.html            # HTML frontend for C++/WASM version  
├── graph_visualizer.html # Standalone JavaScript version (recommended)
├── graph_algorithms.py   # Python reference implementation
└── README.md             # This file
```

## Color Legend

| Color | Meaning |
|-------|---------|
| Blue | Regular node |
| Gray | Regular edge |
| Green | MST edge |
| Red | Active/traversal node |
| Yellow | Selected node |
| Purple | Shortest path edge |

## Browser Compatibility

Works on all modern browsers: Chrome, Firefox, Safari, Edge
