#include <stdexcept>

#include "src/bezier/curve/casteljau_scheme/CasteljauScheme.h"


CasteljauScheme::CasteljauScheme(const std::vector<Point>& controlPoints, const double t) {
    if (controlPoints.empty()) {
        throw std::runtime_error("There are no control points");
    }

    const size_t degree = controlPoints.size() - 1;
    this->steps.push_back(controlPoints);
    for (size_t r = 1; r <= degree; r++) {
        const std::vector<Point>& previous = this->steps[r - 1];
        std::vector<Point> current;
        for (size_t i = 0; i <= degree - r; i++) {
            current.push_back(previous[i].interpolate(previous[i + 1], t));
        }
        this->steps.push_back(current);
    }
}

size_t CasteljauScheme::getDegree() const {
    return this->steps.size() - 1;
}

const std::vector<std::vector<Point>>& CasteljauScheme::getSteps() const {
    return this->steps;
}

const Point& CasteljauScheme::getCurvePoint() const {
    return this->steps.back()[0];
}

Vector CasteljauScheme::getDerivative() const {
    const size_t degree = this->getDegree();
    if (degree == 0) {
        return Vector();
    }
    const std::vector<Point>& last = this->steps[degree - 1];
    return (last[1] - last[0]) * degree;
}

std::vector<Point> CasteljauScheme::getLeftPolygon() const {
    std::vector<Point> polygon;
    for (size_t r = 0; r < this->steps.size(); r++) {
        polygon.push_back(this->steps[r].front());
    }
    return polygon;
}

std::vector<Point> CasteljauScheme::getRightPolygon() const {
    std::vector<Point> polygon;
    // starting from the point on the curve
    for (size_t r = this->steps.size(); r > 0; r--) {
        polygon.push_back(this->steps[r - 1].back());
    }
    return polygon;
}
