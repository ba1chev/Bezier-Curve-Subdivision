from math import cos, pi, sin, tan

import core
import colors
from box import get_box
from canvas import Canvas
from mode_base import ModeBase
from page import get, get_number, write_number, write_table


# the biggest diagonal of the last box, compared with the first box
TOLERANCE = 1e-6


# finding the common points of the curve with a line or with a plane in 3D
class IntersectMode(ModeBase):
    def __init__(self) -> None:
        super().__init__()
        # two points from the line, they can be dragged
        self.line = [[0, 0, 0], [1, 1, 0]]
        self.result = None

    def reset(self, points: list, dimension: int) -> None:
        low, high = get_box(points)
        width = high[0] - low[0]
        height = high[1] - low[1]
        self.line = [[low[0] - 0.05 * width, low[1] + 0.3 * height, 0],
            [high[0] + 0.05 * width, low[1] + 0.62 * height, 0]]
        if dimension == 3:
            get("height").min = low[2] - 1
            get("height").max = high[2] + 1
            get("height").value = (low[2] + high[2]) / 2
            get("tilt").value = 0

    def get_plane(self) -> tuple:
        if self.dimension == 2:
            first, second = self.line
            # the normal is perpendicular to the line
            return first, [first[1] - second[1], second[0] - first[0], 0]
        self.height = get_number("height")
        self.tilt = get_number("tilt") * pi / 180
        get("height-value").textContent = write_number(self.height)
        get("tilt-value").textContent = write_number(get_number("tilt"), 0) + "°"
        return [0, 0, self.height], [sin(self.tilt), 0, cos(self.tilt)]

    def calculate(self, points: list, dimension: int) -> None:
        self.dimension = dimension
        self.points = points
        # nothing old is drawn if there is an error
        self.result = None
        self.shown_level = int(get_number("shown-level"))
        get("shown-level-value").textContent = str(self.shown_level)
        low, high = get_box(points)
        size = max([high[i] - low[i] for i in range(3)])
        tolerance = max(size, 1e-3) * TOLERANCE
        point, normal = self.get_plane()
        numbers = " ".join([repr(float(number)) for number in point + normal + [tolerance]])
        self.result = core.run("intersect " + numbers, points)

    def draw(self, canvas: Canvas) -> None:
        if self.dimension == 2:
            self.draw_line(canvas)
        else:
            self.draw_plane(canvas)
        if not self.result:
            return
        for box in self.result["boxes"]:
            if box["level"] > self.shown_level:
                continue
            if not box["crossed"]:
                canvas.draw_box(box["min"], box["max"], colors.SCHEME, 1, (3, 4))
            elif box["level"] == self.shown_level:
                canvas.draw_box(box["min"], box["max"], colors.PLANE, 1.6)
        for common in self.result["common"]:
            canvas.draw_point(common["point"], colors.COMMON, 6)

    # longer than the canvas in both directions
    def draw_line(self, canvas: Canvas) -> None:
        first, second = self.line
        ends = []
        for factor in (-50, 51):
            ends.append([first[i] + factor * (second[i] - first[i]) for i in range(3)])
        canvas.draw_line(ends, colors.PLANE, 2)
        for point in self.line:
            canvas.draw_point(point, colors.PLANE, 6.5)

    def draw_plane(self, canvas: Canvas) -> None:
        low, high = get_box(self.points)
        # a little bigger than the curve
        border = 0.15 * max(high[0] - low[0], high[1] - low[1])
        left, front = low[0] - border, low[1] - border
        right, back = high[0] + border, high[1] + border
        corners = []
        for x, y in ((left, front), (right, front), (right, back), (left, back)):
            corners.append([x, y, self.height - x * tan(self.tilt)])
        canvas.fill(corners, colors.PLANE, 0.13)
        canvas.draw_line(corners + corners[:1], colors.PLANE, 1.2)

    def get_result(self) -> str:
        title = "<h2>Общи точки с правата</h2>"
        names = ["x", "y"]
        if self.dimension == 3:
            title = "<h2>Общи точки с равнината</h2>"
            names = ["x", "y", "z"]
        if self.result["inside"]:
            return title + "<p>Цялата крива лежи в нея.</p>"

        html = title
        if len(self.result["common"]) > 0:
            rows = []
            for common in self.result["common"]:
                coordinates = [write_number(common["point"][i], 4) for i in range(self.dimension)]
                rows.append([write_number(common["t"], 6)] + coordinates)
            html += write_table(["t"] + names, rows)
        else:
            html += "<p>Няма общи точки.</p>"
        return html + f"<p>Проверени minmax кутии: <b>{self.result['checked']}</b>.</p>"

    def get_handles(self) -> list:
        if self.dimension == 2:
            return self.line
        return []

    def move_handle(self, index: int, point: list) -> None:
        self.line[index] = point
