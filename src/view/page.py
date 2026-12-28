from js import document


def get(name: str):
    return document.getElementById(name)


# the value of a range input
def get_number(name: str) -> float:
    return float(get(name).value)


def is_checked(name: str) -> bool:
    return bool(get(name).checked)


# without useless zeros at the end
def write_number(number: float, digits: int = 2) -> str:
    text = f"{number:.{digits}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if text == "-0":
        return "0"
    return text


def write_point(point: list, dimension: int) -> str:
    return "(" + ", ".join([write_number(point[i]) for i in range(dimension)]) + ")"


def write_table(titles: list, rows: list) -> str:
    html = "<table><thead><tr>"
    html += "".join([f"<th>{title}</th>" for title in titles]) + "</tr></thead><tbody>"
    for row in rows:
        html += "<tr>" + "".join([f"<td>{cell}</td>" for cell in row]) + "</tr>"
    return html + "</tbody></table>"
