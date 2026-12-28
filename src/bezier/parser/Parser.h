#pragma once

#include <memory>
#include <string>
#include <vector>
#include <cstddef>
#include <iostream>

#include "src/bezier/program/Program.h"
#include "src/bezier/geometry/point/Point.h"
#include "src/bezier/command/CommandBase.h"


// the first row is a command with its arguments
// every other row is a control point with two or three coordinates
// everything after // is a comment
class Parser {
private:
    std::istream& is;
    // the number of the last read row
    size_t row = 0;

    // skipping the empty rows, false if there are no more
    bool readRow(std::vector<std::string>& words);
    std::runtime_error createError(const std::string& message) const;

    double parseNumber(const std::string& word) const;
    // a whole number which is not negative
    size_t parseSize(const std::string& word) const;
    std::unique_ptr<CommandBase> parseCommand(const std::vector<std::string>& words) const;
    Point parsePoint(const std::vector<std::string>& words) const;

public:
    explicit Parser(std::istream& is);

    Program parse();
};
