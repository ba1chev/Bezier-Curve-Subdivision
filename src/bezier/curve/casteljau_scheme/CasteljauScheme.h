#pragma once

#include <vector>
#include <cstddef>

#include "src/bezier/geometry/point/Point.h"
#include "src/bezier/geometry/vector/Vector.h"


// the triangular scheme with all points made by the algorithm of de Casteljau
// b(r, i) = (1 - t) * b(r - 1, i) + t * b(r - 1, i + 1)
class CasteljauScheme {
private:
    // steps[r][i] is the point b(r, i), steps[0] are the control points
    std::vector<std::vector<Point>> steps;

public:
    CasteljauScheme(const std::vector<Point>& controlPoints, const double t);

    size_t getDegree() const;
    const std::vector<std::vector<Point>>& getSteps() const;

    // the last point b(n, 0), it is on the curve
    const Point& getCurvePoint() const;
    // the first derivative of the curve in the same point
    Vector getDerivative() const;

    // subdivision: the control points of the two parts of the curve
    // are already in the scheme, on its two sides
    // b(0, 0), b(1, 0), ..., b(n, 0)
    std::vector<Point> getLeftPolygon() const;
    // b(n, 0), b(n - 1, 1), ..., b(0, n)
    std::vector<Point> getRightPolygon() const;
};
