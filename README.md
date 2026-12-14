# CANBus Lab

[MIT License](LICENSE) · Türkçe / English

C++17 simülatörü 12 saniyelik kurgu bir sürüş üretir. Python 3.10+ bu akışı çözer ve tarayıcıda açılan üç grafik çizer. Donanım gerekmez.

## Qt 6 ile oynat / Desktop replay

Debian üzerinde g++, make, pkg-config ve qt6-base-dev gerekir. Oynatma hızını 0,5–4× arasında değiştir. Sürgü ile kare seç. Sayaç kesintisi varsa **Next gap** düğmesi o karede durur.

Build with Qt 6 Widgets. The player uses the recorded timestamps and displays speed, RPM and temperature at the cursor. Drag to pause or jump between counter gaps. The red markers indicate discontinuities. The test uses a temporary synthetic drive.

~~~sh
make
make test
./simulate > drive.csv
./replay drive.csv
~~~

## HTML seçeneği / HTML alternative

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

## Sayaç kontrolü / Sequence check

Örnek sürüşte sayaç kesintisi sıfırdır. CSV kopyasından 500 ms satırını çıkarıp grafiği yeniden oluştur. İlk kesinti 600 ms olarak gösterilir.

The dashboard counts transitions where the next counter differs from the expected byte, including repeats. A wrap from 255 to 0 is valid. One discontinuity can cover multiple missing frames.

## Testler / Tests

```sh
python3 -m unittest -v
```
