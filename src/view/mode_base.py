from canvas import Canvas


# one of the things shown on the page
class ModeBase:
    def __init__(self) -> None:
        self.dimension = 2
        self.points = []

    # after a new example is chosen
    def reset(self, points: list, dimension: int) -> None:
        pass

    # asking the C++ code, only when something is changed
    def calculate(self, points: list, dimension: int) -> None:
        raise NotImplementedError()

    # many times in a second while the camera moves
    def draw(self, canvas: Canvas) -> None:
        raise NotImplementedError()

    # the HTML under the canvas
    def get_result(self) -> str:
        raise NotImplementedError()

    # points which can be dragged, but are not from the curve
    def get_handles(self) -> list:
        return []

    def move_handle(self, index: int, point: list) -> None:
        pass
