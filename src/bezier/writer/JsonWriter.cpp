#include <iomanip>

#include "src/bezier/writer/JsonWriter.h"


// in digits, the last ones of a double are only rounding errors
static const int PRECISION = 12;


JsonWriter::JsonWriter(std::ostream& os): os(os) {
    this->os << std::setprecision(PRECISION);
}

void JsonWriter::startValue() {
    if (!this->isFirst) {
        this->os << ", ";
    }
    this->isFirst = false;
}

void JsonWriter::open(const char symbol) {
    this->startValue();
    this->os << symbol;
    this->depth += 1;
    this->isFirst = true;
}

void JsonWriter::close(const char symbol) {
    this->depth -= 1;
    this->os << symbol;
    this->isFirst = false;
}

void JsonWriter::openObject() {
    this->open('{');
}

void JsonWriter::closeObject() {
    this->close('}');
}

void JsonWriter::openArray() {
    this->open('[');
}

void JsonWriter::closeArray() {
    this->close(']');
}

void JsonWriter::writeName(const std::string& name) {
    this->startValue();
    // every main part of the result is on its own row
    if (this->depth == 1) {
        this->os << '\n';
    }
    this->os << '"' << name << "\": ";
    this->isFirst = true;
}

void JsonWriter::writeNumber(const double number) {
    this->startValue();
    // adding zero turns -0 into 0
    this->os << number + 0.0;
}

void JsonWriter::writeBool(const bool value) {
    this->startValue();
    if (value) {
        this->os << "true";
    } else {
        this->os << "false";
    }
}

void JsonWriter::writeText(const std::string& text) {
    this->startValue();
    this->os << '"';
    for (size_t i = 0; i < text.size(); i++) {
        if (text[i] == '"' || text[i] == '\\') {
            this->os << '\\';
        }
        // the other special symbols are not allowed in a text
        if (text[i] >= 0 && text[i] < ' ') {
            this->os << ' ';
        } else {
            this->os << text[i];
        }
    }
    this->os << '"';
}

void JsonWriter::writePoint(const Point& point) {
    this->openArray();
    this->writeNumber(point.getX());
    this->writeNumber(point.getY());
    this->writeNumber(point.getZ());
    this->closeArray();
}

void JsonWriter::writePoints(const std::vector<Point>& points) {
    this->openArray();
    for (size_t i = 0; i < points.size(); i++) {
        this->writePoint(points[i]);
    }
    this->closeArray();
}

void JsonWriter::writeVector(const Vector& vector) {
    this->writePoint(Point() + vector);
}
