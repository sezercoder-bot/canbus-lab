# CANBus Lab

[MIT License](LICENSE) · Türkçe / English

## Masaüstü / Qt 6 desktop

Açılışta 12 saniyelik kurgu sürüşü **Oynat** düğmesiyle başlat. Grafiği sürükleyerek kare seç veya oynatma hızını 0,5–4× arasında değiştir. **Kesintiye git** bir sonraki sayaç kopmasında durur. **Sinyalleri kaydet** çözülmüş değerleri CSV olarak, **PNG** o anki pencereyi görüntü olarak kaydeder.

The Turkish player uses the recorded timestamps for speed, RPM and temperature. Red markers and breaks in the lines indicate counter gaps. Open a simulated CSV (8 MiB and 50,000 frames maximum) using the fictional layout below. The exported signal table includes a gap flag and uses a different schema. The app has no vehicle connection.

### Debian 13 · Derleme ve kurulum / Build and install

~~~sh
sudo apt install build-essential pkg-config qt6-base-dev python3
make
make test
./replay
~~~

Menü kısayoluyla kurmak istersen aşağıdaki komutları depo kökünde çalıştır. / Optional native package with an application menu entry, built from the repository root.

~~~sh
make deb
sudo apt install ./dist/canbus-lab_0.1.0_$(dpkg --print-architecture).deb
~~~

### CSV ile dene / Load a generated drive

~~~sh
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

## Sürüş senaryoları / Replay fixtures

~~~sh
make simulate
./simulate gaps > interrupted.csv
./replay interrupted.csv
python3 -m unittest test_drives
~~~

`city` dört dur-kalk döngüsü, `cruise` sabit hıza yakın bir sürüş, `gaps` iki kayıt kesintisi üretir. **Kesintiye git** ile 13 ve 44. saniyeleri incele. Varsayılan 12 saniyelik örnek korunur.

Each new scenario spans 60 seconds. In the interrupted drive, 40 samples are omitted. The counter wraps twice and neither wrap should produce a false gap. Use a separate output path for each drive.
