#pragma once

#include "AVLNode.hpp"
#include <functional>
#include <vector>
#include <optional>
#include <string>
#include <queue>

/**
 * @brief Self-balancing Adelson-Velsky and Landis (AVL) Binary Search Tree.
 * 
 * Enforces strict height balancing where the balance factor of every node satisfies
 * |height(left) - height(right)| <= 1. Guarantees logarithmic O(log n) time complexity
 * for insertion, search, and deletion operations, eliminating the worst-case O(n)
 * degradation experienced by naive, unbalanced binary search trees when loaded with
 * pre-sorted data.
 * 
 * Implemented with modern C++ RAII semantics using std::unique_ptr and move semantics.
 */
class AVLTree {
public:
    struct Telemetry {
        size_t singleRotations = 0;
        size_t doubleRotations = 0;
        size_t totalInsertions = 0;
        size_t totalDeletions = 0;

        [[nodiscard]] size_t totalRotations() const {
            return singleRotations + doubleRotations;
        }

        void reset() {
            singleRotations = 0;
            doubleRotations = 0;
            totalInsertions = 0;
            totalDeletions = 0;
        }
    };

    AVLTree();
    ~AVLTree() = default;

    // Disallow copying to enforce unique ownership
    AVLTree(const AVLTree&) = delete;
    AVLTree& operator=(const AVLTree&) = delete;

    // Enable move semantics
    AVLTree(AVLTree&&) noexcept = default;
    AVLTree& operator=(AVLTree&&) noexcept = default;

    /**
     * @brief Inserts a course into the AVL tree.
     * @param course Course entity to insert.
     * @return true if inserted, false if duplicate key.
     */
    bool insert(Course course);

    /**
     * @brief Searches for a course by courseNumber.
     * @param courseNumber Normalized alphanumeric identifier.
     * @return Pointer to Course if found, nullptr otherwise.
     */
    [[nodiscard]] const Course* search(const std::string& courseNumber) const;

    /**
     * @brief Removes a course from the tree and rebalances.
     * @param courseNumber Identifier of the course to remove.
     * @return true if removed, false if not found.
     */
    bool remove(const std::string& courseNumber);

    /**
     * @brief Checks if a course exists in the tree.
     */
    [[nodiscard]] bool contains(const std::string& courseNumber) const;

    /**
     * @brief Clears the entire tree, resetting root and size.
     */
    void clear();

    /**
     * @brief Checks whether the tree is empty.
     */
    [[nodiscard]] bool empty() const noexcept;

    /**
     * @brief Returns the total number of courses stored in the tree.
     */
    [[nodiscard]] size_t size() const noexcept;

    /**
     * @brief Returns the maximum height of the tree.
     */
    [[nodiscard]] int getHeight() const noexcept;

    /**
     * @brief Returns the root balance factor.
     */
    [[nodiscard]] int getRootBalanceFactor() const noexcept;

    /**
     * @brief In-order traversal visiting all courses in alphanumeric order (O(n)).
     */
    void inOrderTraversal(const std::function<void(const Course&)>& visitor) const;

    /**
     * @brief Pre-order traversal (Root, Left, Right).
     */
    void preOrderTraversal(const std::function<void(const Course&, int height, int balance)>& visitor) const;

    /**
     * @brief Level-order (breadth-first) traversal.
     */
    void levelOrderTraversal(const std::function<void(const Course&, int level)>& visitor) const;

    /**
     * @brief Collects all courses in sorted order into a std::vector.
     */
    [[nodiscard]] std::vector<Course> getAllCoursesSorted() const;

    /**
     * @brief Validates that all AVL and BST invariants hold throughout the tree.
     * @param outError Populated with error description if an invariant is violated.
     * @return true if tree is perfectly valid, false otherwise.
     */
    [[nodiscard]] bool validateInvariants(std::string& outError) const;

    /**
     * @brief Access telemetry counters for rotations and operations.
     */
    [[nodiscard]] const Telemetry& getTelemetry() const noexcept { return telemetry; }
    void resetTelemetry() noexcept { telemetry.reset(); }

private:
    std::unique_ptr<AVLNode> root;
    size_t nodeCount;
    Telemetry telemetry;

    // Core AVL Rotation Routines
    std::unique_ptr<AVLNode> rotateRight(std::unique_ptr<AVLNode> y);
    std::unique_ptr<AVLNode> rotateLeft(std::unique_ptr<AVLNode> x);
    std::unique_ptr<AVLNode> rebalance(std::unique_ptr<AVLNode> node);

    // Recursive helpers
    std::unique_ptr<AVLNode> insertHelper(std::unique_ptr<AVLNode> node, Course course, bool& inserted);
    std::unique_ptr<AVLNode> removeHelper(std::unique_ptr<AVLNode> node, const std::string& courseNumber, bool& removed);
    const AVLNode* searchHelper(const AVLNode* node, const std::string& courseNumber) const;
    void inOrderHelper(const AVLNode* node, const std::function<void(const Course&)>& visitor) const;
    void preOrderHelper(const AVLNode* node, const std::function<void(const Course&, int, int)>& visitor) const;

    static const AVLNode* findMin(const AVLNode* node);

    bool checkInvariantsHelper(const AVLNode* node, int& computedHeight,
                               const std::string* minKey, const std::string* maxKey,
                               std::string& outError) const;
};
