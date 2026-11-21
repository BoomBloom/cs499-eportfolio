#include "BinarySearchTree.hpp"
#include <stack>
#include <algorithm>

BinarySearchTree::BinarySearchTree() : root(nullptr), nodeCount(0) {}

void BinarySearchTree::clear() {
    // Stack-safe iterative deallocation to avoid call-stack overflow on O(n) degenerate trees
    while (root) {
        if (root->left) {
            auto temp = std::move(root->left);
            root->left = std::move(temp->right);
            temp->right = std::move(root);
            root = std::move(temp);
        } else {
            root = std::move(root->right);
        }
    }
    nodeCount = 0;
}

bool BinarySearchTree::insert(Course course) {
    // Iterative insertion to ensure stack safety when inserting tens of thousands of sorted elements
    if (!root) {
        root = std::make_unique<BSTNode>(std::move(course));
        nodeCount++;
        return true;
    }

    BSTNode* current = root.get();
    while (true) {
        if (course.courseNumber < current->course.courseNumber) {
            if (!current->left) {
                current->left = std::make_unique<BSTNode>(std::move(course));
                nodeCount++;
                return true;
            }
            current = current->left.get();
        } else if (course.courseNumber > current->course.courseNumber) {
            if (!current->right) {
                current->right = std::make_unique<BSTNode>(std::move(course));
                nodeCount++;
                return true;
            }
            current = current->right.get();
        } else {
            // Duplicate
            return false;
        }
    }
}

const Course* BinarySearchTree::search(const std::string& courseNumber) const {
    // Iterative search for stack safety
    const BSTNode* current = root.get();
    while (current) {
        if (courseNumber == current->course.courseNumber) {
            return &(current->course);
        }
        if (courseNumber < current->course.courseNumber) {
            current = current->left.get();
        } else {
            current = current->right.get();
        }
    }
    return nullptr;
}

size_t BinarySearchTree::size() const noexcept {
    return nodeCount;
}

bool BinarySearchTree::empty() const noexcept {
    return nodeCount == 0;
}

int BinarySearchTree::getHeight() const noexcept {
    if (!root) return 0;
    // Iterative height calculation using BFS queue or DFS to prevent stack overflow
    std::stack<std::pair<const BSTNode*, int>> s;
    s.push({root.get(), 1});
    int maxHeight = 0;

    while (!s.empty()) {
        auto [node, depth] = s.top();
        s.pop();

        maxHeight = std::max(maxHeight, depth);
        if (node->left) s.push({node->left.get(), depth + 1});
        if (node->right) s.push({node->right.get(), depth + 1});
    }

    return maxHeight;
}

void BinarySearchTree::inOrderTraversal(const std::function<void(const Course&)>& visitor) const {
    // Iterative in-order traversal using an explicit stack
    std::stack<const BSTNode*> s;
    const BSTNode* current = root.get();

    while (current || !s.empty()) {
        while (current) {
            s.push(current);
            current = current->left.get();
        }
        current = s.top();
        s.pop();

        visitor(current->course);
        current = current->right.get();
    }
}
