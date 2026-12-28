#pragma once

#include <vector>

#include "src/bezier/geometry/point/Point.h"
#include "src/bezier/geometry/plane/Plane.h"


// the smallest box around some points with sides parallel to the axes
// it is a rectangle when all points are in the plane Oxy
class MinMaxBox {
private:
    Point min;
    Point max;

public:
    explicit MinMaxBox(const std::vector<Point>& points);

    const Point& getMin() const;
    const Point& getMax() const;
    double getDiagonal() const;
    // false only if the whole box is on one side of the plane
    bool isCrossedBy(const Plane& plane) const;
};
