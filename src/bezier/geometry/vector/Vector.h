#pragma once


// a direction with a length, it has no place in the space
class Vector {
private:
    double x = 0;
    double y = 0;
    double z = 0;

public:
    Vector() = default;
    Vector(const double x, const double y, const double z);

    double getX() const;
    double getY() const;
    double getZ() const;

    double getLength() const;
    // the same direction with length 1
    Vector normalize() const;
    double dot(const Vector& other) const;

    Vector operator - (const Vector& other) const;
    Vector operator * (const double number) const;
};
