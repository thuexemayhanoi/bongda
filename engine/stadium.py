"""The real grounds of the 23 matches, simplified: bowl shape, tiers, roof, track, outer wall, landmark and landscape.

build(year).inside(...) draws the ground for a match picture (stickball.shot calls it after set_stadium(year)).
build(year).wide(out) draws the opening picture from the air. Facts and sources: data/stadiums.json.
Shapes are drawn from general knowledge of each ground, not to scale. No logos, no sponsor names.
"""

import math
import numpy as np
from . import stickball as e
from .films import Film, all as films

GREY, PALE, SAND, DARK = (0.66, 0.67, 0.68), (0.88, 0.88, 0.86), (0.86, 0.78, 0.64), (0.3, 0.31, 0.36)
CLAY, BLUE, RED, ASH = (0.72, 0.33, 0.2), (0.2, 0.42, 0.72), (0.74, 0.27, 0.22), (0.4, 0.37, 0.35)
PARK, CITY, DESERT, DRY = (0.36, 0.55, 0.3), (0.62, 0.62, 0.58), (0.85, 0.74, 0.56), (0.62, 0.62, 0.38)
ALL = ("far", "near", "left", "right", "corner")
# shape: half length, half width and corner radius of the front row, corners closed or open
# tiers: distance from the front row, height, number of rows, rise per row
# roof: sides covered, cover = share of the stand under it, z = height, top / under colours, style
TRACK, BOWL, TIGHT = (102, 55, 55, True), (70, 50, 48, True), (62, 43, 5, False)
Y = {
    1930: dict(shape=(68, 48, 40, True), tiers=[(0, 1.5, 16, 0.42), (17, 9.5, 20, 0.5), (38, 20.5, 14, 0.55)], seat=(0.78, 0.76, 0.7), wall="ribs", fcol=PALE, land=PARK, trees=260, mark=[("tower", 0, 112)], az=-68),
    1934: dict(shape=TRACK, tiers=[(0, 1.5, 24, 0.45)], seat=(0.82, 0.76, 0.66), wall="arches", fcol=SAND, track=ASH, roof=dict(sides=("near",), cover=0.8, z=20, top=(0.72, 0.4, 0.28), under=(0.5, 0.42, 0.36)), land=PARK, trees=200, hills=(60, (0.45, 0.56, 0.42)), city=60, cityh=16, az=-60),
    1938: dict(shape=(102, 55, 55, False), tiers=[(0, 1.2, 20, 0.45)], ends=[(0, 1.0, 10, 0.4)], seat=(0.74, 0.72, 0.68), wall="plain", fcol=(0.8, 0.74, 0.66), track=ASH, roof=dict(sides=("near", "far"), cover=0.95, z=18, top=(0.5, 0.52, 0.56), under=(0.36, 0.38, 0.42)), land=PARK, trees=160, city=90, cityh=14, az=-55),
    1950: dict(shape=(78, 58, 57, True), tiers=[(0, 1, 16, 0.22), (17, 9, 40, 0.42)], seat=(0.72, 0.73, 0.76), wall="ribs", fcol=PALE, roof=dict(sides=ALL, cover=0.42, z=34, top=(0.8, 0.8, 0.78), under=(0.5, 0.51, 0.54)), land=CITY, trees=120, hills=(420, (0.3, 0.46, 0.4)), peak=True, city=150, cityh=18, az=-70),
    1954: dict(shape=TIGHT, tiers=[(0, 1, 30, 0.42)], seat=(0.6, 0.6, 0.58), wall="plain", fcol=(0.82, 0.8, 0.74), roof=dict(sides=("near",), cover=0.9, z=23, top=(0.46, 0.48, 0.52), under=(0.34, 0.35, 0.4)), land=PARK, trees=220, hills=(130, (0.34, 0.47, 0.42)), mark=[("clock", -84, 62), ("clock", 84, 62)], sky="rain", az=-65),
    1958: dict(shape=TIGHT, tiers=[(0, 1, 13, 0.45), (14, 9, 13, 0.6)], ends=[(0, 1, 20, 0.45)], seat=(0.55, 0.6, 0.68), wall="plain", fcol=(0.9, 0.84, 0.68), roof=dict(sides=("near", "far"), cover=1, z=27, top=(0.36, 0.4, 0.46), under=(0.5, 0.54, 0.6)), land=PARK, trees=260, city=60, cityh=15, az=-55),
    1962: dict(shape=TRACK, tiers=[(0, 1.5, 34, 0.5)], seat=(0.8, 0.76, 0.68), wall="arches", fcol=PALE, track=ASH, land=PARK, trees=200, hills=(520, (0.5, 0.52, 0.62)), snow=True, city=50, cityh=12, az=-75),
    1966: dict(shape=(100, 54, 54, True), tiers=[(0, 1.2, 16, 0.4), (17, 9, 18, 0.55)], seat=(0.62, 0.6, 0.62), wall="arches", fcol=(0.93, 0.92, 0.88), track=(0.7, 0.6, 0.42), roof=dict(sides=ALL, cover=0.95, z=24, top=(0.84, 0.86, 0.88), under=(0.46, 0.48, 0.54), clear=0.3), land=PARK, trees=110, city=130, cityh=12, mark=[("twin", -17, 106), ("twin", 17, 106)], az=-80),
    1970: dict(shape=(66, 47, 40, True), tiers=[(0, 2, 20, 0.55), (21, 16, 22, 0.72), (44, 34, 14, 0.8)], seat=(0.72, 0.73, 0.76), wall="ribs", fcol=(0.74, 0.75, 0.76), roof=dict(sides=ALL, cover=0.7, z=55, top=(0.84, 0.85, 0.86), under=(0.5, 0.52, 0.56)), land=CITY, trees=90, hills=(260, (0.48, 0.5, 0.58)), volcano=True, city=170, cityh=10, az=-72),
    1974: dict(shape=TRACK, tiers=[(0, 1, 34, 0.48)], seat=(0.45, 0.62, 0.42), wall="bank", fcol=(0.44, 0.6, 0.36), track=RED, roof=dict(style="tent", sides=("near",), cover=0.95, z=34, top=(0.78, 0.86, 0.9), under=(0.66, 0.75, 0.8)), land=PARK, trees=230, hills=(50, (0.4, 0.58, 0.36)), mark=[("needle", -520, 700)], city=40, cityh=24, az=-52),
    1978: dict(shape=TRACK, tiers=[(0, 1, 18, 0.45), (20, 14, 20, 0.62)], seat=(0.78, 0.78, 0.76), wall="ribs", fcol=(0.9, 0.89, 0.86), track=RED, pylons=True, land=CITY, trees=170, city=150, cityh=30, water=True, az=-62),
    1982: dict(shape=(62, 43, 10, True), tiers=[(0, 1, 16, 0.5), (15, 12, 14, 0.68), (28, 25, 12, 0.8)], seat=(0.5, 0.55, 0.68), wall="grid", fcol=(0.84, 0.82, 0.76), roof=dict(sides=("near", "left", "right", "corner"), cover=0.62, z=44, top=(0.92, 0.93, 0.95), under=(0.42, 0.45, 0.52)), land=CITY, trees=60, city=200, cityh=34, az=62),
    1990: dict(shape=TRACK, tiers=[(0, 1, 16, 0.45), (18, 11, 28, 0.55)], seat=(0.42, 0.55, 0.78), wall="grid", fcol=(0.86, 0.82, 0.74), track=RED, roof=dict(style="membrane", sides=ALL, cover=0.92, z=35, top=(0.94, 0.95, 0.96), under=(0.68, 0.71, 0.78)), land=PARK, trees=240, hills=(130, (0.24, 0.36, 0.26)), city=50, cityh=16, az=-58),
    1994: dict(shape=(82, 62, 60, True), tiers=[(0, 0.5, 56, 0.42)], seat=(0.62, 0.68, 0.5), wall="bank", fcol=(0.6, 0.58, 0.4), land=DRY, trees=220, hills=(430, (0.56, 0.52, 0.5)), palms=True, az=-70),
    1998: dict(shape=(76, 55, 54, True), tiers=[(0, 1, 20, 0.36), (22, 11, 18, 0.55), (42, 24, 16, 0.68)], seat=(0.52, 0.56, 0.64), wall="glass", fcol=(0.62, 0.68, 0.76), roof=dict(style="disc", sides=ALL, cover=1.0, z=47, top=(0.86, 0.88, 0.9), under=(0.56, 0.6, 0.68)), land=CITY, trees=90, city=190, cityh=18, az=-66),
    2002: dict(shape=TRACK, tiers=[(0, 1, 20, 0.42), (23, 15, 22, 0.66)], seat=(0.45, 0.56, 0.7), wall="grid", fcol=(0.82, 0.84, 0.86), track=RED, roof=dict(sides=ALL, cover=0.55, z=41, top=(0.88, 0.9, 0.93), under=(0.5, 0.54, 0.62)), land=PARK, trees=130, city=170, cityh=46, cityfar=True, az=-64),
    2006: dict(shape=TRACK, tiers=[(0, 1, 22, 0.42), (24, 12, 26, 0.5)], seat=(0.66, 0.65, 0.62), wall="columns", fcol=(0.8, 0.76, 0.66), track=BLUE, roof=dict(style="membrane", sides=ALL, cover=0.95, z=33, top=(0.9, 0.91, 0.92), under=(0.74, 0.76, 0.82), gap=18), land=PARK, trees=330, mark=[("bell", -250, 0)], az=-32),
    2010: dict(shape=(66, 47, 38, True), tiers=[(0, 1, 20, 0.42), (21, 11, 12, 0.6), (33, 20, 20, 0.7)], seat=(0.9, 0.5, 0.18), wall="mosaic", fcol=(0.66, 0.38, 0.2), roof=dict(sides=ALL, cover=0.62, z=48, top=(0.84, 0.74, 0.56), under=(0.6, 0.52, 0.42)), land=DRY, trees=70, hills=(40, (0.66, 0.6, 0.38)), city=40, cityh=30, cityfar=True, az=-70),
    2014: dict(shape=(70, 50, 49, True), tiers=[(0, 1, 28, 0.42), (29, 14, 26, 0.55)], seat=(0.9, 0.8, 0.3), wall="ribs", fcol=PALE, roof=dict(style="membrane", sides=ALL, cover=0.93, z=36, top=(0.97, 0.97, 0.97), under=(0.8, 0.82, 0.86)), land=CITY, trees=140, hills=(420, (0.26, 0.42, 0.36)), peak=True, city=230, cityh=30, az=-70),
    2018: dict(shape=(66, 47, 36, True), tiers=[(0, 1, 30, 0.5), (31, 18, 26, 0.6)], seat=(0.72, 0.24, 0.22), wall="columns", fcol=(0.93, 0.86, 0.7), roof=dict(sides=ALL, cover=0.95, z=43, top=(0.76, 0.78, 0.82), under=(0.42, 0.42, 0.48)), land=PARK, trees=280, water=True, city=120, cityh=44, cityfar=True, az=-64),
    2022: dict(shape=(68, 49, 46, True), tiers=[(0, 1, 24, 0.44), (25, 13, 14, 0.62), (39, 24, 24, 0.72)], seat=(0.62, 0.6, 0.6), wall="gold", fcol=(0.86, 0.66, 0.3), roof=dict(sides=ALL, cover=0.8, z=54, top=(0.94, 0.92, 0.86), under=(0.52, 0.5, 0.5)), land=DESERT, trees=40, city=70, cityh=70, cityfar=True, az=-68),
    2026: dict(shape=(66, 45, 14, True), tiers=[(0, 1, 26, 0.45), (27, 17, 12, 0.66), (38, 28, 22, 0.76)], seat=(0.56, 0.58, 0.62), wall="louvres", fcol=(0.7, 0.72, 0.75), land=CITY, trees=90, water=True, city=150, cityh=120, cityfar=True, az=-66),
}
Y[1986] = {**Y[1970], "seat": (0.68, 0.7, 0.76), "city": 230, "pitch_shadow": True, "az": -58}
# grounds of the club and Euro films (films/*.txt); facts in data/grounds.json
STANDS4 = ("far", "near", "left", "right")
Y.update(
    ataturk=dict(shape=(104, 57, 56, True), tiers=[(0, 1, 26, 0.42), (28, 14, 20, 0.56)], seat=(0.55, 0.58, 0.64), wall="ribs", fcol=(0.84, 0.85, 0.86), track=RED, roof=dict(sides=("near", "far"), cover=0.9, z=40, top=(0.86, 0.88, 0.9), under=(0.5, 0.52, 0.58)), land=DRY, trees=60, hills=(90, (0.5, 0.52, 0.4)), city=30, cityh=26, cityfar=True, az=-64),
    campnou=dict(shape=(72, 52, 50, True), tiers=[(0, 0.5, 26, 0.36), (27, 11, 22, 0.55), (49, 25, 22, 0.72)], seat=(0.34, 0.36, 0.62), wall="ribs", fcol=(0.8, 0.77, 0.7), roof=dict(sides=("near",), cover=0.75, z=50, top=(0.82, 0.83, 0.85), under=(0.44, 0.46, 0.52)), land=CITY, trees=90, city=230, cityh=24, hills=(240, (0.36, 0.48, 0.4)), az=62),
    anfield=dict(shape=(60, 41, 5, False), tiers=[(0, 1, 38, 0.5)], ends=[(0, 1, 34, 0.5)], seat=(0.74, 0.2, 0.2), wall="plain", fcol=(0.62, 0.3, 0.25), roof=dict(sides=STANDS4, cover=0.86, z=27, top=(0.46, 0.48, 0.52), under=(0.34, 0.35, 0.4)), land=CITY, trees=70, city=260, cityh=11, az=-58),
    luzhniki=dict(shape=TRACK, tiers=[(0, 1, 46, 0.46)], seat=(0.78, 0.62, 0.2), wall="columns", fcol=(0.93, 0.86, 0.7), track=RED, roof=dict(sides=ALL, cover=0.95, z=40, top=(0.76, 0.78, 0.82), under=(0.42, 0.42, 0.48)), land=PARK, trees=280, water=True, city=120, cityh=44, cityfar=True, sky="rain", az=-64),
    parcdesprinces=dict(shape=(62, 43, 20, True), tiers=[(0, 1, 18, 0.5), (18, 11, 20, 0.66)], seat=(0.24, 0.27, 0.42), wall="ribs", fcol=(0.74, 0.74, 0.73), roof=dict(sides=ALL, cover=0.92, z=30, top=(0.78, 0.78, 0.77), under=(0.5, 0.5, 0.52)), land=CITY, trees=110, city=230, cityh=22, az=-66),
    berlin={**Y[2006]},
    etihad=dict(shape=(62, 43, 22, True), tiers=[(0, 1, 22, 0.44), (23, 13, 20, 0.6)], seat=(0.45, 0.66, 0.86), wall="glass", fcol=(0.72, 0.78, 0.84), roof=dict(style="membrane", sides=ALL, cover=0.95, z=33, top=(0.86, 0.89, 0.92), under=(0.56, 0.6, 0.68)), land=CITY, trees=120, city=190, cityh=16, pylons=True, az=-62),
    olimpico={**Y[1990]},
    oldtrafford=dict(shape=(61, 42, 8, True), tiers=[(0, 1, 26, 0.46), (27, 15, 22, 0.62)], seat=(0.76, 0.18, 0.2), wall="glass", fcol=(0.66, 0.68, 0.72), roof=dict(sides=ALL, cover=0.94, z=33, top=(0.9, 0.91, 0.93), under=(0.48, 0.5, 0.56)), land=CITY, trees=70, city=200, cityh=14, water=True, az=-60),
    dellealpi=dict(shape=(104, 58, 57, True), tiers=[(0, 1, 18, 0.42), (20, 10, 16, 0.54), (37, 20, 14, 0.62)], seat=(0.5, 0.6, 0.72), wall="grid", fcol=(0.8, 0.8, 0.78), track=RED, roof=dict(style="membrane", sides=ALL, cover=0.7, z=36, top=(0.9, 0.91, 0.93), under=(0.64, 0.67, 0.72)), land=PARK, trees=120, hills=(620, (0.46, 0.5, 0.62)), snow=True, city=80, cityh=26, az=-68),
    cruyffarena=dict(shape=(62, 43, 26, True), tiers=[(0, 1, 22, 0.44), (23, 13, 22, 0.62)], seat=(0.76, 0.2, 0.22), wall="grid", fcol=(0.72, 0.74, 0.77), roof=dict(sides=ALL, cover=1.0, z=36, top=(0.8, 0.83, 0.87), under=(0.4, 0.42, 0.48)), land=CITY, trees=140, city=150, cityh=34, water=True, az=-62),
    bernabeu=dict(shape=(62, 43, 10, True), tiers=[(0, 1, 16, 0.5), (15, 12, 14, 0.68), (28, 25, 16, 0.8)], seat=(0.32, 0.4, 0.64), wall="louvres", fcol=(0.8, 0.82, 0.85), roof=dict(sides=ALL, cover=0.8, z=46, top=(0.86, 0.88, 0.91), under=(0.42, 0.45, 0.52)), land=CITY, trees=60, city=220, cityh=36, az=62),
    sansiro=dict(shape=(63, 44, 9, True), tiers=[(0, 1, 18, 0.46), (18, 11, 20, 0.64), (38, 27, 18, 0.8)], seat=(0.5, 0.52, 0.6), wall="ribs", fcol=(0.8, 0.78, 0.74), roof=dict(sides=ALL, cover=0.82, z=54, top=(0.72, 0.26, 0.24), under=(0.46, 0.4, 0.42)), land=CITY, trees=80, city=190, cityh=26, mark=[("clock", -96, 78), ("clock", 96, 78)], az=-64),
    jamor=dict(shape=(100, 54, 54, True), tiers=[(0, 1, 36, 0.4)], seat=(0.86, 0.82, 0.72), wall="columns", fcol=(0.92, 0.89, 0.8), track=ASH, land=PARK, trees=420, hills=(120, (0.36, 0.5, 0.34)), az=-66),
    puskas=dict(shape=(64, 45, 34, True), tiers=[(0, 1, 24, 0.44), (25, 13, 10, 0.6), (36, 21, 20, 0.7)], seat=(0.38, 0.46, 0.44), wall="ribs", fcol=(0.74, 0.75, 0.76), roof=dict(sides=ALL, cover=0.82, z=46, top=(0.84, 0.85, 0.87), under=(0.5, 0.52, 0.56)), land=CITY, trees=140, city=210, cityh=18, az=-64),
    luz=dict(shape=(62, 43, 24, True), tiers=[(0, 1, 22, 0.44), (22, 12, 12, 0.6), (34, 21, 20, 0.7)], seat=(0.78, 0.2, 0.2), wall="glass", fcol=(0.84, 0.85, 0.87), roof=dict(style="membrane", sides=ALL, cover=0.86, z=42, top=(0.88, 0.9, 0.93), under=(0.6, 0.63, 0.7)), land=CITY, trees=90, city=200, cityh=26, az=-62),
    stadefrance={**Y[1998]},
    wembleyold={**Y[1966]},
    wembley=dict(shape=(64, 45, 30, True), tiers=[(0, 1, 26, 0.44), (27, 13, 10, 0.6), (38, 21, 24, 0.7)], seat=(0.74, 0.18, 0.2), wall="glass", fcol=(0.82, 0.84, 0.87), roof=dict(sides=ALL, cover=0.9, z=50, top=(0.88, 0.9, 0.93), under=(0.5, 0.53, 0.6)), land=CITY, trees=80, city=220, cityh=18, mark=[("arch", 0, 78)], az=-64),
    allianz=dict(shape=(63, 44, 28, True), tiers=[(0, 1, 20, 0.42), (21, 10, 18, 0.56), (40, 21, 16, 0.7)], seat=(0.6, 0.62, 0.66), wall="grid", fcol=(0.93, 0.94, 0.95), roof=dict(style="membrane", sides=ALL, cover=0.95, z=46, top=(0.95, 0.96, 0.97), under=(0.7, 0.73, 0.79)), land=PARK, trees=170, hills=(640, (0.5, 0.54, 0.64)), snow=True, city=110, cityh=16, cityfar=True, az=-62),
    riazor=dict(shape=(62, 43, 12, True), tiers=[(0, 1, 20, 0.46), (21, 13, 16, 0.6)], seat=(0.36, 0.5, 0.76), wall="grid", fcol=(0.86, 0.87, 0.86), roof=dict(sides=ALL, cover=0.8, z=30, top=(0.84, 0.86, 0.88), under=(0.46, 0.5, 0.56)), land=CITY, trees=60, city=190, cityh=26, water=True, az=-62),
    selhurst=dict(shape=(59, 40, 4, False), tiers=[(0, 1, 24, 0.44)], ends=[(0, 1, 16, 0.46), (17, 10, 12, 0.62)], seat=(0.3, 0.32, 0.56), wall="plain", fcol=(0.6, 0.38, 0.32), roof=dict(sides=STANDS4, cover=0.84, z=20, top=(0.5, 0.53, 0.58), under=(0.32, 0.34, 0.4)), land=CITY, trees=130, city=250, cityh=9, az=-60),
    nationala=dict(shape=(64, 45, 32, True), tiers=[(0, 1, 22, 0.42), (23, 12, 10, 0.58), (34, 19, 18, 0.68)], seat=(0.42, 0.48, 0.66), wall="ribs", fcol=(0.86, 0.87, 0.88), roof=dict(style="membrane", sides=ALL, cover=0.94, z=44, top=(0.92, 0.93, 0.95), under=(0.62, 0.65, 0.72)), land=PARK, trees=200, city=150, cityh=26, cityfar=True, az=-64),
    stjames=dict(shape=(60, 41, 6, True), tiers=[(0, 1, 26, 0.48), (27, 15, 26, 0.64)], seat=(0.34, 0.35, 0.38), wall="glass", fcol=(0.8, 0.82, 0.84), roof=dict(sides=("far", "left", "corner"), cover=0.92, z=44, top=(0.88, 0.9, 0.92), under=(0.5, 0.53, 0.58)), land=CITY, trees=80, city=240, cityh=20, water=True, az=-58),
    redstar=dict(shape=(98, 54, 54, True), tiers=[(0, 1, 34, 0.42)], seat=(0.66, 0.6, 0.56), wall="bank", fcol=(0.74, 0.72, 0.66), track=RED, land=CITY, trees=200, city=170, cityh=24, pylons=True, az=-64),
    hampden=dict(shape=(92, 54, 54, True), tiers=[(0, 1, 40, 0.4)], seat=(0.5, 0.48, 0.46), wall="bank", fcol=(0.5, 0.52, 0.42), track=ASH, roof=dict(sides=("near",), cover=0.7, z=24, top=(0.5, 0.52, 0.56), under=(0.34, 0.35, 0.4)), land=CITY, trees=120, city=240, cityh=11, az=62),
    olympisch=dict(shape=(98, 52, 50, True), tiers=[(0, 1, 28, 0.44)], seat=(0.6, 0.44, 0.36), wall="plain", fcol=(0.66, 0.36, 0.28), track=ASH, roof=dict(sides=("near",), cover=0.8, z=22, top=(0.44, 0.44, 0.48), under=(0.32, 0.32, 0.36)), land=CITY, trees=180, city=230, cityh=13, water=True, mark=[("clock", 118, 60)], az=-62),
    whitehartlane=dict(shape=(60, 41, 6, True), tiers=[(0, 1, 18, 0.46), (18, 11, 16, 0.64)], seat=(0.24, 0.3, 0.5), wall="plain", fcol=(0.78, 0.78, 0.76), roof=dict(sides=ALL, cover=0.9, z=27, top=(0.78, 0.8, 0.84), under=(0.4, 0.43, 0.5)), land=CITY, trees=60, city=260, cityh=11, az=-60),
    highbury=dict(shape=(59, 40, 4, False), tiers=[(0, 1, 16, 0.46), (16, 11, 16, 0.6)], ends=[(0, 1, 30, 0.46)], seat=(0.76, 0.2, 0.2), wall="grid", fcol=(0.92, 0.9, 0.84), roof=dict(sides=STANDS4, cover=0.86, z=25, top=(0.82, 0.83, 0.84), under=(0.42, 0.42, 0.46)), land=CITY, trees=80, city=270, cityh=12, mark=[("clock", 96, 34)], az=-58),
    boleyn=dict(shape=(58, 39, 4, False), tiers=[(0, 1, 14, 0.46), (14, 9, 14, 0.6)], ends=[(0, 1, 24, 0.46)], seat=(0.42, 0.16, 0.24), wall="plain", fcol=(0.7, 0.62, 0.56), roof=dict(sides=STANDS4, cover=0.86, z=21, top=(0.5, 0.54, 0.6), under=(0.32, 0.34, 0.4)), land=CITY, trees=70, city=260, cityh=11, az=-60),
    villapark=dict(shape=(60, 41, 5, False), tiers=[(0, 1, 20, 0.46), (20, 12, 16, 0.62)], ends=[(0, 1, 34, 0.48)], seat=(0.42, 0.14, 0.24), wall="plain", fcol=(0.62, 0.3, 0.24), roof=dict(sides=STANDS4, cover=0.88, z=27, top=(0.5, 0.53, 0.58), under=(0.34, 0.35, 0.4)), land=PARK, trees=170, city=200, cityh=11, az=-60),
    stamford=dict(shape=(60, 41, 6, True), tiers=[(0, 1, 18, 0.46), (18, 11, 12, 0.6), (30, 21, 14, 0.7)], seat=(0.2, 0.3, 0.66), wall="grid", fcol=(0.72, 0.6, 0.5), roof=dict(sides=ALL, cover=0.9, z=36, top=(0.84, 0.86, 0.89), under=(0.42, 0.45, 0.52)), land=CITY, trees=90, city=240, cityh=20, az=-60),
    emirates=dict(shape=(64, 45, 30, True), tiers=[(0, 1, 22, 0.42), (23, 12, 8, 0.58), (32, 19, 22, 0.7)], seat=(0.78, 0.16, 0.18), wall="glass", fcol=(0.8, 0.83, 0.86), roof=dict(sides=ALL, cover=0.88, z=42, top=(0.88, 0.9, 0.92), under=(0.5, 0.52, 0.58)), land=CITY, trees=90, city=240, cityh=16, az=-64),
    falmer=dict(shape=(60, 41, 12, True), tiers=[(0, 1, 18, 0.46), (18, 11, 14, 0.62)], seat=(0.22, 0.42, 0.74), wall="grid", fcol=(0.86, 0.87, 0.88), roof=dict(style="membrane", sides=ALL, cover=0.9, z=31, top=(0.93, 0.94, 0.95), under=(0.58, 0.61, 0.68)), land=PARK, trees=280, hills=(260, (0.44, 0.56, 0.36)), city=30, cityh=9, az=-64),
    ullevi=dict(shape=(98, 55, 54, True), tiers=[(0, 1, 24, 0.44), (25, 13, 12, 0.6)], seat=(0.56, 0.6, 0.66), wall="ribs", fcol=(0.84, 0.84, 0.82), track=RED, roof=dict(sides=("near", "far"), cover=0.9, z=36, top=(0.86, 0.87, 0.88), under=(0.5, 0.52, 0.56)), land=CITY, trees=130, city=200, cityh=20, water=True, pylons=True, az=-64),
    olympiapark={**Y[1974]},
    dekuip=dict(shape=(64, 45, 34, True), tiers=[(0, 1, 18, 0.44), (18, 11, 22, 0.62)], seat=(0.58, 0.6, 0.66), wall="grid", fcol=(0.74, 0.76, 0.79), roof=dict(sides=ALL, cover=0.86, z=32, top=(0.8, 0.82, 0.85), under=(0.44, 0.46, 0.52)), land=CITY, trees=140, city=170, cityh=16, water=True, pylons=True, az=-62),
    velodrome=dict(shape=(92, 54, 52, True), tiers=[(0, 1, 34, 0.42)], seat=(0.8, 0.8, 0.78), wall="arches", fcol=(0.9, 0.88, 0.82), track=(0.78, 0.74, 0.66), roof=dict(sides=("near",), cover=0.8, z=24, top=(0.78, 0.79, 0.8), under=(0.48, 0.5, 0.54)), land=CITY, trees=90, hills=(300, (0.66, 0.64, 0.58)), city=230, cityh=22, az=62),
    kyiv=dict(shape=(100, 56, 55, True), tiers=[(0, 1, 24, 0.42), (26, 13, 24, 0.58)], seat=(0.46, 0.56, 0.72), wall="ribs", fcol=(0.84, 0.85, 0.87), track=RED, roof=dict(style="membrane", sides=ALL, cover=0.92, z=44, top=(0.95, 0.95, 0.96), under=(0.7, 0.73, 0.79)), land=CITY, trees=200, city=220, cityh=30, az=-64),
    oaka=dict(shape=(102, 57, 56, True), tiers=[(0, 1, 26, 0.42), (28, 14, 24, 0.56)], seat=(0.66, 0.68, 0.72), wall="columns", fcol=(0.88, 0.87, 0.84), track=RED, land=DRY, trees=160, hills=(420, (0.56, 0.54, 0.5)), city=170, cityh=14, pylons=True, az=-64),
    happel=dict(shape=(102, 56, 55, True), tiers=[(0, 1, 22, 0.42), (23, 11, 14, 0.54), (38, 20, 14, 0.64)], seat=(0.6, 0.64, 0.7), wall="ribs", fcol=(0.86, 0.86, 0.85), track=RED, roof=dict(style="membrane", sides=ALL, cover=0.9, z=36, top=(0.93, 0.94, 0.95), under=(0.6, 0.63, 0.7)), land=PARK, trees=340, water=True, city=110, cityh=22, cityfar=True, az=-64),
    heysel=dict(shape=(100, 55, 54, True), tiers=[(0, 1, 34, 0.42)], seat=(0.66, 0.64, 0.6), wall="arches", fcol=(0.74, 0.5, 0.4), track=RED, roof=dict(sides=("near",), cover=0.8, z=24, top=(0.6, 0.6, 0.62), under=(0.4, 0.4, 0.44)), land=PARK, trees=260, city=120, cityh=16, pylons=True, az=62),
    janbreydel=dict(shape=(58, 39, 4, False), tiers=[(0, 1, 16, 0.46), (16, 10, 12, 0.6)], ends=[(0, 1, 26, 0.46)], seat=(0.24, 0.36, 0.66), wall="grid", fcol=(0.8, 0.82, 0.84), roof=dict(sides=STANDS4, cover=0.88, z=22, top=(0.82, 0.84, 0.86), under=(0.44, 0.46, 0.52)), land=PARK, trees=260, city=80, cityh=9, az=-60),
    parken=dict(shape=(60, 41, 6, True), tiers=[(0, 1, 18, 0.46), (18, 11, 18, 0.64)], seat=(0.5, 0.52, 0.6), wall="glass", fcol=(0.8, 0.82, 0.85), roof=dict(sides=ALL, cover=0.94, z=34, top=(0.84, 0.86, 0.88), under=(0.42, 0.44, 0.5)), land=PARK, trees=200, city=200, cityh=18, az=-62),
    mhparena=dict(shape=(64, 45, 34, True), tiers=[(0, 1, 26, 0.44), (27, 14, 22, 0.6)], seat=(0.62, 0.64, 0.68), wall="ribs", fcol=(0.88, 0.89, 0.9), roof=dict(style="membrane", sides=ALL, cover=0.92, z=38, top=(0.95, 0.96, 0.97), under=(0.66, 0.7, 0.76)), land=PARK, trees=200, hills=(420, (0.42, 0.52, 0.38)), city=130, cityh=18, az=-64),
    riviera=dict(shape=(62, 43, 22, True), tiers=[(0, 1, 18, 0.44), (18, 10, 18, 0.62)], seat=(0.66, 0.7, 0.76), wall="grid", fcol=(0.92, 0.93, 0.94), roof=dict(style="membrane", sides=ALL, cover=0.94, z=34, top=(0.95, 0.96, 0.97), under=(0.72, 0.74, 0.78)), land=DRY, trees=200, hills=(330, (0.46, 0.54, 0.44)), palms=True, city=90, cityh=18, az=-64),
    hampden02=dict(shape=(72, 50, 48, True), tiers=[(0, 1, 34, 0.42)], seat=(0.36, 0.44, 0.7), wall="plain", fcol=(0.76, 0.74, 0.7), roof=dict(sides=ALL, cover=0.86, z=26, top=(0.8, 0.82, 0.85), under=(0.42, 0.45, 0.52)), land=CITY, trees=120, city=240, cityh=11, az=62),
    parcold=dict(shape=(92, 53, 52, True), tiers=[(0, 1, 22, 0.44)], seat=(0.7, 0.62, 0.58), wall="plain", fcol=(0.84, 0.8, 0.72), track=(0.84, 0.6, 0.56), roof=dict(sides=("near", "far"), cover=0.85, z=19, top=(0.5, 0.5, 0.52), under=(0.36, 0.36, 0.4)), land=CITY, trees=120, city=240, cityh=20, az=-62),
)
Y["olympiapark2"], Y["happel08"] = Y["olympiapark"], Y["happel"]
ROW, SEAT = 0.95, 0.74


def mix(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


class Stadium:
    def __init__(s, year, share=0.5):
        s.y, s.k = year, Y[films()[str(year)]["match"]["ground"] if isinstance(year, Film) else year]
        s.cut = s.k["shape"][0] * 0.72 * (1 if share < 0.4 else -1 if share > 0.6 else 0)  # side A's supporters sit right of this x
        s.r = np.random.default_rng(year)
        a, b, r, closed = s.k["shape"]
        s.a, s.b = a, b
        # the front row as a closed line of points with outward directions
        P = []
        def straight(p, q, n, side):
            L = math.dist(p, q)
            m = max(1, round(L / 7))
            for i in range(m):
                f = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                P.append((f(i / m), f((i + 1) / m), n, n, side, i == 0, i == m - 1))
        def arc(cx, cy, t0):
            m = max(3, round((r + 22) * 1.571 / 7))
            for i in range(m):
                t = [t0 + math.pi / 2 * (i + j) / m for j in (0, 1)]
                n = [(math.cos(u), math.sin(u)) for u in t]
                # on a wide bowl the curved part belongs to the ends and sides, on a tight ground it is a corner
                P.append(((cx + r * n[0][0], cy + r * n[0][1]), (cx + r * n[1][0], cy + r * n[1][1]), n[0], n[1], "corner", False, False))
        def side(p, q, n, name):
            if math.dist(p, q) > 0.5:
                straight(p, q, n, name)
        side((a, -(b - r)), (a, b - r), (1, 0), "right")
        arc(a - r, b - r, 0)
        side((a - r, b), (-(a - r), b), (0, 1), "far")
        arc(-(a - r), b - r, math.pi / 2)
        side((-a, b - r), (-a, -(b - r)), (-1, 0), "left")
        arc(-(a - r), -(b - r), math.pi)
        side((-(a - r), -b), (a - r, -b), (0, -1), "near")
        arc(a - r, -(b - r), math.pi * 1.5)
        s.seg = [g for g in (dict(p=np.array(q[0]), q=np.array(q[1]), n=np.array(q[2], float), m=np.array(q[3], float), side=q[4], first=q[5], last=q[6]) for q in P)]
        for i, g in enumerate(s.seg):
            g["i"] = i
            low = not closed and g["side"] in ("corner", "left", "right")
            g["tiers"] = s.k.get("ends", []) if low else s.k["tiers"]
            if not closed and g["side"] == "corner" and r < 20:
                g["tiers"] = []
            if s.k.get("ends") and closed is False and r < 20 and g["side"] in ("left", "right"):
                g["tiers"] = s.k["ends"]
            elif not closed and r < 20 and g["side"] in ("left", "right"):
                g["tiers"] = s.k["tiers"]
            T = g["tiers"]
            g["d"] = T[-1][0] + T[-1][2] * ROW if T else 0
            g["z"] = T[-1][1] + T[-1][2] * T[-1][3] if T else 0
            g["c"] = (g["p"] + g["q"]) / 2
            g["o"] = (g["n"] + g["m"]) / np.linalg.norm(g["n"] + g["m"])
            g["fans"] = s.people(g)
        s.depth = max(g["d"] for g in s.seg)
        s.top = max(g["z"] for g in s.seg)

    # ---- geometry
    def at(s, g, d, z, t):
        "point on a panel: d metres behind the front row, t = 0..1 along it"
        w = g["p"] + (g["q"] - g["p"]) * t + (g["n"] + (g["m"] - g["n"]) * t) * d
        return (w[0], w[1], z)

    def quad(s, g, d0, z0, d1, z1, t0=0, t1=1):
        return [s.at(g, d0, z0, t0), s.at(g, d0, z0, t1), s.at(g, d1, z1, t1), s.at(g, d1, z1, t0)]

    def people(s, g):
        F, base = [], 0
        for d, z, rows, rise in g["tiers"]:
            for r in range(rows):
                dd = d + (r + 0.5) * ROW
                L = math.dist(s.at(g, dd, 0, 0), s.at(g, dd, 0, 1))
                n = int(L / SEAT)
                for i in range(n):
                    if s.r.random() < 0.06:
                        continue
                    x, y, zz = s.at(g, dd, z + r * rise + 1.0, min(1, max(0, (i + 0.5 + s.r.normal(0, 0.09)) / max(n, 1))))
                    away = x < s.cut
                    F.append((x, y, zz, base + r, not away, s.r.random(), s.r.random(), s.r.random()))
            base += rows
        return np.array(F) if F else np.zeros((0, 8))

    def ring(s, d):
        return [s.at(g, d, 0, 0) for g in s.seg]

    def covered(s, g):
        k = s.k.get("roof")
        if not k or not g["tiers"]:
            return False
        gap = k.get("gap")
        if k.get("style") == "tent":
            return g["c"][1] < -14
        if gap and g["c"][0] < 0 and abs(g["c"][1]) < gap:
            return False
        if s.k["shape"][2] > 20 and g["side"] == "corner" and "corner" not in k["sides"]:
            return False
        return g["side"] in k["sides"]

    # ---- drawing
    def ground(s, c, cam, mode, wide=False):
        dim = 0.62 if mode == "night" else 1
        sh = lambda q: [v * dim for v in q]
        e.fill(c, cam.poly([(-4000, -4000, 0), (4000, -4000, 0), (4000, 4000, 0), (-4000, 4000, 0)]), sh(s.k["land"]))
        if wide:
            s.water(c, cam, mode)
            e.fill(c, cam.poly(s.ring(s.depth + 26)), sh((0.74, 0.72, 0.68)))
        e.fill(c, cam.poly(s.ring(1)), sh((0.3, 0.6, 0.26) if s.y in (1950, 1994) else (0.56, 0.56, 0.54)))
        t = s.k.get("track")
        if t:
            loop = lambda a, r: [((a if math.cos(u) >= 0 else -a) + r * math.cos(u), r * math.sin(u), 0) for u in np.linspace(-math.pi / 2, math.pi * 1.5, 97)[:-1]]
            e.fill(c, cam.poly(loop(46, 53)), sh(t))
            for i in range(1, 7):  # lanes
                q = cam.poly(loop(46, 43 + i * 10 / 7))
                if q is not None and not s.y == 1966:
                    c.set_source_rgba(1, 1, 1, 0.5)
                    c.set_line_width(1.1)
                    c.move_to(*q[0])
                    [c.line_to(*v) for v in q[1:]]
                    c.close_path()
                    c.stroke()
            e.fill(c, cam.poly(loop(46, 43)), [v * 0.86 for v in ((0.15, 0.47, 0.2) if mode == "night" else (0.25, 0.62, 0.24))])

    def panel(s, c, cam, g, mode, wide, energy, soft):
        if not g["tiers"]:
            return
        dim = 0.55 if mode == "night" else 1
        o = np.array([*g["o"], 0])
        seen = lambda d, z, n: (cam.p - np.array([*(g["c"] + g["o"] * d), z])) @ n > 0
        seat = [v * dim for v in s.k["seat"]]
        for j, (d, z, rows, rise) in enumerate(g["tiers"]):
            D, Z = d + rows * ROW, z + rows * rise
            lo = 0 if j == 0 else z - 1.6
            if j:  # the dark gangway behind the tier below
                d_, z_, n_, r_ = g["tiers"][j - 1]
                if seen(d, z - 1, -o):
                    e.fill(c, cam.poly(s.quad(g, d_ + n_ * ROW, z_ + n_ * r_, max(d, d_ + n_ * ROW), z - 1.4)), [v * dim * 0.42 for v in GREY])
            if seen(d, z, -o):
                e.fill(c, cam.poly(s.quad(g, d, lo, d, z + 0.6)), [v * dim * 0.9 for v in PALE] if j else [v * dim * 0.7 for v in GREY])
            if seen((d + D) / 2, (z + Z) / 2, np.array([0, 0, D - d]) - o * (Z - z)):
                e.fill(c, cam.poly(s.quad(g, d, z, D, Z)), seat)
                if g["i"] % 3 == 0:  # stairway
                    e.fill(c, cam.poly(s.quad(g, d, z, D, Z, 0, 0.13)), [min(1, v * 1.22) for v in seat])
                n = sum(t[2] for t in g["tiers"][:j])
                F = g["fans"]
                F = F[(F[:, 3] >= n) & (F[:, 3] < n + rows)]
                if g["i"] % 3 == 0 and len(F):  # nobody sits on the stairs
                    u = (F[:, :2] - g["p"]) @ (g["q"] - g["p"]) / ((g["q"] - g["p"]) @ (g["q"] - g["p"]))
                    F = F[u > 0.14] if g["side"] != "corner" else F
                if wide:
                    s.dots(c, cam, F, mode, (cam.p[:2] - g["c"]) @ g["o"] > 0)
                elif len(F):
                    e.fans(c, cam, F, mode, energy, soft)
        if not wide:
            D, Z = g["d"], g["z"]
            if s.covered(g):  # dark back wall under the roof
                e.fill(c, cam.poly(s.quad(g, D, Z, D, s.k["roof"]["z"])), [v * dim for v in (0.4, 0.42, 0.48)])
            elif seen(D, Z, -o):
                e.fill(c, cam.poly(s.quad(g, D, Z, D, Z + 1.2)), [v * dim for v in s.k["fcol"]])
        for end, f in (("first", 0), ("last", 1)):  # the open end of a straight stand
            if g[end] and s.k["shape"][2] < 20 and not s.k["shape"][3]:
                for d, z, rows, rise in g["tiers"]:
                    D, Z = d + rows * ROW, z + rows * rise
                    e.fill(c, cam.poly([s.at(g, d, 0, f), s.at(g, d, z, f), s.at(g, D, Z, f), s.at(g, D, 0, f)]), [v * dim * 0.8 for v in s.k["fcol"]])
        if wide and seen(g["d"], 0, o):
            s.facade(c, cam, g, mode)
        s.cover(c, cam, g, mode, wide)

    def dots(s, c, cam, F, mode, back=False):
        "spectators from the air: a short stroke of clothes and a head"
        if not len(F):
            return
        q, z = cam.P(F[:, :3])
        k = cam.f / z.mean()
        dim = 0.7 if mode == "night" else 1
        A, B = e.crowd_cols("A"), e.crowd_cols("B")
        old = [(0.2, 0.2, 0.24), (0.86, 0.85, 0.8), (0.42, 0.38, 0.34), (0.6, 0.62, 0.66)]  # suits, shirts and hats
        c.set_line_cap(0)
        c.set_line_width(max(1.2, k * 0.5))
        G = {}
        for i in range(len(F)):
            u = F[i, 6]
            muted = u < (0.7 if s.y < 1966 else 0.4 if s.y < 1990 else 0.22)
            G.setdefault((2 if muted else int(F[i, 4]), int(F[i, 5] * 3.99)), []).append(i)
        for (h, n), L in G.items():
            c.set_source_rgb(*[v * dim for v in (B, A, old)[h][n]])
            for i in L:
                c.move_to(q[i, 0], q[i, 1] + k * 0.45)
                c.line_to(q[i, 0], q[i, 1] - k * 0.35)
            c.stroke()
        c.set_source_rgb(*[v * dim for v in ((0.3, 0.25, 0.22) if back else (0.95, 0.8, 0.68))])  # hair or faces
        c.set_line_width(max(1, k * (0.24 if back else 0.34)))
        for i in range(len(F)):
            c.move_to(q[i, 0], q[i, 1] - k * 0.35)
            c.line_to(q[i, 0], q[i, 1] - k * 0.7)
        c.stroke()
        c.set_line_cap(1)

    def cover(s, c, cam, g, mode, wide):
        if not s.covered(g):
            return
        k = s.k["roof"]
        st = k.get("style", "flat")
        D, z = g["d"], k["z"]
        d0, d1 = D * (1 - k["cover"]), D + 4
        dim = (0.86 if st == "membrane" else 0.6) if mode == "night" else 1  # a membrane glows at night
        d1 += {"mosaic": 11.5, "gold": 13.5}.get(s.k["wall"], 0)
        up = cam.p[2] > z
        col = [v * dim for v in (k["top"] if up else k["under"])]
        if st == "disc":
            d0, d1 = D * 0.12, D + 16
        if st == "tent":
            n = 3  # one peak every n panels, hung from a mast behind the stand
            f = lambda t: 1 - abs(((g["i"] + t) % n) / n * 2 - 1)
            pk = [z - 10 + 24 * f(t) ** 1.5 for t in (0, 1)]
            mid = [z - 9 + 9 * f(t) for t in (0, 1)]
            A, B = (d1, d1), (D * 0.45, D * 0.45)
            q1 = [s.at(g, A[0], pk[0], 0), s.at(g, A[1], pk[1], 1), s.at(g, B[1], mid[1], 1), s.at(g, B[0], mid[0], 0)]
            q2 = [s.at(g, B[0], mid[0], 0), s.at(g, B[1], mid[1], 1), s.at(g, d0, z - 12, 1), s.at(g, d0, z - 12, 0)]
            for q, a in ((q1, 0.8), (q2, 0.72)):
                e.fill(c, cam.poly(q), col, a)
                for t in np.linspace(0, 1, 5):
                    for u, v in (((q[0], q[1]), (q[3], q[2])), ((q[0], q[3]), (q[1], q[2]))):
                        a0 = np.array(u[0]) * (1 - t) + np.array(u[1]) * t
                        a1 = np.array(v[0]) * (1 - t) + np.array(v[1]) * t
                        p, w = cam.P([a0, a1])
                        if w.min() > 1:
                            e.line(c, p[0], p[1], 1.3, (0.45, 0.52, 0.58), 0.8)
            if (g["i"] % n) == 1:
                p, w = cam.P([s.at(g, d1 + 6, 0, 0.5), s.at(g, d1 + 6, z + 22, 0.5), s.at(g, d1, z + 13, 0.5)])
                if w.min() > 1:
                    e.line(c, p[0], p[1], max(2, cam.f / w[0] * 1.3), (0.84 * dim, 0.86 * dim, 0.88 * dim))
                    e.line(c, p[1], p[2], 1.5, (0.4, 0.45, 0.5))
            return
        rise = 5 if st == "membrane" else 0 if st == "disc" else 2
        clear = k.get("clear", 0)
        if clear and up:  # see-through front strip
            dm = d0 + (d1 - d0) * clear
            e.fill(c, cam.poly(s.quad(g, d0, z, dm, z + rise * clear)), [v * dim for v in (0.72, 0.82, 0.88)], 0.75)
            e.fill(c, cam.poly(s.quad(g, dm, z + rise * clear, d1, z + rise)), col)
        else:
            e.fill(c, cam.poly(s.quad(g, d0, z, d1, z + rise)), col)
        nb = {"membrane": 2, "disc": 1}.get(st, 1)
        for j in range(nb):  # ribs
            p, w = cam.P([s.at(g, d0, z, j / nb), s.at(g, d1, z + rise, j / nb)])
            if w.min() > 1:
                e.line(c, p[0], p[1], max(1.2, cam.f / w[0] * 0.28), [v * 0.84 for v in col])
        o = np.array([*g["o"], 0])
        for d, zz, n in ((d0, z, -o), (d1, z + rise, o)):  # edges
            if (cam.p - np.array([*(g["c"] + g["o"] * d), zz])) @ n > 0:
                e.fill(c, cam.poly(s.quad(g, d, zz - 1.5, d, zz + 0.2)), [v * dim * 0.93 for v in WHITE_EDGE])
        if st == "disc" and wide and g["i"] % 4 == 0:  # needles
            p, w = cam.P([s.at(g, D + 4, 0, 0), s.at(g, D + 4, z + 19, 0), s.at(g, d1, z, 0)])
            e.line(c, p[0], p[1], max(1.8, cam.f / w[0] * 0.8), (0.9 * dim, 0.92 * dim, 0.95 * dim))
            e.line(c, p[1], p[2], 1.2, (0.7, 0.74, 0.8))
        if mode == "night":  # lamps on the front edge
            p, w = cam.P(s.at(g, d0, z - 1.2, 0.5))
            if w > 1:
                s.lamp(c, p, cam.f / w * (2.6 if wide else 3.2), 0.9)

    def lamp(s, c, q, R, a=1):
        g = e.C.RadialGradient(*q, 0, *q, R)
        for t, col in ((0, (1, 0.98, 0.9, 0.95 * a)), (0.16, (1, 0.95, 0.8, 0.45 * a)), (1, (1, 0.9, 0.7, 0))):
            g.add_color_stop_rgba(t, *col)
        c.set_source(g)
        c.arc(*q, R, 0, 6.29)
        c.fill()

    def facade(s, c, cam, g, mode):
        "outer wall of one panel"
        st, col = s.k["wall"], s.k["fcol"]
        dim = (0.62 if mode == "night" else 1) * (0.86 + 0.14 * float(g["o"] @ np.array([-0.6, -0.8])))
        sh = lambda q, k=1.0: [min(1, v * dim * k) for v in q]
        D, Z = g["d"], g["z"] + 1.2
        if s.covered(g) and s.k["roof"].get("style") not in ("tent",):
            Z = s.k["roof"]["z"] + (0 if s.k["roof"].get("style") == "disc" else 1)
            if s.k["roof"].get("style") == "disc":
                Z = g["z"] + 1
        q = lambda t0, z0, t1, z1, d=D: cam.poly([s.at(g, d, z0, t0), s.at(g, d, z0, t1), s.at(g, d, z1, t1), s.at(g, d, z1, t0)])
        warm = (0.86, 0.7, 0.42) if mode == "night" else None
        if st == "bank":  # grass bank
            e.fill(c, cam.poly(s.quad(g, D, Z, D + 22, 0)), sh(col))
            return
        if st in ("mosaic", "gold"):  # a bowl that leans outwards
            n, m = (4, 9) if st == "mosaic" else (4, 8)
            b = lambda t: 7 + 9 * math.sin(min(1, t * 1.15) * math.pi / 2) if st == "mosaic" else 2 + 15 * t ** 0.8
            r = np.random.default_rng(g["i"] * 7 + 1)
            pal = [(0.78, 0.42, 0.2), (0.62, 0.3, 0.16), (0.85, 0.58, 0.3), (0.5, 0.26, 0.17), (0.72, 0.5, 0.34), (0.9, 0.7, 0.45)]
            for i in range(n):
                for j in range(m):
                    a0, a1 = j / m, (j + 1) / m
                    p = cam.poly([s.at(g, D + b(a0), Z * a0, i / n), s.at(g, D + b(a0), Z * a0, (i + 1) / n), s.at(g, D + b(a1), Z * a1, (i + 1) / n), s.at(g, D + b(a1), Z * a1, i / n)])
                    e.fill(c, p, sh(pal[r.integers(6)]) if st == "mosaic" else sh(mix(col, (1, 0.88, 0.58), 0.45 * ((i + j) % 2) + 0.2 * a0)))
                    if warm and st == "gold" and (i + j) % 2:
                        e.fill(c, cam.poly([s.at(g, D + b(a0), Z * a0 + 1, (i + 0.3) / n), s.at(g, D + b(a0), Z * a0 + 1, (i + 0.7) / n), s.at(g, D + b(a1), Z * a1 - 1, (i + 0.5) / n)]), (1, 0.85, 0.5), 0.85)
            if st == "mosaic":
                p, w = cam.P(s.at(g, D + 8, 1, 0.5))
                s.lamp(c, p, cam.f / w * 7, 0.7)
            return
        e.fill(c, q(0, 0, 1, Z), sh(col))
        gl = warm or sh((0.34, 0.4, 0.48))
        if st == "arches":
            for i in range(2):
                a = 0.12 + i * 0.5
                e.fill(c, q(a, 0, a + 0.26, Z * 0.42), gl)
                p, w = cam.P(s.at(g, D, Z * 0.42, a + 0.13))
                r = math.dist(*cam.P([s.at(g, D, 0, a), s.at(g, D, 0, a + 0.26)])[0]) / 2
                c.arc(*p, r, 0, 6.29)
                c.set_source_rgb(*gl)
                c.fill()
                e.fill(c, q(a + 0.04, Z * 0.66, a + 0.22, Z * 0.84), gl)
        elif st == "ribs":  # leaning concrete frames
            e.fill(c, q(0, 0, 1, Z * 0.9), sh(col, 0.72))
            for z0, z1 in ((0.3, 0.36), (0.62, 0.68), (0.92, 1)):
                e.fill(c, q(0, Z * z0, 1, Z * z1), sh(col))
            for i in range(2):
                a = i * 0.5
                e.fill(c, cam.poly([s.at(g, D + 7, 0, a), s.at(g, D + 7, 0, a + 0.12), s.at(g, D, Z, a + 0.12), s.at(g, D, Z, a)]), sh(col, 1.08))
        elif st == "columns":
            e.fill(c, q(0, Z * 0.08, 1, Z * 0.84), warm and sh((0.95, 0.72, 0.4)) or sh(col, 0.58))
            for i in range(3):
                e.fill(c, q(i / 3, 0, i / 3 + 0.13, Z * 0.86), sh(col, 1.05))
            e.fill(c, q(0, Z * 0.84, 1, Z), sh(col))
        elif st in ("grid", "glass"):
            for j in range(4):
                for i in range(2):
                    e.fill(c, q(i / 2 + 0.06, Z * (j + 0.22) / 4, i / 2 + 0.44, Z * (j + 0.8) / 4), gl if warm is None or (g["i"] * 5 + i * 3 + j * 7) % 5 < (4 if st == "glass" else 2) else sh((0.34, 0.4, 0.48)))
        elif st == "louvres":
            for j in range(14):
                e.fill(c, q(0, Z * j / 14, 1, Z * (j + 0.42) / 14), sh(col, 0.72))
            e.fill(c, q(0, 0, 1, Z * 0.14), gl)
        elif st == "plain":
            for i in range(2):
                e.fill(c, q(i / 2 + 0.12, Z * 0.5, i / 2 + 0.36, Z * 0.72), gl)

    # ---- landscape
    def horizon(s, c, cam, mode, scale=1):
        k = s.k.get("hills")
        if not k:
            return
        h, col = k
        h *= scale
        dim = 0.5 if mode == "night" else 1
        r = np.random.default_rng(s.y % 100 if s.y not in (1970, 1986, 1950, 2014) else 5)
        for lay, (R, sc, tint) in enumerate(((3200, 1.0, 0.35), (2300, 0.55, 0.1))):
            A = np.linspace(0, 2 * math.pi, 241)
            H = np.zeros(241)
            for f in (3, 5, 9, 16, 31, 57):
                H += np.sin(A * f + r.uniform(0, 6.28)) / f ** 0.75
            H = np.clip(0.55 + 0.42 * H / H.std() * 0.55, 0.12, None) * h * sc
            if s.k.get("peak") and lay == 0:  # steep rounded peaks of Rio
                H = H * 0.5
                for a0, w, top in ((1.2, 0.05, 1.9), (1.36, 0.09, 1.1), (1.75, 0.035, 1.35), (2.0, 0.1, 1.2)):
                    H = np.maximum(H, h * top * np.exp(-(np.abs(A - a0) / w) ** 2.4))
            if s.k.get("volcano") and lay == 0:
                H = H * 0.35
                for a0, w, top in ((1.1, 0.2, 1.9), (1.62, 0.26, 1.5)):
                    H = np.maximum(H, h * top * np.clip(1 - np.abs(A - a0) / w, 0, 0.88))
            haze = (0.74, 0.84, 0.92) if mode != "night" else (0.4, 0.34, 0.5)
            cc = [v * dim for v in mix(col, haze, tint)]
            for i in range(240):
                a, b = A[i], A[i + 1]
                P = lambda t, z: (R * math.cos(t), R * math.sin(t), z)
                e.fill(c, cam.poly([P(a, -5), P(b + 0.002, -5), P(b + 0.002, H[i + 1]), P(a, H[i])]), cc)
                snow = s.k.get("snow") and lay == 0 and h * 0.5 or s.k.get("volcano") and lay == 0 and h * 1.25
                if snow and max(H[i], H[i + 1]) > snow:
                    jag = lambda n: snow + h * 0.09 * math.sin(n * 2.4) + h * 0.05 * math.sin(n * 5.1)
                    lo = (min(H[i], jag(i)), min(H[i + 1], jag(i + 1)))
                    e.fill(c, cam.poly([P(a, lo[0]), P(b + 0.002, lo[1]), P(b + 0.002, H[i + 1]), P(a, H[i])]), [v * dim for v in (0.95, 0.97, 1)])

    def water(s, c, cam, mode):
        if s.k.get("water"):
            col = (0.18, 0.24, 0.4) if mode == "night" else (0.42, 0.62, 0.78)
            y0, y1 = (330, 440) if s.y != 1978 else (520, 4000)
            e.fill(c, cam.poly([(-3500, y0 + 160, 0), (3500, y0 - 40, 0), (3500, y1 - 40, 0), (-3500, y1 + 160, 0)]), col)

    def scenery(s, mode):
        "trees and houses as (distance key, kind, x, y, size...)"
        r = np.random.default_rng(s.y + 1)
        L = []
        lim = s.a + s.depth + 34
        for i in range(s.k.get("trees", 0)):
            a, d = r.uniform(0, 6.283), lim + 6 + 330 * r.random() ** 1.4
            L.append(("palm" if s.k.get("palms") and i % 3 == 0 else "tree", d * math.cos(a), d * math.sin(a) * 0.94, r.uniform(4.5, 8), r.random()))
        far = s.k.get("cityfar")
        for i in range(s.k.get("city", 0)):
            a, d = r.uniform(0, 6.283), (900 + 900 * r.random()) if far and i % 5 else lim + 50 + 700 * r.random()
            h = s.k["cityh"] * r.uniform(0.35, 1.2) * (1 if not far or i % 5 else 0.3)
            if far and i % 5 and r.random() < 0.25:
                h *= 1.7
            L.append(("house", d * math.cos(a), d * math.sin(a), h, r.random()))
        if s.k.get("water"):
            y0, y1 = (330, 440) if s.y != 1978 else (520, 4000)
            L = [q for q in L if not y0 - 60 - q[1] * 0.029 < q[2] - 60 < y1 + 40]
        for k, x, y in s.k.get("mark", []):
            L.append((k, x, y, 0, 0))
        if s.k.get("pylons"):
            L += [("pylon", x, y, 0, 0) for x in (-150, 150) for y in (-100, 100)]
        return L

    def box(s, c, cam, x, y, w, d, z0, z1, col, dim=1):
        X, Y_ = (x - w / 2, x + w / 2), (y - d / 2, y + d / 2)
        for n, k, P in (
            ((0, -1), 0.95, [(X[0], Y_[0]), (X[1], Y_[0])]), ((0, 1), 0.7, [(X[0], Y_[1]), (X[1], Y_[1])]),
            ((1, 0), 0.76, [(X[1], Y_[0]), (X[1], Y_[1])]), ((-1, 0), 0.86, [(X[0], Y_[0]), (X[0], Y_[1])]),
        ):
            if (cam.p[0] - P[0][0]) * n[0] + (cam.p[1] - P[0][1]) * n[1] > 0:
                (a, b), (p, q) = P
                e.fill(c, cam.poly([(a, b, z0), (p, q, z0), (p, q, z1), (a, b, z1)]), [v * k * dim for v in col])
        if cam.p[2] > z1:
            e.fill(c, cam.poly([(X[0], Y_[0], z1), (X[1], Y_[0], z1), (X[1], Y_[1], z1), (X[0], Y_[1], z1)]), [min(1, v * 1.06) * dim for v in col])

    def thing(s, c, cam, q, mode):
        k, x, y, h, u = q
        dim = 0.5 if mode == "night" else 1
        if (np.array([x, y, 0]) - cam.p) @ cam.d < 20:
            return
        if k in ("tree", "palm"):
            p, z = cam.P([(x, y, 0), (x, y, h)])
            w = cam.f / z[0]
            col = mix((0.2, 0.42, 0.2), (0.38, 0.55, 0.24), u)
            e.line(c, p[0], p[1], max(1, w * 0.7), [v * dim for v in (0.36, 0.27, 0.2)])
            if k == "palm":
                p, z = cam.P((x, y, h * 2.2))
                e.line(c, cam.P((x, y, 0))[0], p, max(1, w * 0.5), [v * dim for v in (0.45, 0.36, 0.26)])
                for a in np.linspace(0, 6.283, 9)[:-1]:
                    e.line(c, p, (p[0] + math.cos(a) * w * 3.6, p[1] + math.sin(a) * w * 1.9 + w), max(1, w * 0.8), [v * dim for v in (0.28, 0.45, 0.22)])
                return
            for dx, dy, r, t in ((0, 0, 1, 0.8), (-0.25, -0.3, 0.66, 1.12)):
                c.new_sub_path()
                c.arc(p[1][0] + dx * w * h * 0.6, p[1][1] + dy * w * h * 0.6, w * h * 0.62 * r, 0, 6.29)
                c.set_source_rgb(*[min(1, v * dim * t) for v in col])
                c.fill()
        elif k == "house":
            col = mix((0.86, 0.82, 0.74), (0.62, 0.68, 0.76), u) if s.y > 1965 else mix((0.86, 0.8, 0.7), (0.74, 0.6, 0.5), u)
            far = math.hypot(x, y) > 850
            if far:
                col = mix(col, (0.76, 0.85, 0.93) if mode != "night" else (0.5, 0.44, 0.6), 0.4)
            w = 16 + 22 * u if not far else 36 + 40 * u
            s.box(c, cam, x, y, w, w * 0.7, 0, h, col, dim)
            if mode == "night":
                r = np.random.default_rng(int(u * 1e6))
                for _ in range(10):
                    a, zz = r.uniform(-0.4, 0.4) * w, r.uniform(0.1, 0.92) * h
                    p, z = cam.P((x + a, y - w * 0.35, zz))
                    v = max(1.2, cam.f / z * 1.5)
                    c.rectangle(p[0], p[1], v, v)
                c.set_source_rgba(1, 0.85, 0.5, 0.9)
                c.fill()
        elif k == "tower":  # slim tower with a balcony for every storey, wings at the foot
            white = (0.96, 0.95, 0.9)
            s.box(c, cam, x, y, 44, 9, 0, 34, white)
            s.box(c, cam, x, y - 1, 9, 9, 0, 96, white)
            for i in range(9):
                s.box(c, cam, x, y - 1, 13, 12, 42 + i * 6, 43.6 + i * 6, (0.85, 0.84, 0.8))
            s.box(c, cam, x, y - 1, 1, 1, 96, 112, (0.5, 0.5, 0.5))
            p, z = cam.P([(x, y, 104), (x + 11, y, 108), (x + 11, y, 101)])
            e.fill(c, cam.poly([(x, y, 111), (x + 12, y, 111), (x + 12, y, 104), (x, y, 104)]), (0.45, 0.72, 0.92))
        elif k == "clock":
            s.box(c, cam, x, y, 8, 8, 0, 42, (0.78, 0.78, 0.74))
            s.box(c, cam, x, y, 11, 11, 42, 53, (0.92, 0.92, 0.88))
            for n in ((0, -5.7), (5.7, 0), (-5.7, 0)):
                o = np.array([*n, 0])
                if (cam.p - np.array([x, y, 47]) - o) @ o > 0:
                    t = np.array([-n[1], n[0], 0]) / 5.7
                    C = np.array([x, y, 47.5]) + o
                    ring = [C + (t * math.cos(a) + np.array([0, 0, 1]) * math.sin(a)) * 4.3 for a in np.linspace(0, 6.283, 25)[:-1]]
                    e.fill(c, cam.poly(ring), (0.12, 0.12, 0.16))
                    e.fill(c, cam.poly([C + (v - C) * 0.86 for v in ring]), (1, 1, 0.96))
                    p, z = cam.P([C, C + np.array([0, 0, 3.2]), C + t * 2.3])
                    e.line(c, p[0], p[1], 2.4, (0.1, 0.1, 0.14))
                    e.line(c, p[0], p[2], 2.8, (0.1, 0.1, 0.14))
        elif k == "arch":  # one steel arch from end to end behind the far stand
            H_, W_ = 118, 142
            Z = [(x + W_ * math.cos(t), y + 16 * math.sin(t), H_ * math.sin(t)) for t in np.linspace(0, math.pi, 37)]
            for i, (p, q) in enumerate(zip(Z, Z[1:])):
                g = 2.6
                n = np.array([-(q[2] - p[2]), 0, q[0] - p[0]]); n = n / np.linalg.norm(n) * g
                e.fill(c, cam.poly([tuple(np.array(p) + n), tuple(np.array(q) + n), tuple(np.array(q) - n), tuple(np.array(p) - n)]), (0.97, 0.97, 0.98) if i % 2 else (0.8, 0.83, 0.87))
        elif k == "twin":  # white tower with a ribbed dome and a flagpole
            white = (0.97, 0.96, 0.92)
            s.box(c, cam, x, y, 17, 14, 0, 38, white)
            for i in (-1, 0, 1):
                s.box(c, cam, x + i * 5, y - 7.2, 2, 0.4, 14, 33, (0.55, 0.58, 0.62))
            s.box(c, cam, x, y, 19, 16, 38, 40, (0.88, 0.87, 0.83))
            for j in range(6):
                a0, a1 = j / 6 * 1.571, (j + 1) / 6 * 1.571
                R = 7
                for i in range(16):
                    b0, b1 = i / 16 * 6.283, (i + 1) / 16 * 6.283
                    if (cam.p[0] - x) * math.cos((b0 + b1) / 2) + (cam.p[1] - y) * math.sin((b0 + b1) / 2) < 0:
                        continue
                    P = lambda b, a: (x + R * math.cos(b) * math.cos(a), y + R * math.sin(b) * math.cos(a), 40 + 8 * math.sin(a))
                    e.fill(c, cam.poly([P(b0, a0), P(b1, a0), P(b1, a1), P(b0, a1)]), white if i % 2 else (0.84, 0.84, 0.82))
            s.box(c, cam, x, y, 0.7, 0.7, 48, 62, (0.6, 0.6, 0.6))
            e.fill(c, cam.poly([(x, y, 62), (x + 9, y, 62), (x + 9, y, 56.5), (x, y, 56.5)]), (0.8, 0.2, 0.2))
        elif k == "needle":  # television tower
            s.box(c, cam, x, y, 9, 9, 0, 185, (0.8, 0.8, 0.8), dim)
            s.box(c, cam, x, y, 24, 24, 168, 178, (0.9, 0.9, 0.9), dim)
            s.box(c, cam, x, y, 18, 18, 184, 192, (0.86, 0.86, 0.86), dim)
            s.box(c, cam, x, y, 4, 4, 192, 262, (0.86, 0.4, 0.34), dim)
        elif k == "bell":
            s.box(c, cam, x, y, 11, 11, 0, 77, (0.84, 0.8, 0.7), 0.75)
            for z in (56, 66):
                s.box(c, cam, x, y, 11.4, 5, z, z + 7, (1, 0.8, 0.45), 0.95)
        elif k == "pylon":
            s.box(c, cam, x, y, 2.4, 2.4, 0, 52, (0.7, 0.72, 0.75), dim)
            s.box(c, cam, x, y, 13, 3, 52, 61, (0.95, 0.95, 0.9), dim)

    def cast(s, c, cam):
        "1986: the shadow of the loudspeakers hanging over the centre circle at noon"
        if s.k.get("pitch_shadow"):
            ink = (0.05, 0.16, 0.06)
            e.fill(c, cam.poly([(2.6 * math.cos(a), 2.6 * math.sin(a), 0) for a in np.linspace(0, 6.283, 20)[:-1]]), ink, 0.4)
            for i in range(8):
                a = i * math.pi / 4 + 0.2
                u, v = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
                e.fill(c, cam.poly([u * 2 + v * 0.3, u * 8.4 + v * 0.55, u * 8.4 - v * 0.55, u * 2 - v * 0.3]), ink, 0.36)

    def rain(s, c):
        if s.k.get("sky") == "rain":
            r = np.random.default_rng(1)
            for x, y, v in zip(r.uniform(0, e.W, 420), r.uniform(0, e.H, 420), r.uniform(1300, 1800, 420)):
                y = (y + v * e.TM) % e.H
                e.line(c, (x, y), (x - 5, y + 24), 1.2, (1, 1, 1), 0.34)

    def flagpoles(s, wide=False):
        A, B = e.TEAM["A"]["sh"], e.TEAM["B"]["sh"]
        L = []
        for g in s.seg:
            if g["tiers"] and g["i"] % 5 == 2 and g["side"] != "near":
                d, z, rows, rise = g["tiers"][0]
                x, y, z = s.at(g, d + rows * ROW * 0.6, z + rows * rise * 0.6 + 1, 0.5)
                L.append((x, y, z, B if x < s.cut else A if g["i"] % 2 else e.WHITE, g["i"]))
        return L

    def order(s, cam):
        return sorted(s.seg, key=lambda g: -math.dist(cam.p[:2], g["c"] + g["o"] * g["d"] / 2))

    def inside(s, c, cam, mode, energy, soft=False):
        "everything behind the boards, seen from inside the ground"
        s.horizon(c, cam, mode)
        for q in s.k.get("mark", []):
            s.thing(c, cam, (*q, 0, 0), mode)
        s.ground(c, cam, mode)
        for g in s.order(cam):
            if (cam.p[:2] - g["c"]) @ g["o"] < 0:  # not the stand the camera is standing in
                s.panel(c, cam, g, mode, False, energy, soft)
        e.flags(c, cam, mode, s.flagpoles())
        if mode == "night" and not s.k.get("roof"):
            for x in (-90, 90):
                s.lamp(c, cam.P((x, 80, 45))[0], 120)

    def cam(s):
        "the opening shot, from the air"
        a = math.radians(s.k["az"])
        L = s.a + s.depth
        R, h = L * 2.42, L * 1.1
        d = math.radians(18.6)  # looking down
        p = (R * math.cos(a), R * math.sin(a), h)
        return e.Cam(p, (p[0] - math.cos(a) * math.cos(d), p[1] - math.sin(a) * math.cos(d), h - math.sin(d)), 1380)

    def wide(s, out, mode="day", cam=None, over=None):
        import cv2
        cam = cam or s.cam()
        S, c = e.surf()
        e.sky(c, cam, mode)
        s.horizon(c, cam, mode, 0.5)
        s.ground(c, cam, mode, True)
        y0 = e.H / 2 + cam.f * cam.d[2] / math.hypot(*cam.d[:2])  # haze below the horizon
        g = e.C.LinearGradient(0, y0, 0, y0 + 230)
        hz = (0.3, 0.27, 0.42) if mode == "night" else (0.8, 0.88, 0.94)
        g.add_color_stop_rgba(0, *hz, 0.85)
        g.add_color_stop_rgba(1, *hz, 0)
        c.set_source(g)
        c.rectangle(0, y0, e.W, 230)
        c.fill()
        L = sorted(s.scenery(mode), key=lambda q: -math.dist(cam.p[:2], q[1:3]))
        d0 = math.dist(cam.p[:2], (0, 0))
        for q in L:
            if math.dist(cam.p[:2], q[1:3]) >= d0:
                s.thing(c, cam, q, mode)
        e.pitch(c, cam, mode)
        s.cast(c, cam)
        e.boards(c, cam)
        e.goal(c, cam, end=1)
        e.goal(c, cam, end=-1)
        for g in s.order(cam):
            s.panel(c, cam, g, mode, True, 0.3, False)
        for q in L:
            if math.dist(cam.p[:2], q[1:3]) < d0:
                s.thing(c, cam, q, mode)
        img = e.arr(S)
        s.rain(c)
        if mode == "night":
            b = cv2.GaussianBlur(cv2.resize(cv2.subtract(img, 190), (e.W // 4, e.H // 4)), (0, 0), 8)
            img[:] = cv2.add(img, cv2.resize(b, (e.W, e.H)))
        S.mark_dirty()
        if over:
            over(c)
        S.flush()
        if out:
            cv2.imwrite(out, e.arr(S)[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 92])
        return e.arr(S).copy()  # the picture must outlive its surface


WHITE_EDGE = (0.96, 0.96, 0.97)
CACHE = {}


def build(year, share=0.5):
    "share: how much of the crowd is with side A (hosts get most of it)"
    if (year, share) not in CACHE:
        CACHE[year, share] = Stadium(year, share)
    return CACHE[year, share]
