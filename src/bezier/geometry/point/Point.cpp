#include "src/bezier/geometry/point/Point.h"


Point::Point(const double x, const double y, const double z) {
    this->x = x;
    this->y = y;
    this->z = z;
}

double Point::getX() const {
    return this->x;
}

double Point::getY() const {
    return this->y;
}

double Point::getZ() const {
    return this->z;
}

double Point::getDistance(const Point& other) const {
    return (*this - other).getLength();
}

Point Point::interpolate(const Point& other, const double t) const {
    // both products are needed, so t = 1 gives exactly the other point
    return Point((1 - t) * this->x + t * other.x,
        (1 - t) * this->y + t * other.y,
        (1 - t) * this->z + t * other.z);
}

Vector Point::operator - (const Point& other) const {
    return Vector(this->x - other.x, this->y - other.y, this->z - other.z);
}

Point Point::operator + (const Vector& vector) const {
    return Point(this->x + vector.getX(),
        this->y + vector.getY(), this->z + vector.getZ());
}
