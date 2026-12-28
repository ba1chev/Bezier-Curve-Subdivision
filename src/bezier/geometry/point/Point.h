#pragma once

#include "src/bezier/geometry/vector/Vector.h"


// a place in the space, z is zero for the points in the plane
// two points cannot be added, only their affine combinations are points
class Point {
private:
    double x = 0;
    double y = 0;
    double z = 0;

public:
    Point() = default;
    Point(const double x, const double y, const double z = 0);

    double getX() const;
    double getY() const;
    double getZ() const;

    double getDistance(const Point& other) const;
    // (1 - t) * this + t * other
    Point interpolate(const Point& other, const double t) const;

    // the vector from the other point to this one
    Vector operator - (const Point& other) const;
    Point operator + (const Vector& vector) const;
};
