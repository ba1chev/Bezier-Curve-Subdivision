#pragma once

#include <cstddef>

#include "src/bezier/geometry/min_max_box/MinMaxBox.h"


// one step from the search of the common points
class CheckedBox {
private:
    MinMaxBox box;
    size_t level = 0;
    // false if the part of the curve in the box was rejected
    bool isCrossedByPlane = false;

public:
    CheckedBox(const MinMaxBox& box, const size_t level, const bool isCrossedByPlane);

    const MinMaxBox& getBox() const;
    size_t getLevel() const;
    bool isCrossed() const;
};
