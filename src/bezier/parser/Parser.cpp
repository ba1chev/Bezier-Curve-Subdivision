#include <cmath>
#include <sstream>
#include <stdexcept>

#include "src/bezier/parser/Parser.h"
#include "src/bezier/command/curve_command/CurveCommand.h"
#include "src/bezier/command/split_command/SplitCommand.h"
#include "src/bezier/command/refine_command/RefineCommand.h"
#include "src/bezier/command/interval_command/IntervalCommand.h"
#include "src/bezier/command/intersect_command/IntersectCommand.h"


// binomial coefficients of a higher degree make the curve impossible to control
static const size_t MAX_POINTS_COUNT = 32;
static const size_t MAX_CURVE_POINTS_COUNT = 10000;


Parser::Parser(std::istream& is): is(is) {
    if (!is) {
        throw std::runtime_error("Cannot read the points");
    }
}

Program Parser::parse() {
    std::vector<std::string> words;
    if (!this->readRow(words)) {
        throw std::runtime_error("There is no command");
    }
    std::unique_ptr<CommandBase> command = this->parseCommand(words);

    std::vector<Point> points;
    while (this->readRow(words)) {
        points.push_back(this->parsePoint(words));
        if (points.size() > MAX_POINTS_COUNT) {
            throw this->createError("Too many control points");
        }
    }
    return Program(std::move(command), BezierCurve(points));
}

bool Parser::readRow(std::vector<std::string>& words) {
    std::string text;
    while (std::getline(this->is, text)) {
        this->row += 1;
        words.clear();
        std::istringstream iss(text.substr(0, text.find("//")));
        std::string word;
        while (iss >> word) {
            words.push_back(word);
        }
        if (!words.empty()) {
            return true;
        }
    }
    return false;
}

std::runtime_error Parser::createError(const std::string& message) const {
    return std::runtime_error(message + " at row " + std::to_string(this->row));
}

double Parser::parseNumber(const std::string& word) const {
    std::istringstream iss(word);
    double number = 0;
    // nothing can be left after the number
    if (!(iss >> number) || iss.peek() != EOF || !std::isfinite(number)) {
        throw this->createError("Invalid number '" + word + "'");
    }
    return number;
}

size_t Parser::parseSize(const std::string& word) const {
    const double number = this->parseNumber(word);
    if (number < 0 || number > MAX_CURVE_POINTS_COUNT || number != std::floor(number)) {
        throw this->createError("Invalid count '" + word + "'");
    }
    return size_t(number);
}

std::unique_ptr<CommandBase> Parser::parseCommand(const std::vector<std::string>& words) const {
    const std::string& name = words[0];
    const size_t argumentsCount = words.size() - 1;

    if (name == "curve" && argumentsCount == 1) {
        return std::make_unique<CurveCommand>(this->parseSize(words[1]));
    }
    if (name == "split" && argumentsCount == 1) {
        return std::make_unique<SplitCommand>(this->parseNumber(words[1]));
    }
    if (name == "refine" && argumentsCount == 1) {
        return std::make_unique<RefineCommand>(this->parseSize(words[1]));
    }
    if (name == "interval" && argumentsCount == 2) {
        return std::make_unique<IntervalCommand>(this->parseNumber(words[1]),
            this->parseNumber(words[2]));
    }
    if (name == "intersect" && argumentsCount == 7) {
        const Point point(this->parseNumber(words[1]),
            this->parseNumber(words[2]), this->parseNumber(words[3]));
        const Vector normal(this->parseNumber(words[4]),
            this->parseNumber(words[5]), this->parseNumber(words[6]));
        return std::make_unique<IntersectCommand>(Plane(point, normal),
            this->parseNumber(words[7]));
    }
    throw this->createError("Unknown command '" + name + "' with " +
        std::to_string(argumentsCount) + " arguments");
}

Point Parser::parsePoint(const std::vector<std::string>& words) const {
    if (words.size() == 2) {
        return Point(this->parseNumber(words[0]), this->parseNumber(words[1]));
    }
    if (words.size() == 3) {
        return Point(this->parseNumber(words[0]),
            this->parseNumber(words[1]), this->parseNumber(words[2]));
    }
    throw this->createError("A point must have two or three coordinates");
}
