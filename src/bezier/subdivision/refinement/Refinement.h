#pragma once

#include <vector>
#include <cstddef>

#include "src/bezier/curve/BezierCurve.h"


// splitting the curve in the middle, then its two halves and so on
// the polygons of the parts go very fast to the curve
class Refinement {
private:
    // from the start of the curve to its end, 2^level parts
    std::vector<BezierCurve> parts;
    size_t level = 0;

public:
    explicit Refinement(const BezierCurve& curve);

    // one more level
    void refine();

    size_t getLevel() const;
    const std::vector<BezierCurve>& getParts() const;
    // the biggest distance between a control point b(i)
    // and the point of its part for the parameter i / n
    double getDistance() const;
    // the biggest length of b(i + 2) - 2 * b(i + 1) + b(i)
    // every level makes it at least 4 times smaller
    double getSecondDifference() const;
};
