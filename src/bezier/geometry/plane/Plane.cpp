#include "src/bezier/geometry/plane/Plane.h"


Plane::Plane(const Point& point, const Vector& normal):
    point(point), normal(normal.normalize()) {}

const Vector& Plane::getNormal() const {
    return this->normal;
}

double Plane::getSignedDistance(const Point& other) const {
    return this->normal.dot(other - this->point);
}
