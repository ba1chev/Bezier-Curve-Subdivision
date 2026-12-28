#pragma once

#include <cstddef>

#include "src/bezier/command/CommandBase.h"


// curve 100
// calculates points from the curve, used to draw it
class CurveCommand: public CommandBase {
private:
    size_t count = 0;

public:
    explicit CurveCommand(const size_t count);

    void execute(const BezierCurve& curve, JsonWriter& writer) const override;
};
