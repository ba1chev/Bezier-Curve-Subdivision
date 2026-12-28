#pragma once

#include "src/bezier/curve/BezierCurve.h"
#include "src/bezier/writer/JsonWriter.h"


// one thing that can be done with a curve
class CommandBase {
public:
    // the writer has an open object for the results
    virtual void execute(const BezierCurve& curve, JsonWriter& writer) const = 0;
    virtual ~CommandBase() = default;
};
