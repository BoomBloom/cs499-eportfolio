#include "AdvisingSystem.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <cmath>

AdvisingSystem::LoadReport AdvisingSystem::loadFromCsv(const std::string& filename) {
    LoadReport report;
    std::ifstream file(filename);

    if (!file.is_open()) {
        report.warningMessages.push_back("Error: Unable to open file \"" + filename + "\".");
        return report;
    }

    clear();
    std::string line;
    size_t lineNum = 0;
    std::vector<Course> loadedCourses;

    while (std::getline(file, line)) {
        lineNum++;
        line = StringUtils::trim(line);
        if (line.empty() || line[0] == '#') {
            continue; // Skip comments and empty rows
        }

        report.totalProcessed++;
        std::vector<std::string> tokens = StringUtils::parseCsvLine(line);

        if (tokens.size() < 2) {
            report.malformedSkipped++;
            report.warningMessages.push_back("Line " + std::to_string(lineNum) +
                                             ": Malformed record missing course name (" + line + ")");
            continue;
        }

        std::string courseId = StringUtils::toUpper(tokens[0]);
        std::string courseName = tokens[1];
        std::vector<std::string> prereqs;

        for (size_t i = 2; i < tokens.size(); ++i) {
            std::string prereq = StringUtils::toUpper(tokens[i]);
            if (!prereq.empty()) {
                prereqs.push_back(prereq);
            }
        }

        Course course(courseId, courseName, prereqs);
        if (catalogTree.insert(course)) {
            report.successfullyLoaded++;
            loadedCourses.push_back(course);
        } else {
            report.duplicatesIgnored++;
            report.warningMessages.push_back("Line " + std::to_string(lineNum) +
                                             ": Duplicate course identifier ignored (" + courseId + ")");
        }
    }

    file.close();

    // Reconstruct prerequisite graph with newly loaded courses
    prerequisiteGraph.buildGraph(loadedCourses);

    return report;
}

void AdvisingSystem::clear() {
    catalogTree.clear();
    prerequisiteGraph.clear();
}

void AdvisingSystem::printCourseList(std::ostream& os) const {
    if (catalogTree.empty()) {
        os << "No courses loaded. Please load a course schedule CSV first.\n";
        return;
    }

    os << "\n======================================================================\n";
    os << "                   ABCU COMPUTER SCIENCE COURSE SCHEDULE              \n";
    os << "======================================================================\n";
    os << std::left << std::setw(15) << "Course ID" << "Course Title\n";
    os << "----------------------------------------------------------------------\n";

    catalogTree.inOrderTraversal([&os](const Course& c) {
        os << std::left << std::setw(15) << c.courseNumber << c.courseName << "\n";
    });

    os << "======================================================================\n";
    os << "Total Courses: " << catalogTree.size() << "\n\n";
}

void AdvisingSystem::printCourseDetails(const std::string& courseNumber, std::ostream& os) const {
    std::string key = StringUtils::toUpper(StringUtils::trim(courseNumber));
    const Course* course = catalogTree.search(key);

    if (!course) {
        os << "Course \"" << key << "\" was not found in the catalog.\n";
        return;
    }

    os << "\n----------------------------------------------------------------------\n";
    os << "Course ID:    " << course->courseNumber << "\n";
    os << "Title:        " << course->courseName << "\n";

    if (course->prerequisites.empty()) {
        os << "Prerequisites: None\n";
    } else {
        os << "Prerequisites (" << course->prerequisites.size() << "):\n";
        for (const auto& prereqId : course->prerequisites) {
            const Course* prereqCourse = catalogTree.search(prereqId);
            os << "  - " << prereqId;
            if (prereqCourse) {
                os << " (" << prereqCourse->courseName << ")";
            } else {
                os << " [WARNING: Prerequisite not found in current catalog]";
            }
            os << "\n";
        }
    }

    // Dependent courses (courses that require this course)
    std::vector<std::string> dependents = prerequisiteGraph.getDependents(key);
    if (!dependents.empty()) {
        os << "Unlocks the Following Subsequent Courses:\n";
        for (const auto& depId : dependents) {
            const Course* depCourse = catalogTree.search(depId);
            os << "  * " << depId;
            if (depCourse) {
                os << " (" << depCourse->courseName << ")";
            }
            os << "\n";
        }
    }
    os << "----------------------------------------------------------------------\n\n";
}

void AdvisingSystem::printPrerequisiteValidation(std::ostream& os) const {
    if (catalogTree.empty()) {
        os << "Catalog is empty. Load courses first to validate prerequisites.\n";
        return;
    }

    os << "\n======================================================================\n";
    os << "               CURRICULUM PREREQUISITE GRAPH VALIDATION               \n";
    os << "======================================================================\n";

    auto result = prerequisiteGraph.validateGraph();

    if (result.isValid) {
        os << "[PASSED] Prerequisite Graph is a valid Directed Acyclic Graph (DAG).\n";
        os << "         No circular prerequisite deadlocks or missing courses detected.\n";
    } else {
        os << "[FAILED] Curriculum Validation Issues Detected:\n";

        if (!result.missingPrerequisites.empty()) {
            os << "\n  Missing Prerequisite References (" << result.missingPrerequisites.size() << "):\n";
            for (const auto& [courseId, prereq] : result.missingPrerequisites) {
                os << "    - Course " << courseId << " specifies prerequisite \""
                   << prereq << "\", which does not exist in catalog.\n";
            }
        }

        if (result.hasCycles) {
            os << "\n  Circular Prerequisite Dependencies Detected (" << result.detectedCycles.size() << "):\n";
            for (size_t i = 0; i < result.detectedCycles.size(); ++i) {
                os << "    Cycle " << (i + 1) << ": ";
                for (size_t j = 0; j < result.detectedCycles[i].size(); ++j) {
                    os << result.detectedCycles[i][j];
                    if (j + 1 < result.detectedCycles[i].size()) os << " -> ";
                }
                os << " (Academic Deadlock: Neither course can be completed first)\n";
            }
        }
    }
    os << "======================================================================\n\n";
}

void AdvisingSystem::printGraduationPlan(std::ostream& os) const {
    if (catalogTree.empty()) {
        os << "Catalog is empty. Please load courses first.\n";
        return;
    }

    std::vector<std::string> sequence;
    bool success = prerequisiteGraph.topologicalSort(sequence);

    os << "\n======================================================================\n";
    os << "             RECOMMENDED DEGREE GRADUATION PATHWAY (TOPOLOGICAL SORT) \n";
    os << "======================================================================\n";

    if (!success) {
        os << "ERROR: Cannot generate graduation pathway because circular prerequisite\n"
           << "dependencies exist in the curriculum. Please resolve circularities first.\n";
        os << "======================================================================\n\n";
        return;
    }

    os << "The following completion order guarantees that all course prerequisites\n"
       << "are satisfied prior to taking subsequent advanced coursework:\n\n";

    for (size_t i = 0; i < sequence.size(); ++i) {
        const Course* c = catalogTree.search(sequence[i]);
        os << "Step " << std::setw(2) << std::right << (i + 1) << ": "
           << std::setw(10) << std::left << sequence[i];
        if (c) {
            os << c->courseName;
            if (!c->prerequisites.empty()) {
                os << " [Prereqs: ";
                for (size_t p = 0; p < c->prerequisites.size(); ++p) {
                    if (p > 0) os << ", ";
                    os << c->prerequisites[p];
                }
                os << "]";
            } else {
                os << " [Foundational: No Prereqs]";
            }
        }
        os << "\n";
    }
    os << "======================================================================\n\n";
}

void AdvisingSystem::printTreeDiagnostics(std::ostream& os) const {
    os << "\n======================================================================\n";
    os << "               AVL TREE STRUCTURAL DIAGNOSTICS & TELEMETRY            \n";
    os << "======================================================================\n";

    size_t count = catalogTree.size();
    int height = catalogTree.getHeight();
    int rootBalance = catalogTree.getRootBalanceFactor();
    const auto& telemetry = catalogTree.getTelemetry();

    // Theoretical bounds for AVL trees:
    // Minimum height: ceil(log2(n + 1))
    // Maximum height: floor(1.4404 * log2(n + 2) - 0.3277)
    double minHeight = count > 0 ? std::ceil(std::log2(static_cast<double>(count + 1))) : 0.0;
    double maxHeight = count > 0 ? std::floor(1.4404 * std::log2(static_cast<double>(count + 2)) - 0.3277) : 0.0;

    os << "Total Courses (Nodes):        " << count << "\n";
    os << "Current AVL Tree Height:       " << height << "\n";
    os << "Theoretical Min Height (log2): " << static_cast<int>(minHeight) << "\n";
    os << "Theoretical Max AVL Height:    " << static_cast<int>(maxHeight) << "\n";
    os << "Root Balance Factor:          " << rootBalance << " (in [-1, 1])\n";
    os << "Single Rotations (LL / RR):   " << telemetry.singleRotations << "\n";
    os << "Double Rotations (LR / RL):   " << telemetry.doubleRotations << "\n";
    os << "Total Rotations Performed:    " << telemetry.totalRotations() << "\n";

    std::string invariantError;
    bool invariantsValid = catalogTree.validateInvariants(invariantError);

    os << "AVL & BST Invariants Status:  "
       << (invariantsValid ? "[VALIDATED PERFECT: All |BF| <= 1, Keys Sorted]"
                           : "[FAILED: " + invariantError + "]")
       << "\n";

    os << "======================================================================\n\n";
}
