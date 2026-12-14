CXXFLAGS ?= -O2 -Wall -Wextra
.PHONY: all test
all: simulate replay
simulate: simulate.cpp simulation.h
	$(CXX) $(CXXFLAGS) -std=c++17 $< -o $@
replay: replay.cpp simulation.h desktop/ui.h
	$(CXX) $(CXXFLAGS) -std=c++17 -fPIC $< -o $@ $(shell pkg-config --cflags --libs Qt6Widgets)
test: all
	@set -e; sample=$$(mktemp); trap 'rm -f "$$sample"' EXIT; \
	./simulate > "$$sample"; QT_QPA_PLATFORM=offscreen ./replay "$$sample" --test
	python3 -m unittest -q

.PHONY: deb
deb: all
	bash desktop/package.sh
