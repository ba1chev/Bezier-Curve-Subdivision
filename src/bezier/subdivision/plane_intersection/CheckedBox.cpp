#include "src/bezier/subdivision/plane_intersection/CheckedBox.h"


CheckedBox::CheckedBox(const MinMaxBox& box, const size_t level, const bool isCrossedByPlane):
        box(box) {
    this->level = level;
    this->isCrossedByPlane = isCrossedByPlane;
}

const MinMaxBox& CheckedBox::getBox() const {
    return this->box;
}

size_t CheckedBox::getLevel() const {
    return this->level;
}

bool CheckedBox::isCrossed() const {
    return this->isCrossedByPlane;
}
