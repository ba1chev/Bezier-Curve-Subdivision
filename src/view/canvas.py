from math import ceil, floor, log10, pi, sqrt

from js import window
from jsffi import to_js

import colors
from box import get_box
from page import get, write_number
from camera_base import CameraBase


FONT = "Georgia, 'Times New Roman', serif"

# in pixels, for a letter with its indexes
LABEL_WIDTH = 20
LABEL_HEIGHT = 16

# the corners of a box are numbers from 0 to 7
# the bits tell which coordinates are from the end of the box
BOX_EDGES = [(0, 1), (0, 2), (0, 4), (1, 3), (1, 5), (2, 3),
    (2, 6), (3, 7), (4, 5), (4, 6), (5, 7), (6, 7)]


# draws objects from the space, the camera tells where they are
class Canvas:
    def __init__(self, name: str) -> None:
        self.element = get(name)
        self.context = self.element.getContext("2d")
        self.camera = CameraBase()
        self.dimension = 2
        self.width = 1
        self.height = 1
        # the labels are moved away from this point
        self.middle = (0, 0)
        # where the labels of this picture are
        self.labels = []

    # the canvas has as many pixels as the screen, so the lines are not blurred
    # their edges are smoothed by the browser (anti-aliasing)
    def resize(self) -> None:
        ratio = window.devicePixelRatio or 1
        self.width = self.element.clientWidth
        self.height = self.element.clientHeight
        self.element.width = round(self.width * ratio)
        self.element.height = round(self.height * ratio)
        self.context.setTransform(ratio, 0, 0, ratio, 0, 0)
        self.context.lineJoin = "round"
        self.context.lineCap = "round"

    def start(self, camera: CameraBase, dimension: int, points: list) -> None:
        self.camera = camera
        self.dimension = dimension
        self.context.clearRect(0, 0, self.width, self.height)
        self.labels = []
        places = [camera.project(point) for point in points]
        self.middle = (sum([place[0] for place in places]) / len(places),
            sum([place[1] for place in places]) / len(places))

    def add_path(self, points: list) -> None:
        project = self.camera.project
        line_to = self.context.lineTo
        self.context.beginPath()
        x, y = project(points[0])
        self.context.moveTo(x, y)
        for i in range(1, len(points)):
            x, y = project(points[i])
            line_to(x, y)

    def draw_line(self, points: list, color: str, width: float = 1.5, dash: tuple = ()) -> None:
        self.add_path(points)
        self.context.strokeStyle = color
        self.context.lineWidth = width
        self.context.setLineDash(to_js(list(dash)))
        self.context.stroke()

    def fill(self, points: list, color: str, opacity: float) -> None:
        self.add_path(points)
        self.context.closePath()
        self.context.globalAlpha = opacity
        self.context.fillStyle = color
        self.context.fill()
        self.context.globalAlpha = 1

    def draw_point(self, point: list, color: str, radius: float = 4) -> None:
        x, y = self.camera.project(point)
        self.context.beginPath()
        self.context.arc(x, y, radius, 0, 2 * pi)
        self.context.fillStyle = color
        self.context.fill()
        self.context.strokeStyle = colors.PAPER
        self.context.lineWidth = 1.5
        self.context.setLineDash(to_js([]))
        self.context.stroke()

    # a circle around the selected point
    def draw_ring(self, point: list, color: str) -> None:
        x, y = self.camera.project(point)
        self.context.beginPath()
        self.context.arc(x, y, 11, 0, 2 * pi)
        self.context.strokeStyle = color
        self.context.lineWidth = 1.5
        self.context.setLineDash(to_js([]))
        self.context.stroke()

    def draw_box(self, low: list, high: list, color: str, width: float, dash: tuple = ()) -> None:
        if self.dimension == 2:
            corners = [low, [high[0], low[1], 0], high, [low[0], high[1], 0], low]
            self.draw_line(corners, color, width, dash)
            return
        ends = [low, high]
        corners = [[ends[i >> j & 1][j] for j in range(3)] for i in range(8)]
        for first, second in BOX_EDGES:
            self.draw_line([corners[first], corners[second]], color, width, dash)

    # a letter with a lower and an upper index
    # nothing is written over another label, because some points can be the same
    def draw_label(self, point: list, text: str, lower: str = "", upper: str = "",
            color: str = colors.CURVE) -> None:
        x, y = self.camera.project(point)
        dx = x - self.middle[0]
        dy = y - self.middle[1]
        length = max(sqrt(dx * dx + dy * dy), 1)
        x += 20 * dx / length - 6
        y += 20 * dy / length + 5
        for other in self.labels:
            if abs(other[0] - x) < LABEL_WIDTH and abs(other[1] - y) < LABEL_HEIGHT:
                return
        self.labels.append((x, y))
        main_font = f"italic 600 17px {FONT}"
        self.context.font = main_font
        width = self.context.measureText(text).width
        self.write(text, x, y, main_font, color)
        self.write(lower, x + width + 1, y + 5, f"12px {FONT}", color)
        self.write(upper, x + width + 1, y - 8, f"12px {FONT}", color)

    # with a white line around the symbols, so they are readable over the curves
    def write(self, text: str, x: float, y: float, font: str, color: str) -> None:
        if text == "":
            return
        self.context.font = font
        self.context.setLineDash(to_js([]))
        self.context.strokeStyle = colors.PAPER
        self.context.lineWidth = 4
        self.context.strokeText(text, x, y)
        self.context.fillStyle = color
        self.context.fillText(text, x, y)

    def draw_axes(self, points: list) -> None:
        if self.dimension == 2:
            self.draw_axes_2d()
        else:
            self.draw_axes_3d(points)

    # the closest from 1, 2, 5, 10, 20, 50, ...
    @staticmethod
    def get_step(size: float) -> float:
        power = 10 ** floor(log10(size))
        for factor in (1, 2, 5):
            if size <= factor * power:
                return factor * power
        return 10 * power

    @staticmethod
    def get_line_color(index: int) -> str:
        if index == 0:
            return colors.AXIS
        return colors.GRID

    def draw_axes_2d(self) -> None:
        low = self.camera.unproject(0, self.height)
        high = self.camera.unproject(self.width, 0)
        # at least 55 pixels between two lines
        step = self.get_step(55 / self.camera.scale)
        digits = max(0, -floor(log10(step)))
        font = "11px system-ui, sans-serif"
        for i in range(ceil(low[0] / step), floor(high[0] / step) + 1):
            line = [[i * step, low[1], 0], [i * step, high[1], 0]]
            self.draw_line(line, self.get_line_color(i), 1)
            x, y = self.camera.project(line[0])
            self.write(write_number(i * step, digits), x + 4, y - 6, font, colors.TEXT)
        for i in range(ceil(low[1] / step), floor(high[1] / step) + 1):
            line = [[low[0], i * step, 0], [high[0], i * step, 0]]
            self.draw_line(line, self.get_line_color(i), 1)
            x, y = self.camera.project(line[0])
            self.write(write_number(i * step, digits), x + 6, y - 4, font, colors.TEXT)

    # a net on the floor z = 0 and the directions of the axes
    def draw_axes_3d(self, points: list) -> None:
        low, high = get_box(points + [[0, 0, 0]])
        step = self.get_step(max(high[0] - low[0], high[1] - low[1], 0.1) / 7)
        start = [floor(low[i] / step) - 1 for i in range(2)]
        end = [ceil(high[i] / step) + 1 for i in range(2)]
        for i in range(start[0], end[0] + 1):
            self.draw_line([[i * step, start[1] * step, 0], [i * step, end[1] * step, 0]],
                colors.GRID, 1)
        for i in range(start[1], end[1] + 1):
            self.draw_line([[start[0] * step, i * step, 0], [end[0] * step, i * step, 0]],
                colors.GRID, 1)
        ends = [[end[0] * step, 0, 0], [0, end[1] * step, 0], [0, 0, max(high[2], step) + step]]
        for name, point in zip("xyz", ends):
            self.draw_line([[0, 0, 0], point], colors.AXIS, 1.5)
            x, y = self.camera.project(point)
            self.write(name, x + 5, y - 5, f"italic 15px {FONT}", colors.TEXT)
        # the shadows show how high the points are
        for point in points:
            self.draw_line([point, [point[0], point[1], 0]], colors.HALO, 1, (3, 4))
