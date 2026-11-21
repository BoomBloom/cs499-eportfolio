#include "AVLTree.hpp"
#include <sstream>

AVLTree::AVLTree() : root(nullptr), nodeCount(0) {}

bool AVLTree::insert(Course course) {
    bool inserted = false;
    root = insertHelper(std::move(root), std::move(course), inserted);
    if (inserted) {
        nodeCount++;
        telemetry.totalInsertions++;
    }
    return inserted;
}

const Course* AVLTree::search(const std::string& courseNumber) const {
    const AVLNode* found = searchHelper(root.get(), courseNumber);
    return found ? &(found->course) : nullptr;
}

bool AVLTree::contains(const std::string& courseNumber) const {
    return search(courseNumber) != nullptr;
}

bool AVLTree::remove(const std::string& courseNumber) {
    bool removed = false;
    root = removeHelper(std::move(root), courseNumber, removed);
    if (removed) {
        nodeCount--;
        telemetry.totalDeletions++;
    }
    return removed;
}

void AVLTree::clear() {
    root.reset();
    nodeCount = 0;
}

bool AVLTree::empty() const noexcept {
    return nodeCount == 0;
}

size_t AVLTree::size() const noexcept {
    return nodeCount;
}

int AVLTree::getHeight() const noexcept {
    return AVLNode::getHeight(root);
}

int AVLTree::getRootBalanceFactor() const noexcept {
    return AVLNode::getBalanceFactor(root);
}

// ============================================================================
// Core AVL Rotations
// ============================================================================

std::unique_ptr<AVLNode> AVLTree::rotateRight(std::unique_ptr<AVLNode> y) {
    // y is unbalanced parent, x becomes new subtree root
    std::unique_ptr<AVLNode> x = std::move(y->left);
    y->left = std::move(x->right);

    // Update heights in bottom-up order
    y->updateHeight();
    x->right = std::move(y);
    x->updateHeight();

    return x;
}

std::unique_ptr<AVLNode> AVLTree::rotateLeft(std::unique_ptr<AVLNode> x) {
    // x is unbalanced parent, y becomes new subtree root
    std::unique_ptr<AVLNode> y = std::move(x->right);
    x->right = std::move(y->left);

    // Update heights in bottom-up order
    x->updateHeight();
    y->left = std::move(x);
    y->updateHeight();

    return y;
}

std::unique_ptr<AVLNode> AVLTree::rebalance(std::unique_ptr<AVLNode> node) {
    if (!node) return nullptr;

    node->updateHeight();
    int balance = AVLNode::getBalanceFactor(node);

    // Left-heavy condition (Balance Factor > 1)
    if (balance > 1) {
        if (AVLNode::getBalanceFactor(node->left) < 0) {
            // Case 3: Left-Right (LR) - Double Rotation
            node->left = rotateLeft(std::move(node->left));
            telemetry.doubleRotations++;
            return rotateRight(std::move(node));
        } else {
            // Case 1: Left-Left (LL) - Single Right Rotation
            telemetry.singleRotations++;
            return rotateRight(std::move(node));
        }
    }

    // Right-heavy condition (Balance Factor < -1)
    if (balance < -1) {
        if (AVLNode::getBalanceFactor(node->right) > 0) {
            // Case 4: Right-Left (RL) - Double Rotation
            node->right = rotateRight(std::move(node->right));
            telemetry.doubleRotations++;
            return rotateLeft(std::move(node));
        } else {
            // Case 2: Right-Right (RR) - Single Left Rotation
            telemetry.singleRotations++;
            return rotateLeft(std::move(node));
        }
    }

    return node;
}

// ============================================================================
// Recursive Helper Functions
// ============================================================================

std::unique_ptr<AVLNode> AVLTree::insertHelper(std::unique_ptr<AVLNode> node,
                                               Course course,
                                               bool& inserted) {
    if (!node) {
        inserted = true;
        return std::make_unique<AVLNode>(std::move(course));
    }

    if (course.courseNumber < node->course.courseNumber) {
        node->left = insertHelper(std::move(node->left), std::move(course), inserted);
    } else if (course.courseNumber > node->course.courseNumber) {
        node->right = insertHelper(std::move(node->right), std::move(course), inserted);
    } else {
        // Duplicate key: course numbers are unique in catalog
        inserted = false;
        return node;
    }

    return rebalance(std::move(node));
}

const AVLNode* AVLTree::findMin(const AVLNode* node) {
    const AVLNode* current = node;
    while (current && current->left) {
        current = current->left.get();
    }
    return current;
}

std::unique_ptr<AVLNode> AVLTree::removeHelper(std::unique_ptr<AVLNode> node,
                                               const std::string& courseNumber,
                                               bool& removed) {
    if (!node) {
        removed = false;
        return nullptr;
    }

    if (courseNumber < node->course.courseNumber) {
        node->left = removeHelper(std::move(node->left), courseNumber, removed);
    } else if (courseNumber > node->course.courseNumber) {
        node->right = removeHelper(std::move(node->right), courseNumber, removed);
    } else {
        // Target node identified
        removed = true;

        if (!node->left) {
            return std::move(node->right);
        } else if (!node->right) {
            return std::move(node->left);
        } else {
            // Node with two children: replace with in-order successor
            const AVLNode* successor = findMin(node->right.get());
            Course successorCourse = successor->course;
            node->course = successorCourse;
            bool dummy = false;
            node->right = removeHelper(std::move(node->right), successorCourse.courseNumber, dummy);
        }
    }

    return rebalance(std::move(node));
}

const AVLNode* AVLTree::searchHelper(const AVLNode* node, const std::string& courseNumber) const {
    if (!node) return nullptr;
    if (courseNumber == node->course.courseNumber) return node;
    if (courseNumber < node->course.courseNumber) {
        return searchHelper(node->left.get(), courseNumber);
    }
    return searchHelper(node->right.get(), courseNumber);
}

void AVLTree::inOrderHelper(const AVLNode* node, const std::function<void(const Course&)>& visitor) const {
    if (!node) return;
    inOrderHelper(node->left.get(), visitor);
    visitor(node->course);
    inOrderHelper(node->right.get(), visitor);
}

void AVLTree::preOrderHelper(const AVLNode* node,
                             const std::function<void(const Course&, int, int)>& visitor) const {
    if (!node) return;
    int balance = AVLNode::getHeight(node->left) - AVLNode::getHeight(node->right);
    visitor(node->course, node->height, balance);
    preOrderHelper(node->left.get(), visitor);
    preOrderHelper(node->right.get(), visitor);
}

void AVLTree::inOrderTraversal(const std::function<void(const Course&)>& visitor) const {
    inOrderHelper(root.get(), visitor);
}

void AVLTree::preOrderTraversal(const std::function<void(const Course&, int, int)>& visitor) const {
    preOrderHelper(root.get(), visitor);
}

void AVLTree::levelOrderTraversal(const std::function<void(const Course&, int)>& visitor) const {
    if (!root) return;

    std::queue<std::pair<const AVLNode*, int>> q;
    q.push({root.get(), 0});

    while (!q.empty()) {
        auto [current, level] = q.front();
        q.pop();

        visitor(current->course, level);

        if (current->left) q.push({current->left.get(), level + 1});
        if (current->right) q.push({current->right.get(), level + 1});
    }
}

std::vector<Course> AVLTree::getAllCoursesSorted() const {
    std::vector<Course> list;
    list.reserve(nodeCount);
    inOrderTraversal([&list](const Course& c) {
        list.push_back(c);
    });
    return list;
}

// ============================================================================
// Invariant Verification (Mathematical correctness)
// ============================================================================

bool AVLTree::checkInvariantsHelper(const AVLNode* node, int& computedHeight,
                                    const std::string* minKey, const std::string* maxKey,
                                    std::string& outError) const {
    if (!node) {
        computedHeight = 0;
        return true;
    }

    // 1. Verify BST Ordering Invariant: minKey < node->key < maxKey
    if (minKey && node->course.courseNumber <= *minKey) {
        outError = "BST Ordering Invariant Violated: Key " + node->course.courseNumber +
                   " is not greater than min bound " + *minKey;
        return false;
    }
    if (maxKey && node->course.courseNumber >= *maxKey) {
        outError = "BST Ordering Invariant Violated: Key " + node->course.courseNumber +
                   " is not less than max bound " + *maxKey;
        return false;
    }

    // 2. Recursively verify left and right subtrees
    int leftHeight = 0;
    int rightHeight = 0;

    if (!checkInvariantsHelper(node->left.get(), leftHeight, minKey, &(node->course.courseNumber), outError)) {
        return false;
    }
    if (!checkInvariantsHelper(node->right.get(), rightHeight, &(node->course.courseNumber), maxKey, outError)) {
        return false;
    }

    // 3. Verify Height Calculation Invariant
    computedHeight = 1 + std::max(leftHeight, rightHeight);
    if (node->height != computedHeight) {
        std::ostringstream oss;
        oss << "Height Invariant Violated at node " << node->course.courseNumber
            << ": stored height = " << node->height << ", computed height = " << computedHeight;
        outError = oss.str();
        return false;
    }

    // 4. Verify AVL Balance Factor Invariant: |leftHeight - rightHeight| <= 1
    int balance = leftHeight - rightHeight;
    if (balance < -1 || balance > 1) {
        std::ostringstream oss;
        oss << "AVL Balance Factor Invariant Violated at node " << node->course.courseNumber
            << ": balance factor = " << balance << " (leftHeight=" << leftHeight
            << ", rightHeight=" << rightHeight << ")";
        outError = oss.str();
        return false;
    }

    return true;
}

bool AVLTree::validateInvariants(std::string& outError) const {
    int height = 0;
    return checkInvariantsHelper(root.get(), height, nullptr, nullptr, outError);
}
