from math import cos, pi, sin, sqrt

from box import get_box
from camera_base import CameraBase


# in radians for one pixel
ROTATION_SPEED = 0.008
MAX_ELEVATION = pi / 2 - 0.01


# turns around the center and looks at it, the z axis goes up
class Camera3D(CameraBase):
    def __init__(self) -> None:
        super().__init__()
        self.azimuth = -0.9
        self.elevation = 0.42
        # from the eye to the center
        self.distance = 10
        self.update_axes()

    # the directions of the screen in the space
    def update_axes(self) -> None:
        a = self.azimuth
        e = self.elevation
        self.right = [-sin(a), cos(a), 0]
        self.up = [-sin(e) * cos(a), -sin(e) * sin(a), cos(e)]
        self.back = [cos(e) * cos(a), cos(e) * sin(a), sin(e)]

    def fit(self, points: list) -> None:
        low, high = get_box(points)
        self.center = [(low[i] + high[i]) / 2 for i in range(3)]
        diagonal = max(sqrt(sum([(high[i] - low[i]) ** 2 for i in range(3)])), 0.001)
        # far enough, so the perspective is not too strong
        self.distance = 3 * diagonal
        self.scale = 0.88 * min(self.width, self.height * 1.25) / diagonal

    # closer objects are bigger
    def get_scale(self, point: list) -> float:
        depth = 0
        for i in range(3):
            depth += (point[i] - self.center[i]) * self.back[i]
        # a point behind the eye stays far on the screen instead of turning around
        return self.scale * self.distance / max(self.distance - depth, 0.05 * self.distance)

    def project(self, point: list) -> tuple:
        dx = point[0] - self.center[0]
        dy = point[1] - self.center[1]
        dz = point[2] - self.center[2]
        right = self.right
        up = self.up
        scale = self.get_scale(point)
        return (self.width / 2 + (dx * right[0] + dy * right[1]) * scale,
            self.height / 2 - (dx * up[0] + dy * up[1] + dz * up[2]) * scale)

    # in the plane which is parallel to the screen
    def move(self, point: list, x: float, y: float) -> list:
        scale = self.get_scale(point)
        return [point[i] + (x * self.right[i] - y * self.up[i]) / scale for i in range(3)]

    # only up or down
    def move_vertically(self, point: list, y: float) -> list:
        length = max(self.up[2], 0.2)
        return [point[0], point[1], point[2] - y / (self.get_scale(point) * length)]

    def drag(self, x: float, y: float) -> None:
        self.azimuth -= x * ROTATION_SPEED
        self.elevation += y * ROTATION_SPEED
        self.elevation = max(-MAX_ELEVATION, min(MAX_ELEVATION, self.elevation))
        self.update_axes()

    def zoom(self, factor: float, x: float, y: float) -> None:
        self.scale *= factor
