#include "src/bezier/command/curve_command/CurveCommand.h"


CurveCommand::CurveCommand(const size_t count): CommandBase() {
    this->count = count;
}

void CurveCommand::execute(const BezierCurve& curve, JsonWriter& writer) const {
    writer.writeName("points");
    writer.writePoints(curve.getPoints(this->count));
}
