#pragma once

#include <cstddef>

#include "src/bezier/command/CommandBase.h"


// refine 3
// divides the curve in the middle many times
class RefineCommand: public CommandBase {
private:
    size_t level = 0;

public:
    explicit RefineCommand(const size_t level);

    void execute(const BezierCurve& curve, JsonWriter& writer) const override;
};
