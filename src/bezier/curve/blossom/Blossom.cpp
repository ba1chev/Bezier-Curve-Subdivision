#include <string>
#include <algorithm>
#include <stdexcept>

#include "src/bezier/curve/blossom/Blossom.h"


Blossom::Blossom(const std::vector<Point>& controlPoints) {
    if (controlPoints.empty()) {
        throw std::runtime_error("There are no control points");
    }
    this->controlPoints = controlPoints;
}

Point Blossom::evaluate(const std::vector<double>& arguments) const {
    const size_t degree = this->controlPoints.size() - 1;
    if (arguments.size() != degree) {
        throw std::runtime_error("The blossom needs " +
            std::to_string(degree) + " arguments");
    }

    // only the last step is needed, so every step is written over the previous
    std::vector<Point> points = this->controlPoints;
    for (size_t r = 1; r <= degree; r++) {
        for (size_t i = 0; i <= degree - r; i++) {
            points[i] = points[i].interpolate(points[i + 1], arguments[r - 1]);
        }
    }
    return points[0];
}

std::vector<Point> Blossom::getPolygon(const double a, const double b) const {
    const size_t degree = this->controlPoints.size() - 1;
    std::vector<Point> polygon;
    for (size_t i = 0; i <= degree; i++) {
        std::vector<double> arguments(degree, a);
        std::fill(arguments.end() - i, arguments.end(), b);
        polygon.push_back(this->evaluate(arguments));
    }
    return polygon;
}
