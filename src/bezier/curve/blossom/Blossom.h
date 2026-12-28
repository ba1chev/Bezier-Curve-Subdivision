#pragma once

#include <vector>
#include <cstddef>

#include "src/bezier/geometry/point/Point.h"


// the algorithm of de Casteljau with a different parameter on every step
class Blossom {
private:
    std::vector<Point> controlPoints;

public:
    explicit Blossom(const std::vector<Point>& controlPoints);

    // the number of the arguments is the degree of the curve
    // their order does not matter
    Point evaluate(const std::vector<double>& arguments) const;
    // the control points of the part of the curve between a and b
    // c(i) = b(a, ..., a, b, ..., b), where b is written i times
    std::vector<Point> getPolygon(const double a, const double b) const;
};
