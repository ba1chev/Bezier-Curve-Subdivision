CXX := g++
CXXFLAGS := -std=c++17 -O2 -Wall -Wextra -I. -MMD -MP

TARGET := build/bezier
CHECKS := build/checks
# web.cpp is only for the page
SRCS := $(filter-out src/bezier/web.cpp,$(shell find src/bezier -name "*.cpp"))
OBJS := $(SRCS:%.cpp=build/%.o)
LIBRARY := $(filter-out build/src/bezier/main.o,$(OBJS))

# the same C++ code for the browser, compiled in a container
# so nothing has to be installed except Docker
EMSDK := emscripten/emsdk:7.0.5
EMFLAGS := -std=c++17 -O2 -Wall -Wextra -I. -fwasm-exceptions -sMODULARIZE \
	-sEXPORT_NAME=createBezier -sENVIRONMENT=web -sFILESYSTEM=0 -sALLOW_MEMORY_GROWTH \
	-sEXPORTED_RUNTIME_METHODS=ccall -sINCOMING_MODULE_JS_API=wasmBinary
WEB := build/web/bezier.js
WEB_SRCS := $(filter-out src/bezier/main.cpp,$(shell find src/bezier -name "*.cpp"))

PAGE := docs/subdivision_algorithm_app_yoan_baychev.html
DOCUMENTATION := docs/subdivision_algorithm_documentation_yoan_baychev.pdf

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CXX) $^ -o $@

$(CHECKS): $(LIBRARY) build/tests/checks.o
	$(CXX) $^ -o $@

build/%.o: %.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) -c $< -o $@

$(WEB): $(WEB_SRCS) $(shell find src/bezier -name "*.h")
	@mkdir -p $(dir $@)
	docker run --rm -v "$(CURDIR)":/project -w /project -u $(shell id -u):$(shell id -g) \
		-e EM_CACHE=/tmp/cache $(EMSDK) em++ $(EMFLAGS) $(WEB_SRCS) -o $@

# everything for the browser is in this one file
page: $(PAGE)

$(PAGE): $(WEB) $(wildcard src/view/*.py) $(wildcard src/page/*) src/tools/build_page.py
	python3 src/tools/build_page.py $@

documentation: $(DOCUMENTATION)

# the figures, the tables and the code are taken from the program
$(DOCUMENTATION): $(TARGET) docs/documentation.tex $(wildcard docs/images/*) \
		$(wildcard src/tools/*.py) $(wildcard src/view/*.py)
	python3 src/tools/build_figures.py build/docs
	cp docs/documentation.tex docs/images/* build/docs
	cd build/docs && tectonic documentation.tex
	cp build/docs/documentation.pdf $@

# make run FILE=tests/split/lecture_example.txt
run: $(TARGET)
	./$(TARGET) $(FILE)

test: $(TARGET) $(CHECKS)
	./tests/run.sh
	./$(CHECKS)

clean:
	rm -rf build

-include $(OBJS:.o=.d) build/tests/checks.d

.PHONY: all page documentation run test clean
