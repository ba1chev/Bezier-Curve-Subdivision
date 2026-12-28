import core
import colors
from box import get_box
from canvas import Canvas
from mode_base import ModeBase
from page import get, get_number, is_checked, write_number, write_point


# more labels cannot be read
MAX_LABELS_DEGREE = 4


# one subdivision for the parameter c
class SplitMode(ModeBase):
    def reset(self, points: list, dimension: int) -> None:
        self.show_all_steps(len(points) - 1)

    @staticmethod
    def show_all_steps(degree: int) -> None:
        get("step").max = degree
        get("step").value = degree

    def calculate(self, points: list, dimension: int) -> None:
        self.dimension = dimension
        degree = len(points) - 1
        if int(get("step").max) != degree:
            self.show_all_steps(degree)
        self.c = get_number("c")
        # the last visible step of the algorithm
        self.step = int(get_number("step"))
        get("c-value").textContent = write_number(self.c)
        get("step-value").textContent = f"{self.step} от {degree}"

        self.result = core.run(f"split {self.c!r}", points)
        self.scheme = self.result["scheme"]
        self.is_finished = self.step == degree
        self.left_curve = core.get_curve(self.result["left"])
        self.right_curve = core.get_curve(self.result["right"])

    def draw(self, canvas: Canvas) -> None:
        if is_checked("show-scheme"):
            for r in range(1, self.step + 1):
                if len(self.scheme[r]) > 1:
                    canvas.draw_line(self.scheme[r], colors.SCHEME, 1.2)
        if self.is_finished:
            # drawn only from the new polygons, they cover the original curve
            canvas.draw_line(self.left_curve, colors.LEFT, 3.5)
            canvas.draw_line(self.right_curve, colors.RIGHT, 3.5)

        left = [self.scheme[r][0] for r in range(self.step + 1)]
        right = [self.scheme[r][-1] for r in range(self.step + 1)]
        if is_checked("show-boxes") and self.is_finished:
            canvas.draw_box(*get_box(left), colors.LEFT, 1, (5, 4))
            canvas.draw_box(*get_box(right), colors.RIGHT, 1, (5, 4))
        canvas.draw_line(left, colors.LEFT, 2)
        canvas.draw_line(right, colors.RIGHT, 2)
        self.draw_points(canvas)

    def draw_points(self, canvas: Canvas) -> None:
        for r in range(1, self.step + 1):
            row = self.scheme[r]
            for i in range(len(row)):
                color = self.get_color(r, i)
                if color == colors.SCHEME and not is_checked("show-scheme"):
                    continue
                radius = 4
                if color == colors.CURVE:
                    radius = 6
                canvas.draw_point(row[i], color, radius)
                if is_checked("show-labels") and len(self.scheme) - 1 <= MAX_LABELS_DEGREE:
                    canvas.draw_label(row[i], "b", str(i), str(r), color)

    # the left points are on the diagonal of the scheme, the right are on the last row
    def get_color(self, r: int, i: int) -> str:
        degree = len(self.scheme) - 1
        if r == degree:
            return colors.CURVE
        if i == 0:
            return colors.LEFT
        if i == degree - r:
            return colors.RIGHT
        return colors.SCHEME

    # the triangular scheme in the same form as in the lectures
    def get_result(self) -> str:
        degree = len(self.scheme) - 1
        html = "<h2>Схема на de Casteljau</h2><table class='scheme'><thead><tr>"
        for r in range(degree + 1):
            html += f"<th>r = {r}</th>"
        html += "</tr></thead><tbody>"
        for row in range(degree + 1):
            html += "<tr>"
            for r in range(row + 1):
                html += self.get_cell(r, row - r)
            html += "<td></td>" * (degree - row) + "</tr>"
        html += "</tbody></table>"

        derivative = self.result["derivative"]
        html += "<p>Точка от кривата: <b>" + write_point(self.result["point"], self.dimension)
        html += "</b>. Производна в нея: <b>" + write_point(derivative, self.dimension) + "</b>."
        if max([abs(coordinate) for coordinate in derivative]) < 1e-9:
            html += " Производната е нулевият вектор, затова тук може да има рогова точка."
        return html + "</p>"

    def get_cell(self, r: int, i: int) -> str:
        degree = len(self.scheme) - 1
        names = []
        if i == 0:
            names.append("left")
        if i == degree - r:
            names.append("right")
        if r > self.step:
            names.append("later")
        text = write_point(self.scheme[r][i], self.dimension)
        return (f"<td class='{' '.join(names)}'><i>b</i><span class='indexes'>" +
            f"<sup>{r}</sup><sub>{i}</sub></span> {text}</td>")
