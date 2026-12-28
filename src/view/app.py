from js import document, window
from jsffi import create_proxy

import core
import colors
from canvas import Canvas
from camera_2d import Camera2D
from camera_3d import Camera3D
from page import get, is_checked
from split_mode import SplitMode
from refine_mode import RefineMode
from points_table import PointsTable
from interval_mode import IntervalMode
from intersect_mode import IntersectMode
from examples import EXAMPLES, get_example


MIN_POINTS = 2
MAX_POINTS = 12
# in pixels, how close to a point the mouse must be
MOUSE_DISTANCE = 13
TOUCH_DISTANCE = 26
# in pixels, a shorter move is only a click
CLICK_DISTANCE = 4
# in seconds, for c to go from 0 to 1
ANIMATION_TIME = 4

HINTS = {
    2: "Щракни на празно място, за да добавиш точка. Влачи точка, за да я преместиш. " +
        "Десен бутон я изтрива. Влачи празното, за да преместиш изгледа, колелцето приближава.",
    3: "Влачи празното, за да завъртиш. Влачи точка, за да я преместиш успоредно на екрана, " +
        "а с Shift само нагоре и надолу. Десен бутон я изтрива, колелцето приближава."
}


# connects the page, the C++ code and the pictures
class App:
    def __init__(self) -> None:
        self.canvas = Canvas("canvas")
        self.cameras = {2: Camera2D(), 3: Camera3D()}
        self.points = {2: get_example(2, 0), 3: get_example(3, 0)}
        self.modes = {"split": SplitMode(), "refine": RefineMode(),
            "interval": IntervalMode(), "intersect": IntersectMode()}
        # the number of the last chosen example
        self.examples = {2: 0, 3: 0}
        self.dimension = 2
        self.mode_name = "split"
        self.curve = []

        # nothing, ("point", index), ("handle", index) or ("view", 0)
        self.dragged = None
        # the last place of the mouse and how far it has gone
        self.mouse = (0, 0)
        self.path = 0
        self.selected = None

        # the picture is drawn at most once for every frame of the screen
        self.is_frame_asked = False
        self.is_changed = True
        self.animation_start = None
        self.draw_frame = create_proxy(self.draw_frame_now)
        self.table = PointsTable(self.change_coordinate, self.remove_point)

    def start(self) -> None:
        element = self.canvas.element
        element.addEventListener("pointerdown", self.handle_down)
        element.addEventListener("pointermove", self.handle_move)
        element.addEventListener("pointerup", self.handle_up)
        element.addEventListener("pointercancel", self.handle_cancel)
        element.addEventListener("contextmenu", self.handle_menu)
        element.addEventListener("wheel", self.handle_wheel)
        element.addEventListener("keydown", self.handle_key)
        window.addEventListener("resize", self.handle_resize)

        get("controls").addEventListener("input", self.handle_input)
        get("dimensions").addEventListener("change", self.handle_dimension)
        get("modes").addEventListener("change", self.handle_mode)
        get("examples").addEventListener("change", self.handle_example)
        get("add").addEventListener("click", self.handle_add)
        get("fit").addEventListener("click", self.handle_fit)
        get("play").addEventListener("click", self.handle_play)

        self.show_dimension()
        self.show_mode()
        self.handle_resize()
        self.handle_fit()

    def get_mode(self):
        return self.modes[self.mode_name]

    def get_points(self) -> list:
        return self.points[self.dimension]

    def get_camera(self):
        return self.cameras[self.dimension]

    # is_changed is false if only the view is different
    def update(self, is_changed: bool = True) -> None:
        self.is_changed = self.is_changed or is_changed
        if not self.is_frame_asked:
            self.is_frame_asked = True
            window.requestAnimationFrame(self.draw_frame)

    def draw_frame_now(self, time: float) -> None:
        self.is_frame_asked = False
        if self.animation_start is not None:
            self.animate(time)
        if self.is_changed:
            self.is_changed = False
            self.calculate()
        self.draw()

    def calculate(self) -> None:
        points = self.get_points()
        self.curve = core.get_curve(points)
        self.table.show(points, self.dimension)
        get("degree").textContent = f"Степен n = {len(points) - 1}"
        get("add").disabled = len(points) >= MAX_POINTS
        try:
            self.get_mode().calculate(points, self.dimension)
            get("result").innerHTML = self.get_mode().get_result()
        except ValueError as error:
            get("result").textContent = f"C++ кодът върна грешка: {error}"

    def draw(self) -> None:
        points = self.get_points()
        self.canvas.start(self.get_camera(), self.dimension, points)
        self.canvas.draw_axes(points)
        if is_checked("show-curve"):
            # wide and light, so the parts are visible over it
            width = 9
            color = colors.HALO
            if self.mode_name == "intersect":
                width = 2.5
                color = colors.CURVE
            self.canvas.draw_line(self.curve, color, width)
        if is_checked("show-polygon"):
            self.canvas.draw_line(points, colors.POLYGON, 1.5)
        # the names of the control points are more important than the others
        if is_checked("show-labels"):
            for i in range(len(points)):
                self.canvas.draw_label(points[i], "b", str(i))
        self.get_mode().draw(self.canvas)
        for i in range(len(points)):
            self.canvas.draw_point(points[i], colors.CONTROL, 6.5)
            if i == self.selected:
                self.canvas.draw_ring(points[i], colors.CONTROL)

    # changing the points

    def change_coordinate(self, i: int, j: int, value: float | None) -> None:
        if value is not None:
            self.get_points()[i][j] = value
        self.update()

    def add_point(self, point: list) -> None:
        if len(self.get_points()) >= MAX_POINTS:
            return
        self.get_points().append(point)
        self.selected = len(self.get_points()) - 1
        self.update()

    def remove_point(self, index: int) -> None:
        if len(self.get_points()) <= MIN_POINTS:
            return
        self.get_points().pop(index)
        self.selected = None
        self.update()

    # the mouse, a finger or a pen

    @staticmethod
    def find(points: list, camera, x: float, y: float, distance: float) -> int | None:
        best = None
        for i in range(len(points)):
            point_x, point_y = camera.project(points[i])
            current = ((point_x - x) ** 2 + (point_y - y) ** 2) ** 0.5
            if current <= distance:
                distance = current
                best = i
        return best

    def find_target(self, event) -> tuple:
        distance = MOUSE_DISTANCE
        if event.pointerType == "touch":
            distance = TOUCH_DISTANCE
        place = (event.offsetX, event.offsetY)
        index = self.find(self.get_points(), self.get_camera(), *place, distance)
        if index is not None:
            return "point", index
        index = self.find(self.get_mode().get_handles(), self.get_camera(), *place, distance)
        if index is not None:
            return "handle", index
        return "view", 0

    def handle_down(self, event) -> None:
        if event.button != 0:
            return
        self.canvas.element.setPointerCapture(event.pointerId)
        self.mouse = (event.offsetX, event.offsetY)
        self.path = 0
        self.dragged = self.find_target(event)
        self.selected = None
        if self.dragged[0] == "point":
            self.selected = self.dragged[1]
        self.update(False)

    def show_cursor(self, kind: str) -> None:
        cursor = "grab"
        if kind == "view" and self.dimension == 2:
            cursor = "crosshair"
        self.canvas.element.style.cursor = cursor

    def handle_move(self, event) -> None:
        if self.dragged is None:
            self.show_cursor(self.find_target(event)[0])
            return
        x = event.offsetX - self.mouse[0]
        y = event.offsetY - self.mouse[1]
        self.path += abs(x) + abs(y)
        kind, index = self.dragged
        # a click with a small move does not change anything
        if self.path < CLICK_DISTANCE:
            return
        self.mouse = (event.offsetX, event.offsetY)
        self.canvas.element.style.cursor = "grabbing"

        camera = self.get_camera()
        if kind == "view":
            camera.drag(x, y)
            self.update(False)
            return
        if kind == "handle":
            self.get_mode().move_handle(index,
                camera.move(self.get_mode().get_handles()[index], x, y))
        elif self.dimension == 3 and event.shiftKey:
            self.get_points()[index] = camera.move_vertically(self.get_points()[index], y)
        else:
            self.get_points()[index] = camera.move(self.get_points()[index], x, y)
        self.update()

    def handle_up(self, event) -> None:
        # in 3D a click does not tell how deep the point is
        if (self.dragged is not None and self.dragged[0] == "view" and
                self.path < CLICK_DISTANCE and self.dimension == 2):
            self.add_point(self.get_camera().unproject(event.offsetX, event.offsetY))
        self.dragged = None

    def handle_cancel(self, event) -> None:
        self.dragged = None

    def handle_menu(self, event) -> None:
        event.preventDefault()
        kind, index = self.find_target(event)
        if kind == "point":
            self.remove_point(index)

    def handle_wheel(self, event) -> None:
        event.preventDefault()
        # some mice send big numbers for one step
        steps = max(-60, min(60, event.deltaY))
        self.get_camera().zoom(1.0035 ** -steps, event.offsetX, event.offsetY)
        self.update(False)

    def handle_key(self, event) -> None:
        if event.key in ("Delete", "Backspace") and self.selected is not None:
            event.preventDefault()
            self.remove_point(self.selected)

    def handle_resize(self, event=None) -> None:
        self.canvas.resize()
        for camera in self.cameras.values():
            camera.resize(self.canvas.width, self.canvas.height)
        self.update(False)

    # the buttons and the sliders

    def handle_input(self, event) -> None:
        # the user has taken the slider from the animation
        if event.target.id == "c":
            self.stop()
        self.update()

    def show_dimension(self) -> None:
        get("hint").textContent = HINTS[self.dimension]
        html = ""
        for i in range(len(EXAMPLES[self.dimension])):
            html += f"<option value='{i}'>{EXAMPLES[self.dimension][i][0]}</option>"
        get("examples").innerHTML = html
        get("examples").value = self.examples[self.dimension]
        for element in document.querySelectorAll("[data-dimension]"):
            element.hidden = int(element.getAttribute("data-dimension")) != self.dimension
        for mode in self.modes.values():
            mode.reset(self.get_points(), self.dimension)

    def handle_dimension(self, event) -> None:
        self.dimension = int(event.target.value)
        self.selected = None
        self.dragged = None
        self.show_dimension()
        self.handle_fit()

    def show_mode(self) -> None:
        for element in document.querySelectorAll("[data-mode]"):
            element.hidden = self.mode_name not in element.getAttribute("data-mode").split(" ")

    def handle_mode(self, event) -> None:
        self.stop()
        self.mode_name = event.target.value
        self.show_mode()
        self.update()

    def handle_example(self, event) -> None:
        index = int(event.target.value)
        self.examples[self.dimension] = index
        self.points[self.dimension] = get_example(self.dimension, index)
        self.selected = None
        for mode in self.modes.values():
            mode.reset(self.get_points(), self.dimension)
        self.handle_fit()

    # the new point continues the last segment of the polygon
    def handle_add(self, event) -> None:
        before, last = self.get_points()[-2:]
        self.add_point([last[i] + (last[i] - before[i]) / 2 for i in range(3)])

    def handle_fit(self, event=None) -> None:
        self.get_camera().fit(self.get_points())
        self.update()

    def handle_play(self, event) -> None:
        if self.animation_start is not None:
            self.stop()
            return
        get("play").textContent = "Спри"
        # the first frame gives the time
        self.animation_start = 0
        self.update()

    def stop(self) -> None:
        self.animation_start = None
        get("play").textContent = "Пусни"

    def animate(self, time: float) -> None:
        if self.animation_start == 0:
            self.animation_start = time
        part = (time - self.animation_start) / 1000 / ANIMATION_TIME
        get("c").value = min(part, 1)
        if part >= 1:
            self.stop()
        self.update()
