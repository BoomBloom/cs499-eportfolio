#include "Benchmark.hpp"
#include <iostream>

int main() {
    std::cout << "========================================================================================================\n";
    std::cout << "            CS 499 ENHANCEMENT TWO: ALGORITHMIC BENCHMARKING HARNESS (C++20 std::chrono)                \n";
    std::cout << "========================================================================================================\n";
    std::cout << "Executing empirical performance trials across scales N = 1,000, 5,000, 10,000, 25,000, and 50,000...\n";
    std::cout << "Benchmarking Naive Binary Search Tree (Degenerate O(n)) vs. Self-Balancing AVL Tree (Logarithmic O(log n))\n";
    std::cout << "Please wait while trials complete...\n";

    auto results = Benchmark::runComprehensiveSuite();
    Benchmark::printResultsTable(results, std::cout);

    std::cout << "Benchmarking suite completed successfully.\n";
    return 0;
}
