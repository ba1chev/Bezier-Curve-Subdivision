#include <string>
#include <stdexcept>

#include "src/bezier/command/refine_command/RefineCommand.h"
#include "src/bezier/subdivision/refinement/Refinement.h"


// the last level has 1024 polygons
static const size_t MAX_LEVEL = 10;


RefineCommand::RefineCommand(const size_t level): CommandBase() {
    if (level > MAX_LEVEL) {
        throw std::runtime_error("The level must be at most " + std::to_string(MAX_LEVEL));
    }
    this->level = level;
}

void RefineCommand::execute(const BezierCurve& curve, JsonWriter& writer) const {
    Refinement refinement(curve);

    // how the distance changes on every level
    writer.writeName("levels");
    writer.openArray();
    for (size_t i = 0; i <= this->level; i++) {
        if (i > 0) {
            refinement.refine();
        }
        writer.openObject();
        writer.writeName("level");
        writer.writeNumber(refinement.getLevel());
        writer.writeName("parts");
        writer.writeNumber(refinement.getParts().size());
        writer.writeName("distance");
        writer.writeNumber(refinement.getDistance());
        writer.writeName("difference");
        writer.writeNumber(refinement.getSecondDifference());
        writer.closeObject();
    }
    writer.closeArray();

    writer.writeName("polygons");
    writer.openArray();
    for (size_t i = 0; i < refinement.getParts().size(); i++) {
        writer.writePoints(refinement.getParts()[i].getControlPoints());
    }
    writer.closeArray();
}
