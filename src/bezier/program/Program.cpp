#include <utility>
#include <stdexcept>

#include "src/bezier/program/Program.h"
#include "src/bezier/writer/JsonWriter.h"


Program::Program(std::unique_ptr<CommandBase> command, const BezierCurve& curve):
        command(std::move(command)), curve(curve) {
    if (!this->command) {
        throw std::runtime_error("Nullptr detected");
    }
}

void Program::run(std::ostream& os) const {
    JsonWriter writer(os);
    writer.openObject();
    this->command->execute(this->curve, writer);
    writer.closeObject();
    os << '\n';
}
