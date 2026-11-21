#pragma once

#include "AVLTree.hpp"
#include "BinarySearchTree.hpp"
#include <vector>
#include <chrono>
#include <string>

/**
 * @brief Empirical Benchmarking Suite comparing Naive BST versus Self-Balancing AVL Tree.
 * 
 * Conducts high-precision chrono-timed trials on identical datasets (sorted vs. randomized)
 * across scales up to 50,000 elements, computing empirical speedups, tree heights, and
 * rotation overhead.
 */
class Benchmark {
public:
    struct BenchmarkResult {
        size_t datasetSize;
        bool isSorted;
        
        // Tree Heights
        int bstHeight;
        int avlHeight;

        // Insertion Times (microseconds)
        double bstInsertTimeUs;
        double avlInsertTimeUs;

        // Search Times for 10,000 random queries (microseconds)
        double bstSearchTimeUs;
        double avlSearchTimeUs;

        // Speedup Ratio: BST Search Time / AVL Search Time
        double searchSpeedupRatio;

        // AVL Telemetry
        size_t singleRotations;
        size_t doubleRotations;
        size_t totalRotations;
    };

    Benchmark() = default;

    /**
     * @brief Executes a single benchmark trial at a specific dataset size.
     */
    static BenchmarkResult runTrial(size_t n, bool sorted, size_t queryCount = 5000);

    /**
     * @brief Executes a comprehensive multi-tier benchmark suite across standard scales.
     */
    static std::vector<BenchmarkResult> runComprehensiveSuite();

    /**
     * @brief Prints formatted tabular results to the specified output stream.
     */
    static void printResultsTable(const std::vector<BenchmarkResult>& results, std::ostream& os = std::cout);

    /**
     * @brief Generates synthetic course entities with formatted identifiers.
     */
    static std::vector<Course> generateDataset(size_t n, bool sorted);
};
