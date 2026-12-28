import core
import colors
from box import get_box
from canvas import Canvas
from mode_base import ModeBase
from page import get, get_number, is_checked, write_number, write_point, write_table


# the shortest interval
MIN_LENGTH = 0.02
MAX_LABELS_DEGREE = 4


# the part of the curve for the parameters in [a, b]
class IntervalMode(ModeBase):
    def __init__(self) -> None:
        super().__init__()
        self.a = 0.25
        self.b = 0.75

    # the slider which is moved pushes the other one
    def read_sliders(self) -> None:
        a = get_number("a")
        b = get_number("b")
        if b - a < MIN_LENGTH:
            if a != self.a:
                a = min(a, 1 - MIN_LENGTH)
                b = a + MIN_LENGTH
            else:
                b = max(b, MIN_LENGTH)
                a = b - MIN_LENGTH
            get("a").value = a
            get("b").value = b
        self.a = a
        self.b = b
        get("a-value").textContent = write_number(a)
        get("b-value").textContent = write_number(b)

    def calculate(self, points: list, dimension: int) -> None:
        self.read_sliders()
        self.dimension = dimension
        self.polygon = core.run(f"interval {self.a!r} {self.b!r}", points)["polygon"]
        self.curve = core.get_curve(self.polygon)

    def draw(self, canvas: Canvas) -> None:
        if is_checked("show-boxes"):
            canvas.draw_box(*get_box(self.polygon), colors.LEFT, 1, (5, 4))
        canvas.draw_line(self.curve, colors.LEFT, 3.5)
        canvas.draw_line(self.polygon, colors.LEFT, 1.8)
        for i in range(len(self.polygon)):
            canvas.draw_point(self.polygon[i], colors.LEFT, 4.5)
            if is_checked("show-labels") and len(self.polygon) - 1 <= MAX_LABELS_DEGREE:
                canvas.draw_label(self.polygon[i], "c", str(i), "", colors.LEFT)

    # c(i) = b(a, ..., a, b, ..., b)
    def get_result(self) -> str:
        degree = len(self.polygon) - 1
        rows = []
        for i in range(degree + 1):
            arguments = ", ".join(["a"] * (degree - i) + ["b"] * i)
            rows.append([f"<i>c<sub>{i}</sub></i>", f"<i><b>b</b>({arguments})</i>",
                write_point(self.polygon[i], self.dimension)])
        return ("<h2>Контролни точки на частта</h2>" +
            write_table(["Точка", "Стойност на blossom", "Координати"], rows))
