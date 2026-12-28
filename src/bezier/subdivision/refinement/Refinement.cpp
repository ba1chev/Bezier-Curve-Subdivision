#include <utility>
#include <algorithm>

#include "src/bezier/subdivision/refinement/Refinement.h"


Refinement::Refinement(const BezierCurve& curve) {
    this->parts.push_back(curve);
}

void Refinement::refine() {
    std::vector<BezierCurve> newParts;
    for (size_t i = 0; i < this->parts.size(); i++) {
        const std::pair<BezierCurve, BezierCurve> halves = this->parts[i].split(0.5);
        newParts.push_back(halves.first);
        newParts.push_back(halves.second);
    }
    this->parts = newParts;
    this->level += 1;
}

size_t Refinement::getLevel() const {
    return this->level;
}

const std::vector<BezierCurve>& Refinement::getParts() const {
    return this->parts;
}

double Refinement::getDistance() const {
    double distance = 0;
    for (size_t i = 0; i < this->parts.size(); i++) {
        const std::vector<Point>& polygon = this->parts[i].getControlPoints();
        const std::vector<Point> points = this->parts[i].getPoints(polygon.size());
        for (size_t j = 0; j < polygon.size(); j++) {
            distance = std::max(distance, polygon[j].getDistance(points[j]));
        }
    }
    return distance;
}

double Refinement::getSecondDifference() const {
    double difference = 0;
    for (size_t i = 0; i < this->parts.size(); i++) {
        const std::vector<Point>& polygon = this->parts[i].getControlPoints();
        for (size_t j = 0; j + 2 < polygon.size(); j++) {
            const Vector current = (polygon[j + 2] - polygon[j + 1]) -
                (polygon[j + 1] - polygon[j]);
            difference = std::max(difference, current.getLength());
        }
    }
    return difference;
}
