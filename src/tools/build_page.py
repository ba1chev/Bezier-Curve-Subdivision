import re
import sys
import json
from pathlib import Path
from base64 import b64encode


PROJECT = Path(__file__).resolve().parent.parent.parent
PAGE = PROJECT / "src" / "page"
VIEW = PROJECT / "src" / "view"
WEB = PROJECT / "build" / "web"
MICROPYTHON = PROJECT / "third_party" / "micropython"


# puts everything in one HTML file, which works without a server and without internet
class PageBuilder:
    def build(self) -> str:
        start = self.fill(self.read(PAGE / "start.js"), {
            "core_wasm": self.encode(WEB / "bezier.wasm"),
            "micropython_wasm": self.encode(MICROPYTHON / "micropython.wasm"),
            "view": self.read_view()
        })
        return self.fill(self.read(PAGE / "index.html"), {
            "style": self.read(PAGE / "style.css"),
            "core": self.escape(self.read(WEB / "bezier.js")),
            "micropython": self.escape(self.read(MICROPYTHON / "micropython.mjs")),
            "start": self.escape(start)
        })

    @staticmethod
    def read(file: Path) -> str:
        return file.read_text(encoding="utf-8")

    @staticmethod
    def encode(file: Path) -> str:
        return b64encode(file.read_bytes()).decode("ascii")

    # the names of the Python files with their code
    def read_view(self) -> str:
        files = {file.name: self.read(file) for file in sorted(VIEW.glob("*.py"))}
        return json.dumps(files, ensure_ascii=False)

    # the text of a script cannot have the end of a script in it
    @staticmethod
    def escape(script: str) -> str:
        return script.replace("</script", "<\\/script")

    # all places are filled at once, so the values are not searched for other places
    @staticmethod
    def fill(template: str, values: dict[str, str]) -> str:
        return re.sub(r"\{\{(\w+)\}\}", lambda place: values[place.group(1)], template)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: build_page.py <output>")
    Path(sys.argv[1]).write_text(PageBuilder().build(), encoding="utf-8")
