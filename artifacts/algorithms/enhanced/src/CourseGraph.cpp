#include "CourseGraph.hpp"
#include <queue>
#include <algorithm>

void CourseGraph::addCourse(const Course& course) {
    catalogKeys.insert(course.courseNumber);
    adjacencyList[course.courseNumber] = course.prerequisites;

    for (const auto& prereq : course.prerequisites) {
        reverseAdjacency[prereq].push_back(course.courseNumber);
    }
}

void CourseGraph::buildGraph(const std::vector<Course>& courses) {
    clear();
    for (const auto& course : courses) {
        addCourse(course);
    }
}

void CourseGraph::clear() {
    adjacencyList.clear();
    reverseAdjacency.clear();
    catalogKeys.clear();
}

std::vector<std::string> CourseGraph::getPrerequisites(const std::string& courseNumber) const {
    auto it = adjacencyList.find(courseNumber);
    if (it != adjacencyList.end()) {
        return it->second;
    }
    return {};
}

std::vector<std::string> CourseGraph::getDependents(const std::string& courseNumber) const {
    auto it = reverseAdjacency.find(courseNumber);
    if (it != reverseAdjacency.end()) {
        return it->second;
    }
    return {};
}

bool CourseGraph::detectCycleDfs(const std::string& current,
                                 std::unordered_map<std::string, NodeColor>& color,
                                 std::vector<std::string>& currentPath,
                                 std::vector<std::vector<std::string>>& detectedCycles) const {
    color[current] = NodeColor::GRAY;
    currentPath.push_back(current);

    auto it = adjacencyList.find(current);
    if (it != adjacencyList.end()) {
        for (const auto& prereq : it->second) {
            // Skip missing prerequisites during cycle traversal
            if (catalogKeys.find(prereq) == catalogKeys.end()) {
                continue;
            }

            if (color[prereq] == NodeColor::GRAY) {
                // Back-edge detected: cycle exists!
                std::vector<std::string> cycle;
                auto cycleStart = std::find(currentPath.begin(), currentPath.end(), prereq);
                if (cycleStart != currentPath.end()) {
                    cycle.assign(cycleStart, currentPath.end());
                    cycle.push_back(prereq);
                } else {
                    cycle = {current, prereq};
                }
                detectedCycles.push_back(cycle);
            } else if (color[prereq] == NodeColor::WHITE) {
                detectCycleDfs(prereq, color, currentPath, detectedCycles);
            }
        }
    }

    currentPath.pop_back();
    color[current] = NodeColor::BLACK;
    return !detectedCycles.empty();
}

CourseGraph::ValidationResult CourseGraph::validateGraph() const {
    ValidationResult result;

    // 1. Detect missing prerequisite references
    for (const auto& [courseId, prereqs] : adjacencyList) {
        for (const auto& prereq : prereqs) {
            if (catalogKeys.find(prereq) == catalogKeys.end()) {
                result.missingPrerequisites.push_back({courseId, prereq});
                result.isValid = false;
            }
        }
    }

    // 2. Detect circular dependencies using DFS 3-Coloring
    std::unordered_map<std::string, NodeColor> color;
    for (const auto& key : catalogKeys) {
        color[key] = NodeColor::WHITE;
    }

    std::vector<std::string> currentPath;
    for (const auto& key : catalogKeys) {
        if (color[key] == NodeColor::WHITE) {
            detectCycleDfs(key, color, currentPath, result.detectedCycles);
        }
    }

    if (!result.detectedCycles.empty()) {
        result.hasCycles = true;
        result.isValid = false;
    }

    return result;
}

bool CourseGraph::topologicalSort(std::vector<std::string>& outOrder) const {
    outOrder.clear();

    // In a curriculum graph: prereq -> course (prereq enables course)
    // Indegree = number of prerequisites that must be taken before this course
    std::unordered_map<std::string, int> inDegree;
    for (const auto& key : catalogKeys) {
        inDegree[key] = 0;
    }

    for (const auto& [courseId, prereqs] : adjacencyList) {
        for (const auto& prereq : prereqs) {
            if (catalogKeys.find(prereq) != catalogKeys.end()) {
                inDegree[courseId]++;
            }
        }
    }

    // Min-priority queue or sorted queue for deterministic, predictable ordering
    // Prioritize foundational courses with 0 prerequisites
    std::queue<std::string> zeroInDegreeQueue;
    std::vector<std::string> initialCourses;
    for (const auto& [courseId, deg] : inDegree) {
        if (deg == 0) {
            initialCourses.push_back(courseId);
        }
    }
    std::sort(initialCourses.begin(), initialCourses.end());
    for (const auto& courseId : initialCourses) {
        zeroInDegreeQueue.push(courseId);
    }

    while (!zeroInDegreeQueue.empty()) {
        std::string current = zeroInDegreeQueue.front();
        zeroInDegreeQueue.pop();
        outOrder.push_back(current);

        // For each course that requires 'current', decrement its unsatisfied prerequisite count
        auto it = reverseAdjacency.find(current);
        if (it != reverseAdjacency.end()) {
            std::vector<std::string> newlyAvailable;
            for (const auto& dependent : it->second) {
                if (inDegree.find(dependent) != inDegree.end()) {
                    inDegree[dependent]--;
                    if (inDegree[dependent] == 0) {
                        newlyAvailable.push_back(dependent);
                    }
                }
            }
            std::sort(newlyAvailable.begin(), newlyAvailable.end());
            for (const auto& dep : newlyAvailable) {
                zeroInDegreeQueue.push(dep);
            }
        }
    }

    // If topological sort includes all catalog vertices, graph is a valid DAG
    return outOrder.size() == catalogKeys.size();
}
