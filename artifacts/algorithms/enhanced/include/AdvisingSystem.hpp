#pragma once

#include "AVLTree.hpp"
#include "CourseGraph.hpp"
#include <string>
#include <vector>

/**
 * @brief High-level Academic Advising System coordinating catalog storage and graph analysis.
 * 
 * Combines an AVLTree for logarithmic course lookup and sorted traversal with a CourseGraph
 * for prerequisite cycle detection and graduation sequence planning.
 */
class AdvisingSystem {
public:
    struct LoadReport {
        size_t totalProcessed = 0;
        size_t successfullyLoaded = 0;
        size_t duplicatesIgnored = 0;
        size_t malformedSkipped = 0;
        std::vector<std::string> warningMessages;
    };

    AdvisingSystem() = default;

    /**
     * @brief Ingests and parses an academic course catalog CSV file.
     */
    LoadReport loadFromCsv(const std::string& filename);

    /**
     * @brief Prints all courses in alphanumeric order with their titles.
     */
    void printCourseList(std::ostream& os = std::cout) const;

    /**
     * @brief Looks up a specific course and prints its details and prerequisites.
     */
    void printCourseDetails(const std::string& courseNumber, std::ostream& os = std::cout) const;

    /**
     * @brief Performs graph validation on the loaded catalog.
     */
    void printPrerequisiteValidation(std::ostream& os = std::cout) const;

    /**
     * @brief Computes and displays a recommended graduation completion order.
     */
    void printGraduationPlan(std::ostream& os = std::cout) const;

    /**
     * @brief Prints internal structural diagnostics, balance factor statistics, and rotation metrics.
     */
    void printTreeDiagnostics(std::ostream& os = std::cout) const;

    [[nodiscard]] const AVLTree& getCatalogTree() const noexcept { return catalogTree; }
    [[nodiscard]] const CourseGraph& getPrerequisiteGraph() const noexcept { return prerequisiteGraph; }

    [[nodiscard]] bool empty() const noexcept { return catalogTree.empty(); }
    [[nodiscard]] size_t size() const noexcept { return catalogTree.size(); }

    void clear();

private:
    AVLTree catalogTree;
    CourseGraph prerequisiteGraph;
};
