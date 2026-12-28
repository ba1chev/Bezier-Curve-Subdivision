#pragma once

#include "src/bezier/command/CommandBase.h"


// interval 0.2 0.7
// takes only the part of the curve for [a, b]
class IntervalCommand: public CommandBase {
private:
    double a = 0;
    double b = 0;

public:
    IntervalCommand(const double a, const double b);

    void execute(const BezierCurve& curve, JsonWriter& writer) const override;
};
