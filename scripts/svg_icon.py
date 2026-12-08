"""Offline rasterization of the committed single-contour GitHub SVG.

Supports its M/C/S/A path vocabulary and rejects other input. Curves are
flattened, filled by scanlines and box-filtered into a transparent RGBA TGA.
No optional image library is required by the native build.
"""

import math
import re
import struct
import xml.etree.ElementTree as ET


def contour(path):
    pattern = r"[A-Za-z]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?"
    if re.sub(pattern, "", path).strip(" \t\r\n,"):
        raise ValueError("Invalid icon path syntax")
    tokens = re.findall(pattern, path)
    points, pos, control, command, index = [], complex(0, 0), None, None, 0
    while index < len(tokens):
        if tokens[index].isalpha():
            command = tokens[index]
            index += 1
        if command not in ("M", "C", "c", "S", "s", "A"):
            raise ValueError(f"Unsupported icon command: {command}")
        count = {"M": 2, "C": 6, "S": 4, "A": 7}[command.upper()]
        values = list(map(float, tokens[index:index + count]))
        if len(values) != count:
            raise ValueError("Truncated icon path")
        index += count
        def point(offset):
            value = complex(values[offset], values[offset + 1])
            return pos + value if command.islower() else value
        if command == "M":
            pos = point(0)
            points.append(pos)
            control = None
        elif command.upper() in ("C", "S"):
            if command.upper() == "C":
                c1, c2, end = point(0), point(2), point(4)
            else:
                c1 = pos * 2 - control if control is not None else pos
                c2, end = point(0), point(2)
            for step in range(1, 33):
                t = step / 32
                points.append((1-t)**3 * pos + 3*(1-t)**2*t*c1 + 3*(1-t)*t*t*c2 + t**3*end)
            pos, control = end, c2
        else:
            rx, ry, rotation, large, sweep, x, y = values
            if rotation != 0 or rx <= 0 or ry <= 0 or large not in (0, 1) or sweep not in (0, 1):
                raise ValueError("Unsupported icon arc")
            end = complex(x, y)
            half = (pos - end) / 2
            ratio = half.real**2/rx**2 + half.imag**2/ry**2
            if ratio > 1:
                rx *= math.sqrt(ratio)
                ry *= math.sqrt(ratio)
            factor = math.sqrt(max(0, (rx*rx*ry*ry-rx*rx*half.imag**2-ry*ry*half.real**2) /
                                   (rx*rx*half.imag**2+ry*ry*half.real**2)))
            if large == sweep:
                factor = -factor
            center = (pos+end)/2 + complex(factor*rx*half.imag/ry, -factor*ry*half.real/rx)
            start = math.atan2((pos.imag-center.imag)/ry, (pos.real-center.real)/rx)
            stop = math.atan2((end.imag-center.imag)/ry, (end.real-center.real)/rx)
            delta = (stop-start) % math.tau
            if not sweep and delta > 0:
                delta -= math.tau
            for step in range(1, 65):
                angle = start + delta*step/64
                points.append(center + complex(rx*math.cos(angle), ry*math.sin(angle)))
            pos, control = end, None
    if not points or abs(points[0] - points[-1]) > .01:
        raise ValueError("Expected one closed icon contour")
    return points


def rasterize(source, output, size=64):
    root = ET.parse(source).getroot()
    paths = root.findall("{http://www.w3.org/2000/svg}path")
    if root.attrib.get("viewBox") != "0 0 16 16" or len(paths) != 1:
        raise ValueError("Unexpected GitHub icon geometry")
    points = contour(paths[0].attrib["d"])
    sampling, inset = 4, 2
    side = size * sampling
    points = [complex(inset*sampling, inset*sampling) + p*((size-inset*2)*sampling/16) for p in points]
    coverage = [0] * (size * size)
    for row in range(side):
        y = row + .5
        intersections = []
        for a, b in zip(points, points[1:]):
            if min(a.imag,b.imag) <= y < max(a.imag,b.imag):
                intersections.append(a.real+(y-a.imag)*(b.real-a.real)/(b.imag-a.imag))
        intersections.sort()
        if len(intersections) % 2:
            raise ValueError("Unpaired icon edges")
        for left, right in zip(intersections[::2], intersections[1::2]):
            for x in range(max(0, math.ceil(left-.5)), min(side, math.ceil(right-.5))):
                coverage[(row//sampling)*size+x//sampling] += 1
    pixels = bytearray()
    for value in coverage:
        pixels.extend((0x65, 0x43, 0x17, round(value*255/(sampling*sampling))))
    # Top-origin uncompressed BGRA; the launcher already decodes this format.
    header = struct.pack("<BBBHHBHHHHBB", 0,0,2,0,0,0,0,0,size,size,32,0x28)
    output.write_bytes(header + pixels)
