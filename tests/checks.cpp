#include <cmath>
#include <random>
#include <string>
#include <vector>
#include <iostream>
#include <algorithm>

#include "src/bezier/curve/BezierCurve.h"
#include "src/bezier/curve/blossom/Blossom.h"
#include "src/bezier/subdivision/refinement/Refinement.h"
#include "src/bezier/curve/casteljau_scheme/CasteljauScheme.h"
#include "src/bezier/subdivision/plane_intersection/PlaneIntersection.h"


// checks what is proven in the documentation with many random curves

static const double MAX_ERROR = 1e-9;
static const size_t CURVES_COUNT = 500;
static const size_t MAX_DEGREE = 9;

static size_t failedCount = 0;


static void check(const bool isCorrect, const std::string& name) {
    if (!isCorrect) {
        failedCount += 1;
        std::cout << "FAILED " << name << std::endl;
    }
}

static bool isSame(const Point& first, const Point& second) {
    return first.getDistance(second) < MAX_ERROR;
}

static bool isSame(const BezierCurve& first, const BezierCurve& second) {
    if (first.getDegree() != second.getDegree()) {
        return false;
    }
    for (size_t i = 0; i <= first.getDegree(); i++) {
        if (!isSame(first.getControlPoints()[i], second.getControlPoints()[i])) {
            return false;
        }
    }
    return true;
}

// the formula with the polynomials of Bernstein, not used in the program
static Point evaluateBernstein(const std::vector<Point>& points, const double t) {
    const size_t degree = points.size() - 1;
    double x = 0;
    double y = 0;
    double z = 0;
    double binomial = 1;
    for (size_t i = 0; i <= degree; i++) {
        const double value = binomial * std::pow(t, i) * std::pow(1 - t, degree - i);
        x += value * points[i].getX();
        y += value * points[i].getY();
        z += value * points[i].getZ();
        binomial = binomial * (degree - i) / (i + 1);
    }
    return Point(x, y, z);
}

// both parts must draw the same points as the original curve
static void checkSplit(const BezierCurve& curve, const double c, const double t) {
    const std::pair<BezierCurve, BezierCurve> parts = curve.split(c);
    check(isSame(parts.first.evaluate(t), curve.evaluate(c * t)), "left part");
    check(isSame(parts.second.evaluate(t), curve.evaluate(c + (1 - c) * t)), "right part");
    check(isSame(parts.first.getControlPoints().back(),
        parts.second.getControlPoints().front()), "common point of the parts");
}

static void checkBlossom(const BezierCurve& curve, const double a, const double b) {
    // splitting two times must give the same as the blossom
    const BezierCurve part = curve.split(b).first.split(a / b).second;
    check(isSame(part, curve.cut(a, b)), "interval");

    std::vector<double> arguments;
    for (size_t i = 0; i < curve.getDegree(); i++) {
        arguments.push_back(double(i) / curve.getDegree());
    }
    const Blossom blossom(curve.getControlPoints());
    const Point point = blossom.evaluate(arguments);
    std::reverse(arguments.begin(), arguments.end());
    check(isSame(point, blossom.evaluate(arguments)), "symmetry of the blossom");
}

static void checkDerivative(const BezierCurve& curve, const double t) {
    const double step = 1e-6;
    const double middle = step + t * (1 - 2 * step);
    const Vector expected = (curve.evaluate(middle + step) -
        curve.evaluate(middle - step)) * (1 / (2 * step));
    const Vector actual = CasteljauScheme(curve.getControlPoints(), middle).getDerivative();
    check((expected - actual).getLength() < 1e-3, "derivative");
}

static void checkBox(const BezierCurve& curve, const double t) {
    const MinMaxBox box = curve.getMinMaxBox();
    const Point point = curve.evaluate(t);
    check(point.getX() >= box.getMin().getX() - MAX_ERROR &&
        point.getY() >= box.getMin().getY() - MAX_ERROR &&
        point.getZ() >= box.getMin().getZ() - MAX_ERROR &&
        point.getX() <= box.getMax().getX() + MAX_ERROR &&
        point.getY() <= box.getMax().getY() + MAX_ERROR &&
        point.getZ() <= box.getMax().getZ() + MAX_ERROR, "curve in its box");
}

static void checkRefinement(const BezierCurve& curve) {
    const double degree = curve.getDegree();
    Refinement refinement(curve);
    double previous = refinement.getSecondDifference();
    for (size_t level = 1; level <= 5; level++) {
        refinement.refine();
        const double current = refinement.getSecondDifference();
        check(refinement.getParts().size() == size_t(1) << level, "count of the parts");
        check(current <= previous / 4 + MAX_ERROR, "second difference");
        check(refinement.getDistance() <=
            degree * (degree - 1) / 2 * current + MAX_ERROR, "distance to the polygon");
        previous = current;
    }
}

// every change of the side of the plane must be found
static void checkIntersection(const BezierCurve& curve, const Plane& plane) {
    const double tolerance = 1e-7;
    const std::vector<double> parameters =
        PlaneIntersection(curve, plane, tolerance).getParameters();
    for (size_t i = 0; i < parameters.size(); i++) {
        check(std::abs(plane.getSignedDistance(curve.evaluate(parameters[i]))) < 1e-5,
            "common point on the plane");
    }

    const size_t count = 2000;
    size_t changes = 0;
    const std::vector<Point> points = curve.getPoints(count);
    for (size_t i = 1; i < points.size(); i++) {
        const bool wasPositive = plane.getSignedDistance(points[i - 1]) > 0;
        const bool isPositive = plane.getSignedDistance(points[i]) > 0;
        if (wasPositive != isPositive) {
            changes += 1;
        }
    }
    check(parameters.size() >= changes, "all common points are found");
    check(parameters.size() <= curve.getDegree(), "not more common points than the degree");
}

int main() {
    // always the same numbers, so an error can be repeated
    std::mt19937 generator(47);
    std::uniform_real_distribution<double> coordinate(-10, 10);
    std::uniform_real_distribution<double> parameter(0.01, 0.99);

    for (size_t i = 0; i < CURVES_COUNT; i++) {
        const size_t degree = i % MAX_DEGREE + 1;
        std::vector<Point> points;
        for (size_t j = 0; j <= degree; j++) {
            // half of the curves are in the plane
            double z = 0;
            if (i % 2 == 1) {
                z = coordinate(generator);
            }
            points.push_back(Point(coordinate(generator), coordinate(generator), z));
        }
        const BezierCurve curve(points);
        const double c = parameter(generator);
        const double t = parameter(generator);

        check(isSame(curve.evaluate(t), evaluateBernstein(points, t)), "formula of Bernstein");
        checkSplit(curve, c, t);
        checkBlossom(curve, std::min(c, t), std::max(c, t));
        checkDerivative(curve, t);
        checkBox(curve, t);
        checkRefinement(curve);
        checkIntersection(curve, Plane(points[0].interpolate(points[degree], c),
            Vector(coordinate(generator), coordinate(generator), coordinate(generator))));
    }

    if (failedCount > 0) {
        std::cout << failedCount << " checks failed" << std::endl;
        return 1;
    }
    std::cout << CURVES_COUNT << " random curves are correct" << std::endl;
    return 0;
}
