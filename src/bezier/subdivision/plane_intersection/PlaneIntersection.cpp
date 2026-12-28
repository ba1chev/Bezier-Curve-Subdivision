#include <cmath>
#include <stdexcept>

#include "src/bezier/subdivision/plane_intersection/PlaneIntersection.h"


static const size_t MAX_SAVED_LEVEL = 10;
// a curve very close to the plane has too many small parts
static const size_t MAX_CHECKED_COUNT = 200000;


static bool isPolygonInside(const std::vector<Point>& polygon,
    const Plane& plane, const double tolerance) {
    for (size_t i = 0; i < polygon.size(); i++) {
        if (std::abs(plane.getSignedDistance(polygon[i])) > tolerance) {
            return false;
        }
    }
    return true;
}


PlaneIntersection::PlaneIntersection(const BezierCurve& curve,
    const Plane& plane, const double tolerance):
        plane(plane) {
    if (!(tolerance > 0)) {
        throw std::runtime_error("The tolerance must be positive");
    }
    this->tolerance = tolerance;
    this->isInside = isPolygonInside(curve.getControlPoints(), plane, tolerance);
    if (!this->isInside) {
        this->search(curve, 0, 1, 0);
    }
}

void PlaneIntersection::search(const BezierCurve& part, const double start,
    const double end, const size_t level) {
    this->checkedCount += 1;
    if (this->checkedCount > MAX_CHECKED_COUNT) {
        throw std::runtime_error("The curve is too close to the plane");
    }

    const MinMaxBox box = part.getMinMaxBox();
    const bool isCrossed = box.isCrossedBy(this->plane);
    if (level <= MAX_SAVED_LEVEL) {
        this->boxes.push_back(CheckedBox(box, level, isCrossed));
    }
    if (!isCrossed) {
        return;
    }

    const double middle = (start + end) / 2;
    // there are no more numbers between the ends of a very short interval
    if (box.getDiagonal() <= this->tolerance || middle <= start || middle >= end) {
        this->addInterval(start, end);
        return;
    }
    const std::pair<BezierCurve, BezierCurve> halves = part.split(0.5);
    this->search(halves.first, start, middle, level + 1);
    this->search(halves.second, middle, end, level + 1);
}

void PlaneIntersection::addInterval(const double start, const double end) {
    if (!this->intervals.empty() && this->intervals.back().second >= start) {
        this->intervals.back().second = end;
        return;
    }
    this->intervals.push_back({start, end});
}

std::vector<double> PlaneIntersection::getParameters() const {
    std::vector<double> parameters;
    for (size_t i = 0; i < this->intervals.size(); i++) {
        parameters.push_back((this->intervals[i].first + this->intervals[i].second) / 2);
    }
    return parameters;
}

const std::vector<CheckedBox>& PlaneIntersection::getBoxes() const {
    return this->boxes;
}

size_t PlaneIntersection::getCheckedCount() const {
    return this->checkedCount;
}

bool PlaneIntersection::isCurveInside() const {
    return this->isInside;
}
