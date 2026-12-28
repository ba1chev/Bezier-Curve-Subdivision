import sys
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from tikz_picture import TikzPicture


PROJECT = Path(__file__).resolve().parent.parent.parent
# the cameras and the colors are the same as in the page
sys.path.append(str(PROJECT / "src" / "view"))

import colors
from camera_3d import Camera3D


CUBIC = [[0, 0], [0, 2], [8, 2], [4, 0]]
LETTER = [[6, 5], [1, 7], [-2, 3], [9, 3.4], [6, -1], [0, 1]]
SPACE_CUBIC = [[-3, -2, 0], [3, -3, 1], [3, 3, 3], [-3, 2, 4]]

# centimeters for one unit, the cubic curve is stretched to have more space for the labels
CUBIC_SCALE = (1.35, 2)
SMALL_SCALE = (0.82, 1.2)
LETTER_SCALE = (0.85, 0.85)

# left and right already mean something else in TikZ
COLOR_NAMES = {"LEFT": "leftpart", "RIGHT": "rightpart"}


# makes everything in the documentation which is calculated or copied from the code
class FigureBuilder:
    def __init__(self, directory: Path) -> None:
        self.directory = directory

    def build(self) -> None:
        self.directory.mkdir(parents=True, exist_ok=True)
        self.write_colors()
        self.build_casteljau()
        self.build_split()
        self.build_refinement()
        self.build_interval()
        self.build_intersection()
        self.build_space_split()
        self.build_convergence()
        self.copy_functions()

    # the results are from the C++ program
    @staticmethod
    def run(command: str, points: list) -> dict:
        rows = [command] + [" ".join([str(number) for number in point]) for point in points]
        with TemporaryDirectory() as directory:
            request = Path(directory) / "request.txt"
            request.write_text("\n".join(rows), encoding="utf-8")
            finished = subprocess.run([str(PROJECT / "build" / "bezier"), str(request)],
                capture_output=True, text=True, check=True)
        return json.loads(finished.stdout)

    # only the first two coordinates
    @staticmethod
    def scale(points: list, factors: tuple) -> list:
        return [(point[0] * factors[0], point[1] * factors[1]) for point in points]

    def write_colors(self) -> None:
        rows = []
        for name in ("CONTROL", "CURVE", "LEFT", "RIGHT", "SCHEME", "COMMON", "PLANE", "HALO"):
            value = getattr(colors, name)[1:].upper()
            rows.append(f"\\definecolor{{{COLOR_NAMES.get(name, name.lower())}}}{{HTML}}{{{value}}}")
        (self.directory / "colors.tex").write_text("\n".join(rows) + "\n", encoding="utf-8")

    def draw_control_points(self, picture: TikzPicture, points: list, sides: list) -> None:
        for i in range(len(points)):
            picture.draw_point(points[i], "dot=control")
            picture.draw_label(points[i], f"$\\mathbf{{b}}_{i}$", sides[i])

    # the algorithm of de Casteljau for the example from the lectures
    def build_casteljau(self) -> None:
        picture = TikzPicture()
        scheme = self.run("split 0.5", CUBIC)["scheme"]
        picture.draw_line(self.scale(self.run("curve 80", CUBIC)["points"], CUBIC_SCALE), "curve")
        picture.draw_line(self.scale(CUBIC, CUBIC_SCALE), "polygon")
        sides = {(1, 0): "left", (1, 1): "above", (1, 2): "below right",
            (2, 0): "above", (2, 1): "above right", (3, 0): "below"}
        for r in range(1, 4):
            row = self.scale(scheme[r], CUBIC_SCALE)
            if len(row) > 1:
                picture.draw_line(row, "scheme")
            for i in range(len(row)):
                picture.draw_point(row[i], "dot=curve")
                picture.draw_label(row[i], f"$\\mathbf{{b}}_{i}^{r}$", sides[(r, i)])
        self.draw_control_points(picture, self.scale(CUBIC, CUBIC_SCALE),
            ["below", "above", "above", "below"])
        picture.write(self.directory / "casteljau.tex")

    def draw_parts(self, picture: TikzPicture, result: dict, project) -> None:
        for name in ("left", "right"):
            points = self.run("curve 80", result[name])["points"]
            picture.draw_line(project(points), f"part={name}part")
            picture.draw_line(project(result[name]), f"{name}part, thick")

    def build_split(self) -> None:
        picture = TikzPicture()
        result = self.run("split 0.5", CUBIC)
        project = lambda points: self.scale(points, CUBIC_SCALE)
        picture.draw_line(project(CUBIC), "polygon")
        self.draw_parts(picture, result, project)
        left = project(result["left"])
        right = project(result["right"])
        for i, side in ((1, "left"), (2, "above")):
            picture.draw_point(left[i], "dot=leftpart")
            picture.draw_label(left[i], f"$\\color{{leftpart}}\\mathbf{{c}}_{i}$", side)
        for i, side in ((1, "above right"), (2, "below right")):
            picture.draw_point(right[i], "dot=rightpart")
            picture.draw_label(right[i], f"$\\color{{rightpart}}\\mathbf{{d}}_{i}$", side)
        self.draw_control_points(picture, project(CUBIC), ["below", "above", "above", "below"])
        picture.draw_point(left[3], "dot=curve")
        picture.draw_label(left[3], "$\\mathbf{c}_3=\\mathbf{d}_0$", "below")
        picture.draw_label(left[0], "$\\color{leftpart}\\mathbf{c}_0=$", "below left=0pt and 6pt")
        picture.draw_label(right[3], "$\\color{rightpart}=\\mathbf{d}_3$", "below right=0pt and 6pt")
        picture.write(self.directory / "split.tex")

    # the polygons after every level, one picture for each
    def build_refinement(self) -> None:
        curve = self.scale(self.run("curve 80", CUBIC)["points"], SMALL_SCALE)
        for level in range(4):
            picture = TikzPicture()
            picture.draw_line(curve, "halo")
            polygons = self.run(f"refine {level}", CUBIC)["polygons"]
            for i in range(len(polygons)):
                color = ("leftpart", "rightpart")[i % 2]
                polygon = self.scale(polygons[i], SMALL_SCALE)
                picture.draw_line(polygon, f"{color}, thick")
                for point in polygon:
                    picture.draw_point(point, f"small dot={color}")
            picture.write(self.directory / f"refine_{level}.tex")

    def build_interval(self) -> None:
        picture = TikzPicture()
        polygon = self.run("interval 0.2 0.65", CUBIC)["polygon"]
        picture.draw_line(self.scale(CUBIC, CUBIC_SCALE), "polygon")
        picture.draw_line(self.scale(self.run("curve 80", CUBIC)["points"], CUBIC_SCALE), "halo")
        picture.draw_line(self.scale(self.run("curve 80", polygon)["points"], CUBIC_SCALE), "part=leftpart")
        points = self.scale(polygon, CUBIC_SCALE)
        picture.draw_line(points, "leftpart, thick")
        names = ["a,a,a", "a,a,b", "a,b,b", "b,b,b"]
        sides = ["below right", "above", "above", "right"]
        for i in range(4):
            picture.draw_point(points[i], "dot=leftpart")
            picture.draw_label(points[i], f"$\\color{{leftpart}}\\mathbf{{b}}({names[i]})$", sides[i])
        self.draw_control_points(picture, self.scale(CUBIC, CUBIC_SCALE),
            ["below", "above", "above", "below"])
        picture.write(self.directory / "interval.tex")

    # only the boxes until the fourth level are visible
    def build_intersection(self) -> None:
        picture = TikzPicture()
        result = self.run("intersect 0 2 0 -0.15 1 0 0.0001", LETTER)
        picture.draw_line(self.scale([[-3, 1.55], [10, 3.5]], LETTER_SCALE), "plane, thick")
        picture.draw_line(self.scale(LETTER, LETTER_SCALE), "polygon")
        # the divided boxes are over the others, because they have common sides
        for box in sorted(result["boxes"], key=lambda box: box["crossed"]):
            if box["level"] > 4:
                continue
            low, high = self.scale([box["min"], box["max"]], LETTER_SCALE)
            if box["crossed"]:
                picture.draw_box(low, high, "plane")
            else:
                picture.draw_box(low, high, "scheme, dashed")
        picture.draw_line(self.scale(self.run("curve 120", LETTER)["points"], LETTER_SCALE), "curve")
        for common in result["common"]:
            point = self.scale([common["point"]], LETTER_SCALE)[0]
            picture.draw_point(point, "dot=common")
        self.draw_control_points(picture, self.scale(LETTER, LETTER_SCALE),
            ["right", "above", "left", "below right", "below", "left"])
        picture.write(self.directory / "intersection.tex")

    def build_space_split(self) -> None:
        picture = TikzPicture()
        camera = Camera3D()
        # in centimeters and not in pixels
        camera.resize(11, 8)
        camera.fit(SPACE_CUBIC)
        project = lambda points: [(x, -y) for x, y in [camera.project(p) for p in points]]
        for i in range(-4, 5):
            picture.draw_line(project([[i, -4, 0], [i, 4, 0]]), "halo!70")
            picture.draw_line(project([[-4, i, 0], [4, i, 0]]), "halo!70")
        for name, end, side in (("x", [4, 0, 0], "right"), ("y", [0, 4, 0], "right"),
                ("z", [0, 0, 4.6], "left")):
            axis = project([[0, 0, 0], end])
            picture.draw_line(axis, "scheme, ->")
            picture.draw_label(axis[1], f"$\\color{{scheme}}{name}$", side)
        for point in SPACE_CUBIC:
            picture.draw_line(project([point, point[:2] + [0]]), "scheme!60, dashed")

        result = self.run("split 0.4", SPACE_CUBIC)
        picture.draw_line(project(SPACE_CUBIC), "polygon")
        picture.draw_line(project(result["scheme"][1]), "scheme")
        self.draw_parts(picture, result, project)
        for name in ("left", "right"):
            for point in project(result[name])[1:3]:
                picture.draw_point(point, f"dot={name}part")
        picture.draw_point(project([result["point"]])[0], "dot=curve")
        self.draw_control_points(picture, project(SPACE_CUBIC),
            ["left", "below right", "right", "above left"])
        picture.write(self.directory / "space_split.tex")

    # how the distance changes on every level for three curves
    def build_convergence(self) -> None:
        results = [self.run("refine 8", points)["levels"] for points in
            (CUBIC, LETTER, SPACE_CUBIC)]
        rows = []
        for level in range(9):
            cells = [str(level), str(results[0][level]["parts"])]
            for result in results:
                distance = result[level]["distance"]
                cells.append(f"{distance:.6f}")
                if level == 0:
                    cells.append("--")
                else:
                    cells.append(f"{result[level - 1]['distance'] / distance:.2f}")
            rows.append(" & ".join(cells) + " \\\\")
        (self.directory / "convergence.tex").write_text("\n".join(rows) + "\n", encoding="utf-8")

    # the code in the documentation is always the real one
    def copy_functions(self) -> None:
        curve = PROJECT / "src" / "bezier" / "curve"
        scheme = curve / "casteljau_scheme" / "CasteljauScheme.cpp"
        search = (PROJECT / "src" / "bezier" / "subdivision" / "plane_intersection" /
            "PlaneIntersection.cpp")
        self.copy_function(scheme, "CasteljauScheme::CasteljauScheme", "scheme.cpp")
        self.copy_function(scheme, "std::vector<Point> CasteljauScheme::getLeftPolygon",
            "left.cpp")
        self.copy_function(scheme, "std::vector<Point> CasteljauScheme::getRightPolygon",
            "right.cpp")
        self.copy_function(curve / "blossom" / "Blossom.cpp",
            "std::vector<Point> Blossom::getPolygon", "blossom.cpp")
        self.copy_function(search, "void PlaneIntersection::search", "search.cpp")

    def copy_function(self, file: Path, start: str, name: str) -> None:
        rows = file.read_text(encoding="utf-8").split("\n")
        first = [i for i in range(len(rows)) if rows[i].startswith(start)][0]
        # the first row with only a closing bracket is the end of the function
        last = rows.index("}", first)
        (self.directory / name).write_text("\n".join(rows[first:last + 1]) + "\n",
            encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: build_figures.py <directory>")
    FigureBuilder(Path(sys.argv[1])).build()
