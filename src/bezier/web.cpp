#include <sstream>
#include <emscripten/emscripten.h>

#include "src/bezier/parser/Parser.h"
#include "src/bezier/writer/JsonWriter.h"


// the same as main, but for the page
// the request is what the file has and an error is also a JSON object
// the result is valid until the next call
extern "C" EMSCRIPTEN_KEEPALIVE const char* runBezier(const char* request) {
    static std::string result;
    std::ostringstream oss;
    try {
        std::istringstream iss(request);
        Parser(iss).parse().run(oss);
    } catch (const std::exception& error) {
        // without the part which is already written
        oss.str("");
        JsonWriter writer(oss);
        writer.openObject();
        writer.writeName("error");
        writer.writeText(error.what());
        writer.closeObject();
    }
    result = oss.str();
    return result.c_str();
}
