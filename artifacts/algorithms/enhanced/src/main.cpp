#include "AdvisingSystem.hpp"
#include "Benchmark.hpp"
#include <iostream>
#include <string>
#include <limits>

void displayMenu() {
    std::cout << "\n============================================================\n";
    std::cout << "  ABCU ADVISING ASSISTANCE SYSTEM - AVL TREE ENHANCEMENT    \n";
    std::cout << "============================================================\n";
    std::cout << "  1. Load Course Catalog from CSV File\n";
    std::cout << "  2. Print Course List (Alphanumerically Sorted)\n";
    std::cout << "  3. Print Course Details and Prerequisites\n";
    std::cout << "  4. Validate Curriculum Graph (Cycle & Missing Detection)\n";
    std::cout << "  5. Print Recommended Graduation Plan (Topological Sort)\n";
    std::cout << "  6. Display AVL Structural Diagnostics & Rotation Telemetry\n";
    std::cout << "  7. Run Empirical Performance Benchmark (BST vs AVL)\n";
    std::cout << "  9. Exit Program\n";
    std::cout << "============================================================\n";
    std::cout << "Enter selection [1-9]: ";
}

int main() {
    AdvisingSystem system;
    int choice = 0;

    std::cout << "============================================================\n";
    std::cout << "Welcome to the ABCU Advising Assistance Program.\n";
    std::cout << "Engineered for CS 499: Computer Science Capstone\n";
    std::cout << "Southern New Hampshire University\n";
    std::cout << "============================================================\n";

    while (choice != 9) {
        displayMenu();

        if (!(std::cin >> choice)) {
            std::cin.clear();
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
            std::cout << "Invalid input. Please enter a valid menu number.\n";
            continue;
        }
        std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');

        switch (choice) {
            case 1: {
                std::cout << "Enter CSV filename (or press Enter for 'data/courses.csv'): ";
                std::string filename;
                std::getline(std::cin, filename);
                filename = StringUtils::trim(filename);
                if (filename.empty()) {
                    filename = "data/courses.csv";
                }

                std::cout << "Loading courses from \"" << filename << "\"...\n";
                auto report = system.loadFromCsv(filename);

                std::cout << "Loading Complete:\n";
                std::cout << "  * Records Processed:   " << report.totalProcessed << "\n";
                std::cout << "  * Successfully Loaded: " << report.successfullyLoaded << "\n";
                std::cout << "  * Duplicates Skipped:  " << report.duplicatesIgnored << "\n";
                std::cout << "  * Malformed Skipped:   " << report.malformedSkipped << "\n";

                if (!report.warningMessages.empty()) {
                    std::cout << "Warnings/Diagnostics:\n";
                    for (const auto& msg : report.warningMessages) {
                        std::cout << "    [!] " << msg << "\n";
                    }
                }
                break;
            }

            case 2: {
                system.printCourseList(std::cout);
                break;
            }

            case 3: {
                if (system.empty()) {
                    std::cout << "No courses loaded. Please load course data (Option 1) first.\n";
                    break;
                }
                std::cout << "Enter course number to search (e.g., CS300, MATH201): ";
                std::string courseId;
                std::getline(std::cin, courseId);
                system.printCourseDetails(courseId, std::cout);
                break;
            }

            case 4: {
                system.printPrerequisiteValidation(std::cout);
                break;
            }

            case 5: {
                system.printGraduationPlan(std::cout);
                break;
            }

            case 6: {
                system.printTreeDiagnostics(std::cout);
                break;
            }

            case 7: {
                std::cout << "\nExecuting Empirical Benchmark Suite across 1,000 to 50,000 items...\n";
                std::cout << "This will run trials on sorted and randomized datasets to benchmark\n";
                std::cout << "naive BST degeneration vs. logarithmic AVL tree performance.\n";
                std::cout << "Please wait...\n";

                auto results = Benchmark::runComprehensiveSuite();
                Benchmark::printResultsTable(results, std::cout);
                break;
            }

            case 9: {
                std::cout << "\nThank you for using the ABCU Advising Assistance Program. Goodbye!\n";
                break;
            }

            default: {
                std::cout << "\nOption " << choice << " is not recognized. Please choose from the menu.\n";
                break;
            }
        }
    }

    return 0;
}
