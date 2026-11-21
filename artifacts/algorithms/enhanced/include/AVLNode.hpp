#pragma once

#include "Course.hpp"
#include <memory>
#include <algorithm>

/**
 * @brief Node representation for an Adelson-Velsky and Landis (AVL) self-balancing tree.
 * 
 * Employs std::unique_ptr to manage child subtrees, enforcing the Resource Acquisition
 * Is Initialization (RAII) idiom and guaranteeing deterministic memory reclamation with
 * zero raw pointers or manual deallocation calls.
 */
struct AVLNode {
    Course course;
    int height;
    std::unique_ptr<AVLNode> left;
    std::unique_ptr<AVLNode> right;

    explicit AVLNode(Course c)
        : course(std::move(c)),
          height(1),
          left(nullptr),
          right(nullptr) {}

    // Disable copy semantics to prevent duplicate pointer ownership
    AVLNode(const AVLNode&) = delete;
    AVLNode& operator=(const AVLNode&) = delete;

    // Enable move semantics for efficient ownership transfer during rotations
    AVLNode(AVLNode&&) noexcept = default;
    AVLNode& operator=(AVLNode&&) noexcept = default;

    ~AVLNode() = default;

    /**
     * @brief Computes node height safely handling null pointers.
     */
    static int getHeight(const std::unique_ptr<AVLNode>& node) {
        return node ? node->height : 0;
    }

    /**
     * @brief Computes balance factor: height(left) - height(right).
     * 
     * In a valid AVL tree, the balance factor for every node must remain
     * strictly within {-1, 0, +1}. An absolute value > 1 signifies an
     * unbalanced subtree requiring rotation.
     */
    static int getBalanceFactor(const std::unique_ptr<AVLNode>& node) {
        return node ? getHeight(node->left) - getHeight(node->right) : 0;
    }

    /**
     * @brief Recalculates the height of this node based on its children.
     */
    void updateHeight() {
        height = 1 + std::max(getHeight(left), getHeight(right));
    }
};
