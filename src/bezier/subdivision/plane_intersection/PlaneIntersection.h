#pragma once

#include <vector>
#include <cstddef>
#include <utility>

#include "src/bezier/curve/BezierCurve.h"
#include "src/bezier/geometry/plane/Plane.h"
#include "src/bezier/subdivision/plane_intersection/CheckedBox.h"


// finding where a curve crosses a plane (or a line in 2D)
// a part is rejected if its box is on one side of the plane
// otherwise it is split in the middle until its box is small enough
class PlaneIntersection {
private:
    Plane plane;
    // the biggest diagonal of a box which is not split anymore
    double tolerance = 0;
    // the intervals of the parameter around the common points, in order
    std::vector<std::pair<double, double>> intervals;
    // only from the first levels, because the next are too small to be seen
    std::vector<CheckedBox> boxes;
    size_t checkedCount = 0;
    // the whole curve can be in the plane
    bool isInside = false;

    // start and end are the parameters of the part in the original curve
    void search(const BezierCurve& part, const double start,
        const double end, const size_t level);
    // two neighbours can find the same point
    void addInterval(const double start, const double end);

public:
    PlaneIntersection(const BezierCurve& curve, const Plane& plane, const double tolerance);

    // the parameters of the common points
    std::vector<double> getParameters() const;
    const std::vector<CheckedBox>& getBoxes() const;
    size_t getCheckedCount() const;
    bool isCurveInside() const;
};
