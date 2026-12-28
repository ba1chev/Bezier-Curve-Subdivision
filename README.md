# Bezier-Curve-Subdivision

Subdivision of a Bézier curve. Course project for Computer Aided Geometric Design at FMI,
Sofia University, winter semester 2026/2027.

- `docs/subdivision_algorithm_documentation_yoan_baychev.pdf`: the mathematics with proofs, a
  description of the program and a user guide (in Bulgarian).
- `docs/subdivision_algorithm_app_yoan_baychev.html`: the visualization in 2D and 3D. It opens directly
  in a browser, without a server and without internet.

## Structure

- `src/bezier`: the algorithm in C++
- `src/view`: the 2D and 3D scenes in Python
- `src/page`: HTML, CSS and a little JavaScript, which only loads the rest
- `src/tools`: Python scripts, which build the page and the figures for the documentation
- `docs`: the finished HTML and PDF files, and the source of the documentation in LaTeX
- `tests`: the tests
- `third_party/micropython`: the Python interpreter for the browser

## Build

```
make                                            # the program for the terminal
make run FILE=tests/split/lecture_example.txt   # one example
make test                                       # all tests
make page                                       # the HTML file, needs Docker and Python
make documentation                              # the PDF file, needs Python and Tectonic
```
