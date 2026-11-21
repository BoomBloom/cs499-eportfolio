#include "Benchmark.hpp"
#include <iostream>
#include <iomanip>
#include <random>
#include <sstream>

std::vector<Course> Benchmark::generateDataset(size_t n, bool sorted) {
    std::vector<Course> dataset;
    dataset.reserve(n);

    for (size_t i = 1; i <= n; ++i) {
        std::ostringstream oss;
        oss << "CS" << std::setw(6) << std::setfill('0') << i;
        std::string courseId = oss.str();
        std::string title = "Computer Science Subject " + std::to_string(i);

        std::vector<std::string> prereqs;
        if (i > 1 && i % 3 == 0) {
            std::ostringstream pr;
            pr << "CS" << std::setw(6) << std::setfill('0') << (i / 2);
            prereqs.push_back(pr.str());
        }

        dataset.emplace_back(courseId, title, prereqs);
    }

    if (!sorted) {
        std::mt19937 rng(42); // Deterministic seed for reproducible benchmarking
        std::shuffle(dataset.begin(), dataset.end(), rng);
    }

    return dataset;
}

Benchmark::BenchmarkResult Benchmark::runTrial(size_t n, bool sorted, size_t queryCount) {
    BenchmarkResult res;
    res.datasetSize = n;
    res.isSorted = sorted;

    std::vector<Course> dataset = generateDataset(n, sorted);

    // Prepare search query keys: mix of hits and misses
    std::vector<std::string> searchKeys;
    searchKeys.reserve(queryCount);
    std::mt19937 rng(1337);
    std::uniform_int_distribution<size_t> hitDist(1, n);
    std::uniform_int_distribution<size_t> missDist(n + 1, n + n + 100);

    for (size_t i = 0; i < queryCount; ++i) {
        if (i % 2 == 0) {
            std::ostringstream oss;
            oss << "CS" << std::setw(6) << std::setfill('0') << hitDist(rng);
            searchKeys.push_back(oss.str());
        } else {
            std::ostringstream oss;
            oss << "CS" << std::setw(6) << std::setfill('0') << missDist(rng);
            searchKeys.push_back(oss.str());
        }
    }

    // -------------------------------------------------------------
    // 1. Benchmark Naive Binary Search Tree (BST)
    // -------------------------------------------------------------
    BinarySearchTree bst;
    auto bstStart = std::chrono::high_resolution_clock::now();
    for (const auto& c : dataset) {
        bst.insert(c);
    }
    auto bstEnd = std::chrono::high_resolution_clock::now();
    res.bstInsertTimeUs = std::chrono::duration<double, std::micro>(bstEnd - bstStart).count();
    res.bstHeight = bst.getHeight();

    auto bstSearchStart = std::chrono::high_resolution_clock::now();
    size_t bstHits = 0;
    for (const auto& key : searchKeys) {
        if (bst.search(key)) bstHits++;
    }
    // Prevent compiler from optimizing away the loop
    #if defined(__GNUC__) || defined(__clang__)
    __asm__ __volatile__("" : : "r"(bstHits) : "memory");
    #endif
    auto bstSearchEnd = std::chrono::high_resolution_clock::now();
    res.bstSearchTimeUs = std::chrono::duration<double, std::micro>(bstSearchEnd - bstSearchStart).count();

    // -------------------------------------------------------------
    // 2. Benchmark Self-Balancing AVL Tree
    // -------------------------------------------------------------
    AVLTree avl;
    auto avlStart = std::chrono::high_resolution_clock::now();
    for (const auto& c : dataset) {
        avl.insert(c);
    }
    auto avlEnd = std::chrono::high_resolution_clock::now();
    res.avlInsertTimeUs = std::chrono::duration<double, std::micro>(avlEnd - avlStart).count();
    res.avlHeight = avl.getHeight();

    const auto& tel = avl.getTelemetry();
    res.singleRotations = tel.singleRotations;
    res.doubleRotations = tel.doubleRotations;
    res.totalRotations = tel.totalRotations();

    auto avlSearchStart = std::chrono::high_resolution_clock::now();
    size_t avlHits = 0;
    for (const auto& key : searchKeys) {
        if (avl.search(key)) avlHits++;
    }
    // Prevent compiler from optimizing away the loop
    #if defined(__GNUC__) || defined(__clang__)
    __asm__ __volatile__("" : : "r"(avlHits) : "memory");
    #endif
    auto avlSearchEnd = std::chrono::high_resolution_clock::now();
    res.avlSearchTimeUs = std::chrono::duration<double, std::micro>(avlSearchEnd - avlSearchStart).count();

    // Speedup Ratio
    res.searchSpeedupRatio = (res.avlSearchTimeUs > 0) ? (res.bstSearchTimeUs / res.avlSearchTimeUs) : 1.0;

    return res;
}

std::vector<Benchmark::BenchmarkResult> Benchmark::runComprehensiveSuite() {
    std::vector<BenchmarkResult> results;

    // Scale points: 1000, 5000, 10000, 25000, 50000
    std::vector<size_t> sizes = {1000, 5000, 10000, 25000, 50000};

    // 1. Sorted Trials (Demonstrates worst-case degeneration in naive BST)
    for (size_t n : sizes) {
        results.push_back(runTrial(n, true, 5000));
    }

    // 2. Randomized Trials (Demonstrates average-case performance)
    for (size_t n : sizes) {
        results.push_back(runTrial(n, false, 5000));
    }

    return results;
}

void Benchmark::printResultsTable(const std::vector<BenchmarkResult>& results, std::ostream& os) {
    os << "\n========================================================================================================\n";
    os << "                   EMPIRICAL BENCHMARK: NAIVE BST vs. SELF-BALANCING AVL TREE                           \n";
    os << "========================================================================================================\n";
    os << std::left
       << std::setw(8)  << "Dataset"
       << std::setw(8)  << "Order"
       << std::setw(12) << "BST Height"
       << std::setw(12) << "AVL Height"
       << std::setw(15) << "BST Ins (us)"
       << std::setw(15) << "AVL Ins (us)"
       << std::setw(15) << "BST Srch(us)"
       << std::setw(15) << "AVL Srch(us)"
       << std::setw(10) << "Speedup"
       << "\n";
    os << "--------------------------------------------------------------------------------------------------------\n";

    for (const auto& r : results) {
        os << std::left
           << std::setw(8)  << r.datasetSize
           << std::setw(8)  << (r.isSorted ? "Sorted" : "Random")
           << std::setw(12) << r.bstHeight
           << std::setw(12) << r.avlHeight
           << std::setw(15) << std::fixed << std::setprecision(1) << r.bstInsertTimeUs
           << std::setw(15) << std::fixed << std::setprecision(1) << r.avlInsertTimeUs
           << std::setw(15) << std::fixed << std::setprecision(1) << r.bstSearchTimeUs
           << std::setw(15) << std::fixed << std::setprecision(1) << r.avlSearchTimeUs
           << std::setw(10) << std::fixed << std::setprecision(2) << r.searchSpeedupRatio << "x"
           << "\n";
    }

    os << "========================================================================================================\n\n";
}
