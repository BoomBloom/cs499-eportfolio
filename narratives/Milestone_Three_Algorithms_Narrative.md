# CS 499 Milestone Three: Algorithms and Data Structure Enhancement Narrative
**Course:** CS 499 Computer Science Capstone  
**Institution:** Southern New Hampshire University  
**Student:** Mohannad Abuimeish  
**Date:** November 21, 2026  
**Artifact Origin:** CS 300 Data Structures and Algorithms  
**Category:** Algorithms and Data Structures  

---

## 1. Artifact Description
The artifact selected for the Algorithms and Data Structures enhancement is the **ABCU Advising Assistance Program**, originally developed in **CS 300: Data Structures and Algorithms** in October 2024 (Abuimeish, 2026; SNHU, n.d.). The program was engineered as a command-line software utility designed for academic advisors in the Computer Science department at ABCU to load, organize, search, and display course catalog schedules and prerequisite relationships. In its baseline academic implementation, the application read course records from a comma-separated values (CSV) file, parsed course numbers and titles, and inserted each course record into a binary search tree (BST). The system supported three primary operations: loading the dataset from disk, performing an in-order traversal to print an alphanumerically sorted schedule, and searching for an individual course key to display its title along with its immediate prerequisites.

In its original CS 300 implementation, the software was constructed as a naive, unbalanced Binary Search Tree that relied on raw C-style pointers (`Node*`) and manual memory management (`new` and recursive `delete` in the destructor). While this baseline satisfied the introductory academic objectives of CS 300, it suffered from severe algorithmic, architectural, and reliability vulnerabilities that render it unsuitable for production environments:
1. **Catastrophic Algorithmic Degeneration:** The tree lacked any self-balancing mechanism. When loaded with pre-sorted or reverse-sorted academic schedules—a frequent real-world occurrence in institutional catalogs—the tree degenerated into a linear linked list with a tree height of $O(n)$, causing lookup and insertion time complexity to collapse from the expected $O(\log n)$ average case to a pathological worst-case of $O(n)$.
2. **Absence of Memory Safety and RAII:** Memory was managed via raw pointers with manual recursive deallocation. This architecture lacked exception safety, risked dangling pointers upon partial failures, and could trigger catastrophic call-stack exhaustion (stack overflow) during the recursive deallocation of deeply degenerated trees.
3. **Lack of Prerequisite Validation and Dependency Analysis:** Course prerequisites were treated merely as passive string arrays. The system possessed no graph data structure or algorithmic validation to detect circular prerequisite dependencies (academic deadlocks where Course A requires Course B, and Course B requires Course A) or missing prerequisite course references.
4. **Absence of Automated Verification and Performance Telemetry:** The original artifact contained zero automated unit tests, invariant assertions, or empirical performance benchmarking tools to quantitatively verify tree balance, rotation correctness, or runtime scaling characteristics.

---

## 2. Justification of Artifact Inclusion and Detailed Improvements
I selected this artifact for inclusion in my professional ePortfolio because mastery of algorithmic principles, self-balancing data structures, and computational trade-off analysis is the definitive hallmark of an accomplished computer science professional (Abuimeish, 2026; Cormen et al., 2022; Knuth, 1998; Sedgewick & Wayne, 2011). Academic course registration and dependency resolution model classic, mission-critical problems encountered across compilers (abstract syntax tree optimization), database index engines (B-trees and AVL/Red-Black indices), task scheduling systems (topological graph execution), and network routing. Transforming an elementary, unbalanced academic tree into a robust, memory-safe, self-balancing system directly demonstrates my ability to design computing solutions that solve complex algorithmic problems while managing critical trade-offs between memory overhead and execution speed.

To elevate this artifact to an industry-ready computing solution, I implemented four substantive enhancements in accordance with my capstone roadmap established during Module One (Abuimeish, 2026):

### A. Self-Balancing AVL Tree Implementation (Rotational Mechanics & Guaranteed $O(\log n)$ Complexity)
In the original BST, inserting pre-sorted records generated a skewed tree with worst-case search complexity of $O(n)$. To guarantee optimal logarithmic performance regardless of input ordering, I refactored the data structure into an **Adelson-Velsky and Landis (AVL) Tree** (Adelson-Velsky & Landis, 1962; Cormen et al., 2022):
1. **Dynamic Height Tracking:** Every `AVLNode` maintains an explicit `int height` attribute, updated in bottom-up order during recursive insertion and deletion unwinding via `node->updateHeight() = 1 + std::max(height(left), height(right))`.
2. **Balance Factor Invariant Enforcement:** The tree dynamically computes the balance factor for each subtree:
   $$\text{Balance Factor } (BF) = \text{height}(\text{left}) - \text{height}(\text{right})$$
   The AVL invariant requires that for every node $u$ in the tree, $BF(u) \in \{-1, 0, +1\}$. When an insertion or deletion causes $|BF(u)| > 1$, the tree immediately initiates rotational rebalancing.
3. **The Four Canonical Rotational Subroutines:**
   * **Left-Left (LL) Case (Single Right Rotation):** Triggered when $BF(u) > 1$ and $BF(u\text{.left}) \ge 0$. The left child becomes the new subtree root, and the original parent rotates right to become the new right child ($O(1)$ pointer operations).
   * **Right-Right (RR) Case (Single Left Rotation):** Triggered when $BF(u) < -1$ and $BF(u\text{.right}) \le 0$. The right child becomes the new subtree root, and the original parent rotates left to become the new left child ($O(1)$ pointer operations).
   * **Left-Right (LR) Case (Double Rotation):** Triggered when $BF(u) > 1$ and $BF(u\text{.left}) < 0$. The left child is first rotated left, transforming the subtree into an LL case, followed by a right rotation on the parent ($O(1)$ pointer operations).
   * **Right-Left (RL) Case (Double Rotation):** Triggered when $BF(u) < -1$ and $BF(u\text{.right}) > 0$. The right child is first rotated right, transforming the subtree into an RR case, followed by a left rotation on the parent ($O(1)$ pointer operations).
4. **Logarithmic Deletion with Cascade Rebalancing:** Unlike naive trees, `AVLTree::remove` not only performs in-order successor substitution for nodes with two children, but systematically unwinds the recursive call stack to recalculate heights and execute rotations at every unbalanced ancestor level, guaranteeing that the tree remains balanced after deletions.
5. **Rigorous Invariant Verification:** I engineered `AVLTree::validateInvariants()`, which performs a complete recursive audit checking that every node satisfies the Binary Search Tree ordering invariant ($minKey < key < maxKey$), that stored node heights match recomputed child heights, and that no node violates $|BF| \le 1$.

### B. Modern C++ Memory Safety, RAII, and Move Semantics
The original CS 300 artifact relied on raw C-style pointers (`Node*`), which exposed the application to memory leaks, dangling pointers, and stack overflows. I completely eliminated raw pointers by applying modern **C++20 Resource Acquisition Is Initialization (RAII)** principles (Meyers, 2014; Stroustrup, 2018):
1. **Strict Single Ownership via `std::unique_ptr`:** All child node links (`left` and `right`) and tree roots are managed exclusively through `std::unique_ptr<AVLNode>`. When a node is detached or the tree is destroyed, modern C++ guarantees immediate, deterministic memory deallocation without manual `delete` invocations.
2. **Move Semantics (`std::move`) During Rotations:** Because `std::unique_ptr` cannot be copied, tree rotations require precise transfer of unique ownership. In `rotateRight` and `rotateLeft`, subtree ownership is passed seamlessly by value using `std::move`, ensuring zero pointer duplication and zero heap allocation overhead during rebalancing.
3. **Stack-Safe Iterative Deallocation in Baseline BST:** To enable safe comparative benchmarking on degenerated trees of up to 50,000 nodes, I implemented an iterative tree destruction algorithm in `BinarySearchTree::clear()` that flattens subtrees via right rotations before detaching, preventing the recursive destruction call stack from exhausting physical memory.

### C. Directed Acyclic Graph (DAG) Prerequisite Validation & Topological Sort
In an academic advising context, course prerequisites form a dependency network that cannot be modeled by trees alone. To elevate the application into an authentic advising system, I engineered the `CourseGraph` module, modeling the catalog as a **Directed Acyclic Graph (DAG)**:
1. **Graph Representation:** Course relationships are stored in adjacency lists mapping each course identifier to its required prerequisites (`std::unordered_map<std::string, std::vector<std::string>>`), alongside reverse adjacency mappings tracking courses that depend upon a given prerequisite.
2. **Three-Color Depth-First Search (DFS) Cycle Detection:** To prevent circular prerequisite deadlocks (where circular dependencies make graduation impossible), I implemented a recursive DFS algorithm utilizing 3-color vertex marking:
   * **WHITE:** Unvisited vertex.
   * **GRAY:** Vertex actively being explored on the current recursion call stack. Encountering a GRAY vertex indicates a directed back-edge, confirming a circular dependency cycle.
   * **BLACK:** Vertex fully explored with all subtrees verified acyclic.
   When a cycle is detected, the algorithm reconstructs the exact circular dependency path (e.g., `CS503 -> CS501 -> CS502 -> CS503`) and alerts the advisor to the deadlock.
3. **Missing Prerequisite Detection:** The graph validator cross-references all declared prerequisites against catalog keys, flagging orphan prerequisites that do not correspond to any offered course.
4. **Topological Sorting via Kahn's Algorithm:** To assist students and advisors with graduation planning, I implemented Kahn's indegree-based algorithm (`CourseGraph::topologicalSort`). The algorithm computes the in-degree of every course (number of unsatisfied prerequisites), seeds a queue with foundational courses requiring zero prerequisites, and systematically resolves prerequisites level by level. This generates an optimal, deterministic, term-by-term graduation sequence.

### D. Empirical Benchmarking Suite & Automated Testing
To substantiate theoretical complexity claims with empirical evidence, I engineered a high-precision benchmarking suite utilizing `std::chrono::high_resolution_clock`:
1. **Multi-Scale Benchmarking Harness:** The benchmark executes comparative trials between `BinarySearchTree` and `AVLTree` across five standard dataset scales ($N = 1,000$, $N = 5,000$, $N = 10,000$, $N = 25,000$, and $N = 50,000$) under both sorted (degenerate) and randomized input distributions.
2. **Comprehensive Metric Collection:** For every trial, the suite measures exact tree heights, insertion duration ($\mu s$), search latency over 5,000 random queries ($\mu s$), calculated empirical search speedup ratios, and counts of single versus double rotations.
3. **Automated Unit Test Suite:** I developed a standalone automated test harness (`tests/test_suite.cpp`) containing 10 comprehensive unit tests covering:
   * Basic insertion, retrieval, and duplicate rejection.
   * Left-Left (LL), Right-Right (RR), Left-Right (LR), and Right-Left (RL) rotation correctness.
   * Sequential insertion of 1,000 elements verifying strict height bounds ($h \le 14$) and sorted in-order traversal.
   * Leaf, single-child, and two-child node deletions with invariant re-validation.
   * Directed graph cycle detection on cyclic vs. acyclic curricula.
   * Topological sorting constraint satisfaction.
   * RFC-compliant CSV parsing, whitespace trimming, and malformed record handling.  
   All 10 unit tests pass with a **100% success rate**.

---

### Architectural and Algorithmic Comparison

| Architectural Dimension | Baseline Implementation (CS 300) | Enhanced Implementation (CS 499) |
|:---|:---|:---|
| **Underlying Data Structure** | Naive, unbalanced Binary Search Tree | Self-balancing AVL Tree + Prerequisite DAG |
| **Worst-Case Search Complexity**| $O(n)$ (catastrophic linear degradation) | $\mathbf{O(\log n)}$ **(strictly guaranteed logarithmic)** |
| **Worst-Case Insert Complexity**| $O(n)$ (linear degradation on sorted input)| $\mathbf{O(\log n)}$ **(strictly guaranteed logarithmic)** |
| **Worst-Case Delete Complexity**| $O(n)$ without balancing | $\mathbf{O(\log n)}$ **with cascade rebalancing** |
| **Degenerate Tree Height ($N=50K$)**| **50,000** (linear chain; stack overflow risk) | **16** ($\le 1.44 \log_2(N+2) - 0.328$) |
| **Empirical Search Speedup ($N=50K$)**| Baseline ($1,229,040.4\ \mu s$) | **$962.0\ \mu s$ (1,277.53x faster)** |
| **Memory Ownership & Safety** | Raw C-style pointers (`Node*`), manual `delete` | Modern C++20 `std::unique_ptr` + RAII + move semantics |
| **Prerequisite Modeling** | Passive string vectors; no graph structure | Directed Acyclic Graph (DAG) with adjacency lists |
| **Dependency Validation** | None; silent failure on circularities | 3-Color DFS cycle detection + missing key auditing |
| **Degree Planning Algorithm** | None | Kahn's Topological Sort for graduation sequence |
| **Automated Testing & Invariants**| 0 unit tests; no automated validation | 10 comprehensive unit tests (**100% pass rate**) + invariant auditor |
| **Build & Toolchain Infrastructure**| Single manual compile command (`g++`) | Production `Makefile` (`all`, `test`, `benchmark`, `clean`) |

---

## 3. Alignment with Course Outcomes and Outcome-Coverage Updates
Through these comprehensive algorithms and data structures enhancements, I have fully satisfied and demonstrated the program outcomes established during Module One (Abuimeish, 2026; SNHU, n.d.):

### Course Outcome 3 (*Design and evaluate computing solutions that solve a given problem using algorithmic principles and computer science practices and standards appropriate to its solution, while managing the trade-offs involved in design choices (data structures and algorithms)*)
This enhancement directly embodies Course Outcome 3 by confronting, analyzing, and resolving the fundamental trade-offs between naive and self-balancing tree architectures:
* **The Memory Overhead Trade-off:** Upgrading `Node` to `AVLNode` introduces an explicit `int height` attribute (4 bytes per node, or 8 bytes with 64-bit word alignment). For a catalog of 50,000 nodes, this incurs approximately $400\ \text{KB}$ of additional heap overhead. However, this modest $O(n)$ memory cost provides the exact mathematical telemetry necessary to bound tree height to $1.44 \log_2 n$. In exchange for 4 bytes per node, the maximum search depth collapses from 50,000 down to 16, eliminating call-stack exhaustion and reducing memory access cycles by over 99.9%.
* **The Computational Rebalancing Trade-off:** Maintaining AVL balance incurs a small computational cost during insertions and deletions: heights must be recalculated, balance factors checked, and rotations executed ($O(1)$ pointer assignments per rotation; at most two rotations for insert, at most $O(\log n)$ rotations for delete). In our empirical benchmarks on randomized inputs, AVL insertions took $13,856\ \mu s$ compared to $8,180\ \mu s$ for naive BST insertions due to rotation bookkeeping. However, on pre-sorted input, the naive BST required $2,544,588\ \mu s$ (2.54 seconds) to insert 50,000 nodes, whereas the AVL Tree required only $8,901\ \mu s$ (0.0089 seconds)—**a 285x insertion speedup**. More crucially, search workloads on the balanced tree executed in $962\ \mu s$ versus $1,229,040\ \mu s$ on the naive BST, delivering a **1,277.5x empirical speedup**. Because advising systems are read-heavy databases queried thousands of times per day, trading minor rotational insertion overhead for massive, guaranteed logarithmic query throughput represents an optimal, industry-standard engineering decision.

### Course Outcome 4 (*Demonstrate an ability to use well-founded and innovative techniques, skills, and tools in computing practices for the purpose of implementing computer solutions that deliver value and accomplish industry-specific goals*)
I fulfilled Course Outcome 4 by transitioning the legacy C++ codebase into a modern, modular, production-grade C++20 application:
* **Modern Memory Management:** By adopting `std::unique_ptr` and move semantics, the codebase complies with modern industry standards (C++ Core Guidelines and ISO/IEC 14882:2020), guaranteeing leak-free lifecycle management without the cognitive or runtime burden of manual pointer tracking.
* **Graph Algorithms in Industry Practice:** Applying Kahn's algorithm for topological sorting and 3-color DFS for cycle detection solves real-world workflow automation problems encountered in package dependency managers (e.g., npm, apt), build automation tools (e.g., Make, CMake), and academic degree auditing systems.
* **Professional Tooling & Automation:** The project is organized into professional header/source modular boundaries, automated under a multi-target `Makefile` supporting optimized compilation (`-O3 -Wall -Wextra -pedantic`), automated regression testing (`make test`), and automated empirical performance profiling (`make benchmark`).

### Course Outcome 5 (*Develop a security mindset that anticipates adversarial exploits in software architecture and designs to expose potential vulnerabilities, mitigate design flaws, and ensure privacy and enhanced security of data and resources*)
I integrated a proactive security mindset across memory architecture and algorithmic resilience:
* **Mitigating Algorithmic Complexity Attacks (Denial of Service):** In an unbalanced BST, an adversary with knowledge of internal structures can craft input payloads (such as ascending, descending, or zig-zag keyed records) that trigger worst-case $O(n)$ behavior. In web or cloud services, this Algorithmic Complexity Attack consumes excessive CPU cycles, causing service exhaustion and denial of service (Cormen et al., 2022). By implementing AVL self-balancing, tree height is strictly constrained to $O(\log n)$ regardless of adversarial input sequencing, effectively neutralizing algorithmic DoS vectors.
* **Eliminating Memory Corruption Exploits:** Legacy C++ pointer manipulation (`Node*`) is notorious for memory corruption vulnerabilities, including buffer overflows, dangling pointers, double-free vulnerabilities, and use-after-free exploits. Replacing raw pointers with `std::unique_ptr` guarantees that each node has exactly one owning pointer; when ownership is transferred during rotations, `std::move` invalidates the source, preventing pointer aliasing and memory corruption.
* **Defensive Input Parsing & Cycle Guarding:** The CSV parsing engine validates tokens, strips leading/trailing control characters, rejects malformed lines, and flags duplicate keys. Furthermore, prerequisite cycle detection guards downstream systems against infinite recursion loops and fatal call-stack crashes.

### Outcome-Coverage Plan Evaluation & Updates
In evaluating my progress against the capstone roadmap established in Module One (Abuimeish, 2026):
* **Category One (Software Design and Engineering):** Completed, submitted as Milestone Two, and fully incorporated into my ePortfolio with commendations.
* **Category Two (Algorithms and Data Structures):** Completed in Milestone Three. The refactoring of the naive BST into a self-balancing AVL Tree, integration of C++20 smart pointers, implementation of DAG prerequisite cycle detection and topological sorting, and empirical chrono benchmarking fully satisfy all planned competencies for Course Outcomes 3, 4, and 5.
* **Category Three (Databases):** On schedule for Module Six (Milestone Four). I will enhance the CS 340 Grazioso Salvare MongoDB service by replacing hardcoded credentials with environment variables, adding JWT authentication, creating compound B-tree indexes, and engineering server-side aggregation pipelines.

No alterations or deviations from my original outcome-coverage roadmap are required.

---

## 4. Reflection on the Engineering Process and Technical Challenges
The process of redesigning, refactoring, and optimizing this artifact provided deep insights into the mathematical mechanics of tree self-balancing, pointer ownership semantics, and empirical performance analysis (Abuimeish, 2026; SNHU, n.d.). In my undergraduate coursework, data structures were often explored in isolation through theoretical pseudocode. Rebuilding a complete system in modern C++20 required bridging theory with practical implementation constraints, reinforcing that algorithmic elegance must always be paired with defensive memory safety and robust error handling.

During the enhancement process, I encountered and overcame four significant technical challenges:

### Challenge 1: Smart Pointer Ownership Transfer During Rotations
The most complex implementation hurdle was executing AVL tree rotations using `std::unique_ptr`. In traditional C-style implementations, tree rotations simply reassign raw pointer addresses (`Node* temp = y->left; y->left = temp->right; temp->right = y;`). However, `std::unique_ptr` enforces strict single ownership and cannot be copied. Attempting naive pointer assignment either fails to compile or causes premature deallocation of entire subtrees when an owning pointer goes out of scope.  
**Resolution:** I designed the rotation subroutines to take the root of the unbalanced subtree by value as a `std::unique_ptr<AVLNode> y`. Inside `rotateRight`, I explicitly moved `y->left` into a new unique pointer `x`, moved `x->right` into `y->left`, updated heights in strict bottom-up order, moved `y` into `x->right`, and returned `x` as the new subtree root. Applying this exact move-construction protocol across `rotateLeft`, `rotateRight`, and double rotations maintained unbroken ownership chains and eliminated memory leaks without introducing heap allocation overhead.

### Challenge 2: Multi-Level Cascade Rebalancing During AVL Deletion
While AVL insertion triggers at most two rotations (one single or one double rotation) to restore balance, node deletion can alter subtree heights throughout the tree, potentially requiring rebalancing rotations at every ancestor level up to the root.  
**Resolution:** I resolved this by decoupling the rebalancing logic into a dedicated private helper: `AVLTree::rebalance(std::unique_ptr<AVLNode> node)`. In `AVLTree::removeHelper`, when deleting a node with two children, the algorithm finds the in-order successor (minimum node in the right subtree), copies its course entity, and recursively deletes the successor from the right subtree. As the recursive call stack unwinds back to the tree root, each ancestor node automatically executes `rebalance()`, recalculating its height and triggering Left-Left, Right-Right, Left-Right, or Right-Left rotations as needed.

### Challenge 3: Circular Prerequisite Deadlock Detection in Dependency Graphs
Modeling course prerequisites as a graph introduced the challenge of distinguishing between benign shared prerequisites (cross-edges where two advanced courses both require CS100) and dangerous circular dependencies (directed back-edges where Course A requires Course B, which requires Course A). A simple visited boolean flag incorrectly identifies benign shared prerequisites as cycles.  
**Resolution:** I implemented a formal 3-color DFS traversal (`CourseGraph::detectCycleDfs`). Unvisited nodes are marked `WHITE`. When a node is entered, it is marked `GRAY` and added to an active recursion path vector. When all branches from a node are explored, it is marked `BLACK`. If the search encounters a neighbor that is already marked `GRAY`, the algorithm has definitively detected a back-edge within the active exploration branch, proving the existence of a circular dependency. The algorithm then slices the recursion path vector to output the exact cycle path for academic advisors.

### Challenge 4: Call-Stack Safety During Degenerate BST Benchmarking
In constructing the empirical benchmarking harness, testing the baseline naive BST with 50,000 pre-sorted records generated a tree with a height of 50,000. When the benchmark completed and the `BinarySearchTree` instance went out of scope, the default recursive destructor attempted to unwind 50,000 nested `std::unique_ptr` destructions on the system stack, triggering a fatal `EXC_BAD_ACCESS` segmentation fault due to call-stack exhaustion.  
**Resolution:** To ensure stack safety during large-scale benchmarking, I engineered an iterative tree deallocation routine in `BinarySearchTree::clear()`. The routine loops while the root pointer exists: if a left child exists, it performs a right rotation to shift the left child to the root; if no left child exists, it detaches and moves `root->right` into `root`. This flattens the tree iteratively in $O(n)$ time, ensuring that even a 50,000-deep degenerated tree deallocates safely within a single stack frame.

Overcoming these technical challenges deepened my mastery of advanced algorithms, strengthened my intuition for systems programming in modern C++, and solidified my ability to communicate complex data structure trade-offs with empirical rigor.

---

## 5. References
* Abuimeish, M. (2026). *CS 499 Module One assignment: ePortfolio enhancement plan*. Southern New Hampshire University. https://boombloom.github.io/cs499-eportfolio/
* Adelson-Velsky, G. M., & Landis, E. M. (1962). An algorithm for the organization of information. *Proceedings of the USSR Academy of Sciences*, 146(2), 263–266.
* Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* (4th ed.). MIT Press.
* Knuth, D. E. (1998). *The art of computer programming: Vol. 3. Sorting and searching* (2nd ed.). Addison-Wesley Professional.
* Meyers, S. (2014). *Effective modern C++: 42 specific ways to improve your use of C++11 and C++14*. O'Reilly Media.
* Sedgewick, R., & Wayne, K. (2011). *Algorithms* (4th ed.). Addison-Wesley Professional.
* Southern New Hampshire University. (n.d.). *CS 499 Milestone Three guidelines and rubric: Enhancement two: Algorithms and data structure* [Course document]. Brightspace.
* Stroustrup, B. (2018). *A tour of C++* (2nd ed.). Addison-Wesley Professional.
