import json

# runBezier from src/bezier/web.cpp, registered by start.js
import bezier_core


# everything about the curves is calculated by the C++ code
# the request has the same format as the files for the program
def run(command: str, points: list) -> dict:
    rows = [command]
    for point in points:
        rows.append(" ".join([repr(coordinate) for coordinate in point]))
    result = json.loads(bezier_core.run("\n".join(rows)))
    if "error" in result:
        raise ValueError(result["error"])
    return result


# enough points to draw a smooth curve
def get_curve(points: list) -> list:
    return run("curve 121", points)["points"]
