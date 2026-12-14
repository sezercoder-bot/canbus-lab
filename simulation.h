#pragma once
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>

#include <string_view>

// 10 Hz fictional drive. Keep the counter tied to elapsed time across gaps.
inline void simulate(std::ostream &output, std::string_view mode = "classic") {
  output << "ms,id,data\n";
  int last = mode == "classic" ? 120 : 600;
  for (int step = 0; step <= last; ++step) {
    if (mode == "gaps" && ((step >= 120 && step < 130) ||
                          (step >= 410 && step < 440)))
      continue;
    const double wave = std::sin(step * 3.141592653589793 / 120.0);
    int speed = std::lround(900 * wave);
    if (mode == "city") {
      int phase = step % 150;
      speed = phase < 120 ? std::lround(480 * std::sin(phase * 3.141592653589793 / 120)) : 0;
    } else if (mode != "classic") {
      double ramp = std::min({1., step / 80., (last - step) / 80.});
      speed = std::lround(ramp * (830 + 35 * wave));
    }
    const int rpm = 800 + speed * 4;
    const int temp = 42 + std::min(48, step / 4);
    const int bytes[] = {speed & 255, speed >> 8, rpm & 255, rpm >> 8,
                         temp,        0,          0,         step % 256};
    output << std::dec << step * 100 << ",321," << std::hex
           << std::setfill('0');
    for (int byte : bytes) {
      output << std::setw(2) << byte;
    }
    output << '\n';
  }
}
