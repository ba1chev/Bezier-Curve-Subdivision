#include <cmath>
#include <algorithm>
#include <stdexcept>

#include "src/bezier/geometry/min_max_box/MinMaxBox.h"


// a point on the wall of the box can be moved outside by the rounding
static const double ROUNDING_ERROR = 1e-12;


MinMaxBox::MinMaxBox(const std::vector<Point>& points) {
    if (points.empty()) {
        throw std::runtime_error("There are no points for the box");
    }

    this->min = points[0];
    this->max = points[0];
    for (size_t i = 1; i < points.size(); i++) {
        this->min = Point(std::min(this->min.getX(), points[i].getX()),
            std::min(this->min.getY(), points[i].getY()),
            std::min(this->min.getZ(), points[i].getZ()));
        this->max = Point(std::max(this->max.getX(), points[i].getX()),
            std::max(this->max.getY(), points[i].getY()),
            std::max(this->max.getZ(), points[i].getZ()));
    }
}

const Point& MinMaxBox::getMin() const {
    return this->min;
}

const Point& MinMaxBox::getMax() const {
    return this->max;
}

double MinMaxBox::getDiagonal() const {
    return this->min.getDistance(this->max);
}

bool MinMaxBox::isCrossedBy(const Plane& plane) const {
    const Point center = this->min.interpolate(this->max, 0.5);
    const Vector half = (this->max - this->min) * 0.5;
    const Vector& normal = plane.getNormal();
    // how far from the center the corners go in the direction of the normal
    const double radius = half.getX() * std::abs(normal.getX()) +
        half.getY() * std::abs(normal.getY()) +
        half.getZ() * std::abs(normal.getZ());
    return std::abs(plane.getSignedDistance(center)) <= radius + ROUNDING_ERROR;
}
