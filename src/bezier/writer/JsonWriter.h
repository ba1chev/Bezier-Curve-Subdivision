#pragma once

#include <string>
#include <vector>
#include <cstddef>
#include <ostream>

#include "src/bezier/geometry/point/Point.h"
#include "src/bezier/geometry/vector/Vector.h"


// writes the results in a format which Python can read
class JsonWriter {
private:
    std::ostream& os;
    // how many objects and arrays are open
    size_t depth = 0;
    // false when the next value needs a comma before it
    bool isFirst = true;

    void startValue();
    void open(const char symbol);
    void close(const char symbol);

public:
    explicit JsonWriter(std::ostream& os);

    void openObject();
    void closeObject();
    void openArray();
    void closeArray();

    // the value must be written right after its name
    void writeName(const std::string& name);
    void writeNumber(const double number);
    void writeBool(const bool value);
    void writeText(const std::string& text);
    // always with three coordinates
    void writePoint(const Point& point);
    void writePoints(const std::vector<Point>& points);
    void writeVector(const Vector& vector);
};
