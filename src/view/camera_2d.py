from box import get_box
from camera_base import CameraBase


# in pixels, left empty around the points
PADDING = 70


class Camera2D(CameraBase):
    def fit(self, points: list) -> None:
        low, high = get_box(points)
        self.center = [(low[i] + high[i]) / 2 for i in range(3)]
        self.scale = min(max(self.width - 2 * PADDING, 50) / max(high[0] - low[0], 0.001),
            max(self.height - 2 * PADDING, 50) / max(high[1] - low[1], 0.001))

    def project(self, point: list) -> tuple:
        # the y axis of the screen goes down
        return (self.width / 2 + (point[0] - self.center[0]) * self.scale,
            self.height / 2 - (point[1] - self.center[1]) * self.scale)

    def move(self, point: list, x: float, y: float) -> list:
        return [point[0] + x / self.scale, point[1] - y / self.scale, 0]

    # the point which is on this place of the screen
    def unproject(self, x: float, y: float) -> list:
        return self.move(self.center, x - self.width / 2, y - self.height / 2)

    def drag(self, x: float, y: float) -> None:
        self.center = self.move(self.center, -x, -y)

    def zoom(self, factor: float, x: float, y: float) -> None:
        before = self.unproject(x, y)
        self.scale *= factor
        after = self.unproject(x, y)
        self.center = [self.center[i] + before[i] - after[i] for i in range(3)]
