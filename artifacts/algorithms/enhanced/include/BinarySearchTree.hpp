#pragma once

#include "Course.hpp"
#include <memory>
#include <functional>
#include <vector>

/**
 * @brief Baseline naive (unbalanced) Binary Search Tree.
 * 
 * Provided for algorithmic benchmarking and comparative complexity analysis.
 * Does not implement self-balancing mechanisms; consequently, when loaded with
 * sorted or pre-ordered keys, the tree degenerates into a linear linked list
 * with worst-case search and insertion complexity of O(n).
 */
class BinarySearchTree {
public:
    struct BSTNode {
        Course course;
        std::unique_ptr<BSTNode> left;
        std::unique_ptr<BSTNode> right;

        explicit BSTNode(Course c)
            : course(std::move(c)), left(nullptr), right(nullptr) {}
    };

    BinarySearchTree();
    ~BinarySearchTree() = default;

    BinarySearchTree(const BinarySearchTree&) = delete;
    BinarySearchTree& operator=(const BinarySearchTree&) = delete;

    BinarySearchTree(BinarySearchTree&&) noexcept = default;
    BinarySearchTree& operator=(BinarySearchTree&&) noexcept = default;

    bool insert(Course course);
    [[nodiscard]] const Course* search(const std::string& courseNumber) const;
    [[nodiscard]] size_t size() const noexcept;
    [[nodiscard]] int getHeight() const noexcept;
    [[nodiscard]] bool empty() const noexcept;
    void clear();

    void inOrderTraversal(const std::function<void(const Course&)>& visitor) const;

private:
    std::unique_ptr<BSTNode> root;
    size_t nodeCount;

    std::unique_ptr<BSTNode> insertHelper(std::unique_ptr<BSTNode> node, Course course, bool& inserted);
    const BSTNode* searchHelper(const BSTNode* node, const std::string& courseNumber) const;
    int getHeightHelper(const BSTNode* node) const;
    void inOrderHelper(const BSTNode* node, const std::function<void(const Course&)>& visitor) const;
};
