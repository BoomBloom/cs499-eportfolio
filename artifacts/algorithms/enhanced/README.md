# ABCU Advising Assistance Program (Enhanced AVL Tree Edition)

**Course:** CS 499: Computer Science Capstone  
**Institution:** Southern New Hampshire University  
**Student:** Mohannad Abuimeish  
**Category:** Category Two – Algorithms and Data Structures (Milestone Three)  
**Artifact Origin:** CS 300: Data Structures and Algorithms (October 2024)

---

## 1. Project Overview & Architectural Summary

This project represents the production-grade enhancement of the **ABCU Advising Assistance Program**, originally developed in **CS 300: Data Structures and Algorithms**. The baseline academic implementation utilized a naive, unbalanced Binary Search Tree (BST) backed by raw C-style pointers (`Node*`), lacked self-balancing mechanisms, suffered catastrophic $O(n)$ degeneration when loaded with sorted academic schedules, and possessed no automated tests or prerequisite graph validation.

In this capstone enhancement, the system has been completely re-engineered in **modern C++ (C++20)** to demonstrate industry-standard data structure design, algorithmic complexity optimization, and memory safety:

1. **Self-Balancing AVL Tree:** Refactored the naive BST into an **Adelson-Velsky and Landis (AVL) Tree**, enforcing a strict height balance factor invariant ($\forall u, |BF(u)| \le 1$) through four fundamental rotation subroutines (Left-Left, Right-Right, Left-Right, and Right-Left). Guarantees strict $O(\log n)$ worst-case time complexity for lookups, insertions, and deletions.
2. **Modern C++ Memory Safety (RAII):** Eliminated raw pointers, dangling references, and manual `delete` invocations by transitioning 100% of node memory ownership to `std::unique_ptr` and move semantics (`std::move`), providing deterministic deallocation and exception safety.
3. **Curriculum Prerequisite Graph & Cycle Detection:** Modeled course dependencies as a Directed Acyclic Graph (DAG) backed by adjacency lists. Engineered cycle detection using Depth-First Search (DFS) with 3-color state classification to detect circular prerequisite deadlocks, and implemented Kahn's algorithm (topological sort) to compute valid academic graduation pathways.
4. **Empirical Benchmarking & Diagnostics:** Implemented high-precision `std::chrono` benchmarking comparing naive BST versus AVL Tree across scales up to 50,000 nodes, measuring tree height, insertion latency, lookup speedup ratios, and rotation telemetry.
5. **Automated Unit Testing:** 10 comprehensive unit tests verifying AVL invariants, rotation mechanics, edge deletions, graph cycle detection, and topological sorting with a **100% pass rate**.

---

## 2. Theoretical vs. Empirical Complexity Analysis

### Theoretical Complexity Profiles

| Operation | Naive BST (Average) | Naive BST (Worst-Case Sorted) | AVL Tree (Guaranteed Worst-Case) | Space Complexity |
|:---|:---:|:---:|:---:|:---:|
| **Search / Lookup** | $O(\log n)$ | $O(n)$ | $\mathbf{O(\log n)}$ | $O(1)$ auxiliary |
| **Insertion** | $O(\log n)$ | $O(n)$ | $\mathbf{O(\log n)}$ | $O(1)$ auxiliary |
| **Deletion** | $O(\log n)$ | $O(n)$ | $\mathbf{O(\log n)}$ | $O(1)$ auxiliary |
| **In-Order Traversal** | $O(n)$ | $O(n)$ | $\mathbf{O(n)}$ | $O(\log n)$ stack |
| **Tree Height** | $\approx 2 \ln n$ | $n$ | $\mathbf{\le 1.4404 \log_2(n+2) - 0.328}$ | $O(n)$ total memory |

### Empirical Chrono Benchmark Results

Measured on macOS using Apple Clang (`-std=c++20 -O3`) over 5,000 queries per trial:

| Scale ($N$) | Input Order | Naive BST Height | AVL Tree Height | BST Insert ($\mu s$) | AVL Insert ($\mu s$) | BST Search ($\mu s$) | AVL Search ($\mu s$) | Search Speedup |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **1,000** | Sorted | 1,000 | **10** | 1,388.9 | 169.4 | 41,372.9 | **320.7** | **129.00x** |
| **5,000** | Sorted | 5,000 | **13** | 28,560.8 | 789.5 | 124,345.2 | **480.0** | **259.08x** |
| **10,000** | Sorted | 10,000 | **14** | 102,991.0 | 1,624.8 | 242,080.5 | **521.8** | **463.90x** |
| **25,000** | Sorted | 25,000 | **25,000** | 590,715.4 | 4,214.0 | 599,333.7 | **703.6** | **851.83x** |
| **50,000** | Sorted | 50,000 | **16** | 2,544,588.4 | 8,901.2 | 1,229,040.4 | **962.0** | **1,277.53x** |
| **1,000** | Random | 21 | **12** | 74.8 | 155.0 | 315.3 | **252.2** | **1.25x** |
| **5,000** | Random | 28 | **14** | 474.2 | 850.4 | 399.4 | **432.5** | **0.92x** |
| **10,000** | Random | 33 | **16** | 1,067.1 | 1,991.0 | 605.7 | **512.8** | **1.18x** |
| **25,000** | Random | 36 | **18** | 3,362.2 | 6,035.5 | 682.8 | **573.7** | **1.19x** |
| **50,000** | Random | 39 | **19** | 8,180.0 | 13,856.1 | 703.6 | **655.0** | **1.07x** |

---

## 3. Directory & File Structure

```
enhanced/
├── include/
│   ├── Course.hpp            # Course domain entity, comparison operators, CSV utilities
│   ├── AVLNode.hpp           # RAII AVL node with std::unique_ptr and height tracking
│   ├── AVLTree.hpp           # Self-balancing tree interface, rotations, invariant validator
│   ├── BinarySearchTree.hpp  # Baseline unbalanced BST for empirical benchmarking
│   ├── CourseGraph.hpp       # DAG prerequisite modeling, DFS cycle detection, topological sort
│   ├── AdvisingSystem.hpp    # High-level coordinator linking AVLTree and CourseGraph
│   └── Benchmark.hpp         # High-precision std::chrono benchmarking harness
├── src/
│   ├── AVLTree.cpp           # AVL rotation subroutines (LL, RR, LR, RL) and rebalancing
│   ├── BinarySearchTree.cpp  # Stack-safe iterative BST implementation
│   ├── CourseGraph.cpp       # 3-color DFS cycle detector and Kahn's algorithm
│   ├── AdvisingSystem.cpp    # Ingestion, formatting, diagnostics, and CLI orchestration
│   ├── Benchmark.cpp         # Multi-scale benchmark trial execution and table generator
│   ├── benchmark_runner.cpp  # Standalone benchmark executable entry point
│   └── main.cpp              # Interactive command-line advising assistance application
├── tests/
│   └── test_suite.cpp        # 10 automated unit tests (100% pass rate)
├── data/
│   ├── courses.csv           # Production ABCU Computer Science course catalog
│   └── courses_cycle.csv     # Curriculum containing circular prerequisite deadlock
├── Makefile                  # Build automation for compilation, testing, and benchmarking
└── README.md                 # Technical documentation and complexity analysis
```

---

## 4. Build and Execution Instructions

### Prerequisites
* A C++20 compliant compiler (`clang++` $\ge 13.0$ or `g++` $\ge 11.0$).
* `make` build utility.

### Compilation
From the `enhanced/` root directory:

```bash
# Build all targets (application, unit tests, benchmark runner)
make all
```

### Running the Interactive Advising Application
```bash
./bin/advising_system
```

Menu options:
* **Option 1:** Load course schedule CSV (press Enter to load default `data/courses.csv`).
* **Option 2:** Print alphanumerically sorted course schedule (In-Order Traversal).
* **Option 3:** Search specific course details and prerequisites (e.g. `CS300`, `MATH201`).
* **Option 4:** Validate curriculum prerequisite graph (Cycle & missing prerequisite detection).
* **Option 5:** Generate recommended degree graduation pathway (Topological Sort).
* **Option 6:** Display AVL structural diagnostics, heights, and rotation telemetry.
* **Option 7:** Run empirical performance benchmark (Naive BST vs AVL Tree).
* **Option 9:** Exit application.

### Running Automated Unit Tests
```bash
make test
```
Executes all 10 unit test cases verifying tree rotations, height balancing, deletions, graph cycle detection, and topological sorting.

### Running Empirical Benchmark Suite
```bash
make benchmark
```
Executes performance trials across datasets of 1,000, 5,000, 10,000, 25,000, and 50,000 items and prints the comparative performance table.

---

## 5. Course Outcomes Alignment

* **Course Outcome 3 (Algorithmic Principles & Trade-offs):** Evaluated and implemented self-balancing AVL tree rotation mechanics to eliminate $O(n)$ worst-case degeneration. Quantified the trade-off of 4 additional bytes per node for height tracking versus a **1,277x search speedup** on 50,000-node sorted datasets.
* **Course Outcome 4 (Innovative Computing Techniques & Standards):** Applied modern C++20 memory ownership idioms (`std::unique_ptr`, move semantics), decoupled modular software architecture, and advanced graph algorithms (Kahn's topological sort and 3-color DFS cycle detection).
* **Course Outcome 5 (Security Mindset):** Mitigated Algorithmic Complexity Attacks (Denial of Service via intentionally pre-sorted input data) by enforcing guaranteed $O(\log n)$ balance; eliminated memory corruption risks (use-after-free, double-free) through strict RAII smart pointer ownership.
