import core
import colors
from box import get_box
from canvas import Canvas
from mode_base import ModeBase
from page import get, get_number, is_checked, write_number, write_table


# many subdivisions in the middle, the polygons become the curve
class RefineMode(ModeBase):
    def calculate(self, points: list, dimension: int) -> None:
        self.level = int(get_number("level"))
        get("level-value").textContent = str(self.level)
        self.result = core.run(f"refine {self.level}", points)

    def draw(self, canvas: Canvas) -> None:
        polygons = self.result["polygons"]
        # thinner when there are many polygons
        width = max(1.4, 2.6 - 0.2 * self.level)
        for i in range(len(polygons)):
            color = self.get_color(i)
            if is_checked("show-boxes") and self.level <= 5:
                canvas.draw_box(*get_box(polygons[i]), color, 0.8, (4, 4))
            canvas.draw_line(polygons[i], color, width)
        if self.level <= 3:
            for i in range(len(polygons)):
                for point in polygons[i][1:-1]:
                    canvas.draw_point(point, self.get_color(i), 3.5)
        # the common points of the neighbours
        if self.level <= 5:
            for polygon in polygons[1:]:
                canvas.draw_point(polygon[0], colors.CURVE, 4)

    # two neighbours never have the same color
    @staticmethod
    def get_color(index: int) -> str:
        if index % 2 == 0:
            return colors.LEFT
        return colors.RIGHT

    def get_result(self) -> str:
        rows = []
        previous = 0
        for level in self.result["levels"]:
            distance = level["distance"]
            ratio = "–"
            if previous > 1e-9 and distance > 1e-9:
                ratio = write_number(previous / distance) + " пъти"
            rows.append([level["level"], level["parts"], write_number(distance, 6), ratio])
            previous = distance
        return ("<h2>Сходимост на полигоните</h2>" +
            write_table(["Ниво k", "Полигони", "Разстояние до кривата", "Намалява"], rows) +
            "<p>Разстоянието е най-голямото между контролна точка <i>b<sub>i</sub></i> " +
            "и точката от нейното парче за параметър <i>i/n</i>.</p>")
