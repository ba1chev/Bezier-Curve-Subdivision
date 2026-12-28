#include <stdexcept>

#include "src/bezier/command/split_command/SplitCommand.h"
#include "src/bezier/curve/casteljau_scheme/CasteljauScheme.h"


SplitCommand::SplitCommand(const double c): CommandBase() {
    if (!(c >= 0 && c <= 1)) {
        throw std::runtime_error("The parameter must be between 0 and 1");
    }
    this->c = c;
}

void SplitCommand::execute(const BezierCurve& curve, JsonWriter& writer) const {
    const CasteljauScheme scheme(curve.getControlPoints(), this->c);

    writer.writeName("scheme");
    writer.openArray();
    for (size_t r = 0; r <= scheme.getDegree(); r++) {
        writer.writePoints(scheme.getSteps()[r]);
    }
    writer.closeArray();

    writer.writeName("left");
    writer.writePoints(scheme.getLeftPolygon());
    writer.writeName("right");
    writer.writePoints(scheme.getRightPolygon());
    writer.writeName("point");
    writer.writePoint(scheme.getCurvePoint());
    writer.writeName("derivative");
    writer.writeVector(scheme.getDerivative());
}
