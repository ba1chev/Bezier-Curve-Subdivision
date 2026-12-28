#include <cmath>
#include <stdexcept>

#include "src/bezier/geometry/vector/Vector.h"


Vector::Vector(const double x, const double y, const double z) {
    this->x = x;
    this->y = y;
    this->z = z;
}

double Vector::getX() const {
    return this->x;
}

double Vector::getY() const {
    return this->y;
}

double Vector::getZ() const {
    return this->z;
}

double Vector::getLength() const {
    return std::sqrt(this->dot(*this));
}

Vector Vector::normalize() const {
    const double length = this->getLength();
    if (length == 0) {
        throw std::runtime_error("The zero vector has no direction");
    }
    return *this * (1 / length);
}

double Vector::dot(const Vector& other) const {
    return this->x * other.x + this->y * other.y + this->z * other.z;
}

Vector Vector::operator - (const Vector& other) const {
    return Vector(this->x - other.x, this->y - other.y, this->z - other.z);
}

Vector Vector::operator * (const double number) const {
    return Vector(this->x * number, this->y * number, this->z * number);
}
