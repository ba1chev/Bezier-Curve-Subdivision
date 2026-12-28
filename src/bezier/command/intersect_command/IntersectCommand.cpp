#include "src/bezier/command/intersect_command/IntersectCommand.h"
#include "src/bezier/subdivision/plane_intersection/PlaneIntersection.h"


IntersectCommand::IntersectCommand(const Plane& plane, const double tolerance):
        CommandBase(), plane(plane) {
    this->tolerance = tolerance;
}

void IntersectCommand::execute(const BezierCurve& curve, JsonWriter& writer) const {
    const PlaneIntersection intersection(curve, this->plane, this->tolerance);

    writer.writeName("inside");
    writer.writeBool(intersection.isCurveInside());
    writer.writeName("checked");
    writer.writeNumber(intersection.getCheckedCount());

    const std::vector<double> parameters = intersection.getParameters();
    writer.writeName("common");
    writer.openArray();
    for (size_t i = 0; i < parameters.size(); i++) {
        writer.openObject();
        writer.writeName("t");
        writer.writeNumber(parameters[i]);
        writer.writeName("point");
        writer.writePoint(curve.evaluate(parameters[i]));
        writer.closeObject();
    }
    writer.closeArray();

    const std::vector<CheckedBox>& boxes = intersection.getBoxes();
    writer.writeName("boxes");
    writer.openArray();
    for (size_t i = 0; i < boxes.size(); i++) {
        writer.openObject();
        writer.writeName("level");
        writer.writeNumber(boxes[i].getLevel());
        writer.writeName("crossed");
        writer.writeBool(boxes[i].isCrossed());
        writer.writeName("min");
        writer.writePoint(boxes[i].getBox().getMin());
        writer.writeName("max");
        writer.writePoint(boxes[i].getBox().getMax());
        writer.closeObject();
    }
    writer.closeArray();
}
