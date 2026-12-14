#pragma once
#include <cmath>
#include <iomanip>
#include <iostream>

inline void simulate(std::ostream &output) {
  output << "ms,id,data\n";
  for (int step = 0; step <= 120; ++step) {
    const double wave = std::sin(step * 3.141592653589793 / 120.0);
    const int speed = std::lround(900 * wave);
    const int rpm = 800 + speed * 4;
    const int temp = 42 + step / 4;
    const int bytes[] = {speed & 255, speed >> 8, rpm & 255, rpm >> 8,
                         temp,        0,          0,         step};
    output << std::dec << step * 100 << ",321," << std::hex
           << std::setfill('0');
    for (int byte : bytes) {
      output << std::setw(2) << byte;
    }
    output << '\n';
  }
}
