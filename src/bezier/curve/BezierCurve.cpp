#include <stdexcept>

#include "src/bezier/curve/BezierCurve.h"
#include "src/bezier/curve/blossom/Blossom.h"
#include "src/bezier/curve/casteljau_scheme/CasteljauScheme.h"


static void checkParameter(const double t) {
    // written in this way so it also catches a value which is not a number
    if (!(t >= 0 && t <= 1)) {
        throw std::runtime_error("The parameter must be between 0 and 1");
    }
}


BezierCurve::BezierCurve(const std::vector<Point>& controlPoints) {
    if (controlPoints.size() < 2) {
        throw std::runtime_error("The curve needs at least two control points");
    }
    this->controlPoints = controlPoints;
}

size_t BezierCurve::getDegree() const {
    return this->controlPoints.size() - 1;
}

const std::vector<Point>& BezierCurve::getControlPoints() const {
    return this->controlPoints;
}

MinMaxBox BezierCurve::getMinMaxBox() const {
    return MinMaxBox(this->controlPoints);
}

Point BezierCurve::evaluate(const double t) const {
    checkParameter(t);
    return CasteljauScheme(this->controlPoints, t).getCurvePoint();
}

std::vector<Point> BezierCurve::getPoints(const size_t count) const {
    if (count < 2) {
        throw std::runtime_error("At least two points are needed");
    }
    std::vector<Point> points;
    for (size_t i = 0; i < count; i++) {
        points.push_back(this->evaluate(double(i) / (count - 1)));
    }
    return points;
}

std::pair<BezierCurve, BezierCurve> BezierCurve::split(const double c) const {
    checkParameter(c);
    const CasteljauScheme scheme(this->controlPoints, c);
    return {BezierCurve(scheme.getLeftPolygon()), BezierCurve(scheme.getRightPolygon())};
}

BezierCurve BezierCurve::cut(const double a, const double b) const {
    checkParameter(a);
    checkParameter(b);
    if (a >= b) {
        throw std::runtime_error("The interval must start before its end");
    }
    return BezierCurve(Blossom(this->controlPoints).getPolygon(a, b));
}
