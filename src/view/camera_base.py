# decides where a point from the space is on the screen
class CameraBase:
    def __init__(self) -> None:
        # in pixels
        self.width = 1
        self.height = 1
        # how many pixels one unit has
        self.scale = 1
        # the point in the middle of the screen
        self.center = [0, 0, 0]

    def resize(self, width: float, height: float) -> None:
        self.width = width
        self.height = height

    # showing all points
    def fit(self, points: list) -> None:
        raise NotImplementedError()

    def project(self, point: list) -> tuple:
        raise NotImplementedError()

    # the point after its picture is moved on the screen
    def move(self, point: list, x: float, y: float) -> list:
        raise NotImplementedError()

    # dragging the empty space
    def drag(self, x: float, y: float) -> None:
        raise NotImplementedError()

    # the place under the mouse does not move
    def zoom(self, factor: float, x: float, y: float) -> None:
        raise NotImplementedError()
