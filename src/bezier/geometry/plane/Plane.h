#pragma once

#include "src/bezier/geometry/point/Point.h"
#include "src/bezier/geometry/vector/Vector.h"


// a line in 2D is the plane which contains it and is parallel to Oz
class Plane {
private:
    Point point;
    // always with length 1
    Vector normal;

public:
    Plane(const Point& point, const Vector& normal);

    const Vector& getNormal() const;
    // negative on the one side of the plane and positive on the other
    double getSignedDistance(const Point& other) const;
};
