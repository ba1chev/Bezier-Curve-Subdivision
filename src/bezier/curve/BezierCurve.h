#pragma once

#include <vector>
#include <cstddef>
#include <utility>

#include "src/bezier/geometry/point/Point.h"
#include "src/bezier/geometry/min_max_box/MinMaxBox.h"


// defined for parameters between 0 and 1
class BezierCurve {
private:
    std::vector<Point> controlPoints;

public:
    explicit BezierCurve(const std::vector<Point>& controlPoints);

    size_t getDegree() const;
    const std::vector<Point>& getControlPoints() const;
    // the curve is always inside of it
    MinMaxBox getMinMaxBox() const;

    // everything below uses the algorithm of de Casteljau
    Point evaluate(const double t) const;
    // points for equal steps of the parameter, with both ends
    std::vector<Point> getPoints(const size_t count) const;
    // the parts for [0, c] and [c, 1]
    std::pair<BezierCurve, BezierCurve> split(const double c) const;
    // the part for [a, b]
    BezierCurve cut(const double a, const double b) const;
};
