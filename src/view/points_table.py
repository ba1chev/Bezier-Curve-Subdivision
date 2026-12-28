from js import document

from page import get, write_number


# the coordinates of the control points, they can be written exactly
class PointsTable:
    # on_change receives the point, the coordinate and its new value
    # on_remove receives the point
    def __init__(self, on_change, on_remove) -> None:
        self.element = get("points")
        self.on_change = on_change
        self.on_remove = on_remove
        # the count of the points and the dimension
        self.shape = (0, 0)
        self.element.addEventListener("change", self.handle_change)
        self.element.addEventListener("click", self.handle_click)

    def show(self, points: list, dimension: int) -> None:
        if self.shape != (len(points), dimension):
            self.shape = (len(points), dimension)
            self.element.innerHTML = self.get_html()
        for i in range(len(points)):
            for j in range(dimension):
                field = get(f"point-{i}-{j}")
                # not changing what is being written at the moment
                if not document.activeElement or document.activeElement.id != field.id:
                    field.value = write_number(points[i][j], 3)

    def get_html(self) -> str:
        count, dimension = self.shape
        html = ""
        for i in range(count):
            html += f"<tr><th><i>b<sub>{i}</sub></i></th>"
            for j in range(dimension):
                name = "xyz"[j]
                html += (f"<td><input id='point-{i}-{j}' type='number' step='0.1' " +
                    f"aria-label='{name} на b{i}'></td>")
            html += (f"<td><button type='button' data-index='{i}' " +
                f"aria-label='Изтрий b{i}' title='Изтрий'>×</button></td></tr>")
        return html

    def handle_change(self, event) -> None:
        i, j = [int(part) for part in event.target.id.split("-")[1:]]
        try:
            value = float(event.target.value)
        except ValueError:
            # an empty field takes back its old value
            value = None
        self.on_change(i, j, value)

    def handle_click(self, event) -> None:
        index = event.target.getAttribute("data-index")
        if index is not None:
            self.on_remove(int(index))
