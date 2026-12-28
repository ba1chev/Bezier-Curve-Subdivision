#pragma once

#include <memory>
#include <ostream>

#include "src/bezier/curve/BezierCurve.h"
#include "src/bezier/command/CommandBase.h"


// one command and the curve for it, made by the parser
class Program {
private:
    std::unique_ptr<CommandBase> command;
    BezierCurve curve;

public:
    Program(std::unique_ptr<CommandBase> command, const BezierCurve& curve);

    // writing the results as one JSON object
    void run(std::ostream& os) const;
};
