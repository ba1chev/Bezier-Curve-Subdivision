#pragma once

#include "src/bezier/geometry/plane/Plane.h"
#include "src/bezier/command/CommandBase.h"


// intersect 0 1 0 0 1 0 0.001
// finds the common points of the curve and a plane
// given with one point, a normal vector and a tolerance
class IntersectCommand: public CommandBase {
private:
    Plane plane;
    double tolerance = 0;

public:
    IntersectCommand(const Plane& plane, const double tolerance);

    void execute(const BezierCurve& curve, JsonWriter& writer) const override;
};
