#include "simulation.h"
#include <string>

int main(int argc, char **argv) {
  std::string mode = argc > 1 ? argv[1] : "classic";
  if (argc > 2 || (mode != "classic" && mode != "city" &&
                   mode != "cruise" && mode != "gaps")) {
    std::cerr << "Usage: simulate [classic|city|cruise|gaps]\n";
    return 2;
  }
  simulate(std::cout, mode);
  return std::cout ? 0 : 1;
}
