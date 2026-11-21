#pragma once

#include <string>
#include <vector>
#include <iostream>
#include <algorithm>
#include <sstream>

/**
 * @brief Represents an academic course within the ABCU advising system.
 * 
 * Contains the course identifier, human-readable title, and a vector of
 * required prerequisite course identifiers. Provides comparison operators
 * to enable direct key-based ordering within binary search trees.
 */
struct Course {
    std::string courseNumber;
    std::string courseName;
    std::vector<std::string> prerequisites;

    Course() = default;

    Course(std::string number, std::string name, std::vector<std::string> prereqs = {})
        : courseNumber(std::move(number)),
          courseName(std::move(name)),
          prerequisites(std::move(prereqs)) {}

    // Key comparison operators based on courseNumber
    bool operator<(const Course& other) const {
        return courseNumber < other.courseNumber;
    }

    bool operator>(const Course& other) const {
        return courseNumber > other.courseNumber;
    }

    bool operator==(const Course& other) const {
        return courseNumber == other.courseNumber;
    }

    bool operator!=(const Course& other) const {
        return courseNumber != other.courseNumber;
    }

    /**
     * @brief String representation of the course.
     */
    [[nodiscard]] std::string toString() const {
        std::ostringstream oss;
        oss << courseNumber << ", " << courseName;
        return oss.str();
    }
};

/**
 * @brief Utility namespace for string manipulation and CSV parsing.
 */
namespace StringUtils {
    /**
     * @brief Trims leading and trailing whitespace characters.
     */
    inline std::string trim(const std::string& str) {
        const size_t start = str.find_first_not_of(" \t\r\n\f\v");
        if (start == std::string::npos) return "";
        const size_t end = str.find_last_not_of(" \t\r\n\f\v");
        return str.substr(start, end - start + 1);
    }

    /**
     * @brief Converts a string to uppercase for case-insensitive course lookups.
     */
    inline std::string toUpper(const std::string& str) {
        std::string upper = str;
        std::transform(upper.begin(), upper.end(), upper.begin(),
                       [](unsigned char c) { return static_cast<char>(std::toupper(c)); });
        return upper;
    }

    /**
     * @brief Splits a CSV line into tokens, respecting quotes if present.
     */
    inline std::vector<std::string> parseCsvLine(const std::string& line) {
        std::vector<std::string> tokens;
        std::string current;
        bool inQuotes = false;

        for (size_t i = 0; i < line.size(); ++i) {
            char c = line[i];
            if (c == '"') {
                inQuotes = !inQuotes;
            } else if (c == ',' && !inQuotes) {
                tokens.push_back(trim(current));
                current.clear();
            } else {
                current += c;
            }
        }
        tokens.push_back(trim(current));
        return tokens;
    }
}
