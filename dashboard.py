"""Render the lab's fictional 0x321 frame stream as a standalone chart."""
import csv
import struct
import sys


def decode(lines):
    previous = -1
    for row in csv.DictReader(lines):
        stamp = int(row["ms"])
        if None in row or row["id"] != "321" or stamp <= previous:
            raise ValueError("Expected ordered 0x321 frames")
        speed, rpm, temp, counter = struct.unpack("<HHB2xB", bytes.fromhex(row["data"]))
        previous = stamp
        yield stamp, speed / 10, rpm, temp, counter


def discontinuities(rows):
    return [current[0] for previous, current in zip(rows, rows[1:])
            if current[4] != (previous[4] + 1) % 256]


def render(rows):
    if len(rows) < 2:
        raise ValueError("At least two frames required")
    duration = rows[-1][0] - rows[0][0]
    print('<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">')
    print('<title>CAN Lab</title><body style="margin:5%;background:#0d141d;color:#fff;font:16px system-ui">')
    print(f'<h1>CAN Lab · 0x321</h1><p>{len(rows)} kare / frames · {duration/1000:g} s</p>')
    gaps = discontinuities(rows)
    first = f" · İlk / First {gaps[0]} ms" if gaps else ""
    print(f"<p>Sayaç kesintileri / Counter discontinuities · {len(gaps)}{first}</p>")
    print('<svg viewBox="0 0 780 550" width="100%" role="img" aria-label="Hız, devir ve sıcaklık">')
    charts = [("Hız / Speed", "km/h", "#67e1bc"), ("Devir / RPM", "rpm", "#ffba69"),
              ("Sıcaklık / Temperature", "°C", "#76b3ff")]
    for index, (label, unit, color) in enumerate(charts, 1):
        base = 167 * index
        values = [row[index] for row in rows]
        peak = max(values)
        points = []
        for row in rows:
            x = 20 + 735 * (row[0] - rows[0][0]) / duration
            y = base - 105 * row[index] / max(1, peak)
            points.append(f"{x:.1f},{y:.1f}")
        print(f'<text x="20" y="{base-125}" fill="{color}" font-size="23">{label} · Max {peak:g} {unit}</text>')
        print(f'<path d="M20 {base}h735" stroke="#4f6277"/>')
        print(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="4"/>')
    print(f'<text x="20" y="535" fill="white">0 s</text><text x="750" y="535" text-anchor="end" fill="white">{duration/1000:g} s</text>')
    print("</svg></body></html>")


if __name__ == "__main__":
    try:
        render(list(decode(sys.stdin)))
    except (ValueError, KeyError, TypeError, struct.error, csv.Error) as error:
        sys.exit(f"Invalid lab CSV: {error}")
