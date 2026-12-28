#include "src/bezier/command/interval_command/IntervalCommand.h"


IntervalCommand::IntervalCommand(const double a, const double b): CommandBase() {
    this->a = a;
    this->b = b;
}

void IntervalCommand::execute(const BezierCurve& curve, JsonWriter& writer) const {
    writer.writeName("polygon");
    writer.writePoints(curve.cut(this->a, this->b).getControlPoints());
}
