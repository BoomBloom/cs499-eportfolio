#pragma once

#include "Course.hpp"
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <string>

/**
 * @brief Directed Acyclic Graph (DAG) representing course prerequisite dependencies.
 * 
 * Provides cycle detection algorithms (DFS 3-color cycle detection) and topological
 * sorting (Kahn's algorithm / indegree BFS) to validate curriculum consistency,
 * detect circular prerequisite deadlocks, identify missing course references, and
 * generate valid academic graduation sequences.
 */
class CourseGraph {
public:
    enum class NodeColor {
        WHITE, // Unvisited
        GRAY,  // Active in recursion stack (back-edge detector)
        BLACK  // Fully processed
    };

    struct ValidationResult {
        bool isValid = true;
        bool hasCycles = false;
        std::vector<std::vector<std::string>> detectedCycles;
        std::vector<std::pair<std::string, std::string>> missingPrerequisites; // <course, missingPrereq>
    };

    CourseGraph() = default;

    /**
     * @brief Adds a course and its prerequisite dependencies to the graph.
     */
    void addCourse(const Course& course);

    /**
     * @brief Builds the dependency graph from a collection of courses.
     */
    void buildGraph(const std::vector<Course>& courses);

    /**
     * @brief Clears all graph data structures.
     */
    void clear();

    /**
     * @brief Validates the catalog for prerequisite integrity and circular dependencies.
     */
    [[nodiscard]] ValidationResult validateGraph() const;

    /**
     * @brief Performs topological sorting to compute a valid course completion order.
     * @param outOrder Populated with course IDs ordered from foundational to advanced.
     * @return true if topological sort succeeds (graph is a DAG), false if cycle detected.
     */
    bool topologicalSort(std::vector<std::string>& outOrder) const;

    /**
     * @brief Retrieves the direct prerequisites for a given course.
     */
    [[nodiscard]] std::vector<std::string> getPrerequisites(const std::string& courseNumber) const;

    /**
     * @brief Retrieves all courses that depend on the given course as a prerequisite.
     */
    [[nodiscard]] std::vector<std::string> getDependents(const std::string& courseNumber) const;

    [[nodiscard]] size_t vertexCount() const noexcept { return adjacencyList.size(); }

private:
    // courseId -> list of prerequisites (direct dependencies)
    std::unordered_map<std::string, std::vector<std::string>> adjacencyList;
    
    // courseId -> list of courses that require this course (reverse dependencies)
    std::unordered_map<std::string, std::vector<std::string>> reverseAdjacency;

    // Set of all recognized course IDs in catalog
    std::unordered_set<std::string> catalogKeys;

    bool detectCycleDfs(const std::string& current,
                        std::unordered_map<std::string, NodeColor>& color,
                        std::vector<std::string>& currentPath,
                        std::vector<std::vector<std::string>>& detectedCycles) const;
};
