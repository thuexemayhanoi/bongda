"""What the pictures of the "what if" films show: results and passages written by longplan/model.py to longplan/sim/*.json."""
import json, os
import numpy as np

BASE = f"{os.path.dirname(os.path.abspath(__file__))}/sim"
load = lambda n: json.load(open(f"{BASE}/{n}.json"))


def passage(name):
    d = load(name)
    return {**{k: np.array(d[k], float) for k in ("t", "x", "y", "b", "line")}, "kicks": d["kicks"], "goals": d["goals"]}


def grid(name):
    "S = result of every dot, C = [name, colour] of each kind"
    if name == "rio":
        S = [0 if a > b else 1 if a == b else 2 for a, b in load("rio")["scores"]]
        return dict(S=S, C=[["Brazil win", "yellow"], ["Draw", "white"], ["Uruguay win", "#8fc4ea"]])
    if name in ("zidane", "zidane10"):
        S = [[0, 2, 1][k] for k in load("zidane")["eleven" if name == "zidane" else "ten"]["first100"]]
        return dict(S=S, C=[["France score", "blue"], ["Penalties", "white"], ["Italy score", "teal"]])
    if name == "golden":
        S = [0 if v <= 15 else 1 if v <= 30 else 2 if v <= 60 else 3 for v in load("golden")["first100"]]
        return dict(S=S, C=[["0-15 min", "green"], ["15-30", "yellow"], ["30-60", "orange"], ["60+", "red"]])
    if name in ("backold", "backnew", "backplay"):
        S = load("backpass")[name[4:]]["first100"]
        return dict(S=S, C=[["Lead kept", "green"], ["Lead lost", "white"]])
    raise KeyError(name)
