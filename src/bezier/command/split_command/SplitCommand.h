#pragma once

#include "src/bezier/command/CommandBase.h"


// split 0.5
// divides the curve in two parts, for [0, c] and [c, 1]
class SplitCommand: public CommandBase {
private:
    double c = 0;

public:
    explicit SplitCommand(const double c);

    void execute(const BezierCurve& curve, JsonWriter& writer) const override;
};
