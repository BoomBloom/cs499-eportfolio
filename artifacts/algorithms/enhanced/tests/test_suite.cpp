#include "AVLTree.hpp"
#include "BinarySearchTree.hpp"
#include "CourseGraph.hpp"
#include "AdvisingSystem.hpp"
#include <iostream>
#include <cassert>
#include <string>
#include <vector>
#include <sstream>

#define RUN_TEST(fn) do { \
    std::cout << "[RUNNING] " << #fn << "... "; \
    fn(); \
    std::cout << "[PASS]\n"; \
    passedTests++; \
} while(0)

static size_t passedTests = 0;
static size_t totalTests = 10;

void test_avl_basic_insert_search() {
    AVLTree tree;
    assert(tree.empty());
    assert(tree.size() == 0);

    bool ins1 = tree.insert(Course("CS300", "Data Structures", {"CS200"}));
    bool ins2 = tree.insert(Course("CS200", "Programming Languages", {"CS100"}));
    bool ins3 = tree.insert(Course("CS400", "Operating Systems", {"CS300"}));
    bool insDup = tree.insert(Course("CS300", "Duplicate", {}));

    assert(ins1 && ins2 && ins3);
    assert(!insDup); // Duplicate should be rejected
    assert(tree.size() == 3);

    const Course* c1 = tree.search("CS300");
    assert(c1 != nullptr && c1->courseName == "Data Structures");
    assert(c1->prerequisites.size() == 1 && c1->prerequisites[0] == "CS200");

    const Course* cNone = tree.search("CS999");
    assert(cNone == nullptr);

    std::string err;
    assert(tree.validateInvariants(err));
}

void test_avl_left_left_rotation() {
    AVLTree tree;
    // Insert descending order: triggers Left-Left imbalance at CS300
    tree.insert(Course("CS300", "Level 3"));
    tree.insert(Course("CS200", "Level 2"));
    tree.insert(Course("CS100", "Level 1"));

    // Subtree must rebalance: CS200 becomes root with height 2, CS100 left, CS300 right
    assert(tree.getHeight() == 2);
    assert(tree.getRootBalanceFactor() == 0);

    std::string err;
    assert(tree.validateInvariants(err));
    assert(tree.getTelemetry().singleRotations >= 1);
}

void test_avl_right_right_rotation() {
    AVLTree tree;
    // Insert ascending order: triggers Right-Right imbalance at CS100
    tree.insert(Course("CS100", "Level 1"));
    tree.insert(Course("CS200", "Level 2"));
    tree.insert(Course("CS300", "Level 3"));

    // Subtree must rebalance: CS200 becomes root with height 2
    assert(tree.getHeight() == 2);
    assert(tree.getRootBalanceFactor() == 0);

    std::string err;
    assert(tree.validateInvariants(err));
    assert(tree.getTelemetry().singleRotations >= 1);
}

void test_avl_left_right_rotation() {
    AVLTree tree;
    // Left-Right: CS300, CS100, CS200
    tree.insert(Course("CS300", "Root"));
    tree.insert(Course("CS100", "Left"));
    tree.insert(Course("CS200", "Left-Right"));

    // Rebalanced: CS200 root, CS100 left, CS300 right
    assert(tree.getHeight() == 2);
    assert(tree.getRootBalanceFactor() == 0);

    std::string err;
    assert(tree.validateInvariants(err));
    assert(tree.getTelemetry().doubleRotations >= 1);
}

void test_avl_right_left_rotation() {
    AVLTree tree;
    // Right-Left: CS100, CS300, CS200
    tree.insert(Course("CS100", "Root"));
    tree.insert(Course("CS300", "Right"));
    tree.insert(Course("CS200", "Right-Left"));

    // Rebalanced: CS200 root, CS100 left, CS300 right
    assert(tree.getHeight() == 2);
    assert(tree.getRootBalanceFactor() == 0);

    std::string err;
    assert(tree.validateInvariants(err));
    assert(tree.getTelemetry().doubleRotations >= 1);
}

void test_avl_sequential_insert_1000() {
    AVLTree tree;
    for (int i = 1; i <= 1000; ++i) {
        std::ostringstream oss;
        oss << "CS" << (10000 + i);
        tree.insert(Course(oss.str(), "Title " + std::to_string(i)));
    }

    assert(tree.size() == 1000);
    // An unbalanced BST would have height 1000.
    // An AVL tree with 1000 nodes must have height <= 14 (floor(1.44 * log2(1002) - 0.328) ~ 14)
    assert(tree.getHeight() <= 14);

    std::string err;
    assert(tree.validateInvariants(err));

    // Verify in-order traversal produces strictly ascending keys
    std::string previousKey = "";
    tree.inOrderTraversal([&previousKey](const Course& c) {
        if (!previousKey.empty()) {
            assert(c.courseNumber > previousKey);
        }
        previousKey = c.courseNumber;
    });
}

void test_avl_deletion_and_rebalancing() {
    AVLTree tree;
    std::vector<std::string> keys = {"CS10", "CS20", "CS30", "CS40", "CS50", "CS25", "CS35"};
    for (const auto& k : keys) {
        tree.insert(Course(k, "Course " + k));
    }

    std::string err;
    assert(tree.validateInvariants(err));
    size_t initialSize = tree.size();

    // 1. Delete leaf node
    bool delLeaf = tree.remove("CS10");
    assert(delLeaf && tree.size() == initialSize - 1);
    assert(tree.validateInvariants(err));
    assert(!tree.contains("CS10"));

    // 2. Delete node with two children (e.g., CS30)
    bool delTwo = tree.remove("CS30");
    assert(delTwo && tree.size() == initialSize - 2);
    assert(tree.validateInvariants(err));
    assert(!tree.contains("CS30"));

    // 3. Delete non-existent node
    bool delNone = tree.remove("CS999");
    assert(!delNone);
    assert(tree.validateInvariants(err));
}

void test_graph_cycle_detection() {
    CourseGraph acyclicGraph;
    acyclicGraph.addCourse(Course("CS100", "Intro", {}));
    acyclicGraph.addCourse(Course("CS200", "Intermediate", {"CS100"}));
    acyclicGraph.addCourse(Course("CS300", "Advanced", {"CS200"}));

    auto validRes = acyclicGraph.validateGraph();
    assert(validRes.isValid);
    assert(!validRes.hasCycles);
    assert(validRes.missingPrerequisites.empty());

    // Cyclic graph: CS100 -> CS200 -> CS300 -> CS100
    CourseGraph cyclicGraph;
    cyclicGraph.addCourse(Course("CS100", "Intro", {"CS300"}));
    cyclicGraph.addCourse(Course("CS200", "Intermediate", {"CS100"}));
    cyclicGraph.addCourse(Course("CS300", "Advanced", {"CS200"}));

    auto cyclicRes = cyclicGraph.validateGraph();
    assert(!cyclicRes.isValid);
    assert(cyclicRes.hasCycles);
    assert(!cyclicRes.detectedCycles.empty());
}

void test_topological_sort() {
    CourseGraph graph;
    graph.addCourse(Course("CS100", "Intro CS", {}));
    graph.addCourse(Course("MATH101", "Calculus I", {}));
    graph.addCourse(Course("CS200", "Data Structures", {"CS100", "MATH101"}));
    graph.addCourse(Course("CS300", "Algorithms", {"CS200"}));
    graph.addCourse(Course("CS499", "Capstone", {"CS300"}));

    std::vector<std::string> order;
    bool success = graph.topologicalSort(order);
    assert(success);
    assert(order.size() == 5);

    // Verify ordering constraint: prereqs must precede dependent courses
    auto getIndex = [&order](const std::string& key) -> int {
        for (size_t i = 0; i < order.size(); ++i) {
            if (order[i] == key) return static_cast<int>(i);
        }
        return -1;
    };

    assert(getIndex("CS100") < getIndex("CS200"));
    assert(getIndex("MATH101") < getIndex("CS200"));
    assert(getIndex("CS200") < getIndex("CS300"));
    assert(getIndex("CS300") < getIndex("CS499"));
}

void test_csv_loader_and_diagnostics() {
    AdvisingSystem system;
    // Test parsing with an in-memory sample file
    std::string sampleCsv = "data/courses.csv";
    auto report = system.loadFromCsv(sampleCsv);
    assert(report.successfullyLoaded > 0);
    assert(!system.empty());

    std::string err;
    assert(system.getCatalogTree().validateInvariants(err));
}

int main() {
    std::cout << "============================================================\n";
    std::cout << "  RUNNING CS 499 ENHANCEMENT TWO: AUTOMATED UNIT TEST SUITE \n";
    std::cout << "============================================================\n";

    RUN_TEST(test_avl_basic_insert_search);
    RUN_TEST(test_avl_left_left_rotation);
    RUN_TEST(test_avl_right_right_rotation);
    RUN_TEST(test_avl_left_right_rotation);
    RUN_TEST(test_avl_right_left_rotation);
    RUN_TEST(test_avl_sequential_insert_1000);
    RUN_TEST(test_avl_deletion_and_rebalancing);
    RUN_TEST(test_graph_cycle_detection);
    RUN_TEST(test_topological_sort);
    RUN_TEST(test_csv_loader_and_diagnostics);

    std::cout << "============================================================\n";
    std::cout << "ALL " << passedTests << " OF " << totalTests
              << " UNIT TESTS PASSED SUCCESSFULLY! (100% SUCCESS RATE)\n";
    std::cout << "============================================================\n";

    return 0;
}
