# the smallest and the biggest coordinates of the points
def get_box(points: list) -> tuple:
    low = [min([point[i] for point in points]) for i in range(3)]
    high = [max([point[i] for point in points]) for i in range(3)]
    return low, high
