from pathlib import Path


# collects TikZ commands, the points have two coordinates in centimeters
class TikzPicture:
    def __init__(self) -> None:
        self.rows = []

    @staticmethod
    def write_place(point: tuple) -> str:
        return f"({point[0]:.4f},{point[1]:.4f})"

    def draw_line(self, points: list, style: str) -> None:
        path = " -- ".join([self.write_place(point) for point in points])
        self.rows.append(f"\\draw[{style}] {path};")

    def draw_box(self, low: tuple, high: tuple, style: str) -> None:
        self.rows.append(f"\\draw[{style}] {self.write_place(low)} rectangle " +
            f"{self.write_place(high)};")

    def draw_point(self, point: tuple, style: str) -> None:
        self.rows.append(f"\\node[{style}] at {self.write_place(point)} {{}};")

    # side is a position from TikZ, for example above left
    def draw_label(self, point: tuple, text: str, side: str) -> None:
        self.rows.append(f"\\node[{side}, inner sep=4pt] at {self.write_place(point)} {{{text}}};")

    def write(self, file: Path) -> None:
        rows = ["\\begin{tikzpicture}"] + self.rows + ["\\end{tikzpicture}"]
        file.write_text("\n".join(rows) + "\n", encoding="utf-8")
