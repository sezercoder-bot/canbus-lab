# CANBus Lab

[MIT License](LICENSE) · Türkçe / English

C++17 simülatörü 12 saniyelik kurgu bir sürüş üretir. Python 3.10+ bu akışı çözer ve tarayıcıda açılan üç grafik çizer. Donanım gerekmez.

The C++17 simulator produces a synthetic drive. The Python decoder writes three standalone charts. All data stays in files or pipes. The frame layout is fictional.

```sh
g++ -std=c++17 -O2 simulate.cpp -o simulate
./simulate > drive.csv
python3 dashboard.py < drive.csv > drive.html
```

Open `drive.html` in a browser. Expect 121 samples, a peak of 90 km/h, 4400 rpm and 72 °C. Modify the wave amplitude to see how the charts change.

| Byte | Değer / Signal |
| --- | --- |
| 0–1 | Hız / speed in 0.1 km/h, little endian |
| 2–3 | Devir / rpm, little endian |
| 4 | Sıcaklık / temperature °C |
| 5–6 | Ayrılmış / reserved |
| 7 | Sıra / sequence |

`321` is the hexadecimal identifier in this CSV. Time is in milliseconds.
