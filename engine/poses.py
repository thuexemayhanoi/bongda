"""Pose library shared by the QA sheets and every match. Angles in radians, see stickball.skel()."""
import math

UP = dict(sL=2.7, eL=0.25, sR=2.5, eR=0.4, bL=0.4, bR=0.4)
POSES = dict(
    kick_back=dict(hR=-0.95, kR=1.6, hL=0.15, kL=0.3, lean=0.05, sL=0.9, eL=0.5, sR=-0.6, eR=0.4, bL=0.6),
    kick_through=dict(hR=1.25, kR=0.25, hL=-0.25, kL=0.15, lean=-0.05, sL=-0.7, eL=0.4, sR=0.8, eR=0.5, bL=0.5),
    slide=dict(lean=-0.95, hR=1.5, kR=0.03, hL=1.4, kL=2.85, aR=0.1, sL=-1.5, eL=0.2, bL=0.35, sR=1.2, eR=0.3, bR=0.7, hx=0.5, ptL=1.3),
    header=dict(lean=0.3, hL=-0.45, kL=0.9, hR=-0.25, kR=1.2, sL=1.1, eL=0.5, sR=0.9, eR=0.6, bL=0.9, bR=0.9, hx=0.35, hop=0.75),
    bicycle=dict(pitch=-1.75, lean=0.15, hR=1.75, kR=0.05, hL=0.5, kL=1.25, sL=-0.5, eL=0.1, bL=1.1, sR=-0.6, eR=0.1, bR=1.0, z=2.0, hx=0.35),
    chest=dict(lean=-0.35, hL=0.2, kL=0.45, hR=-0.15, kR=0.35, sL=0.5, eL=0.9, sR=0.5, eR=0.9, bL=1.1, bR=1.1),
    keeper_ready=dict(hL=0.55, kL=1.0, hR=0.55, kR=1.0, aL=0.3, aR=0.3, lean=0.35, sL=0.7, eL=0.7, sR=0.7, eR=0.7, bL=0.7, bR=0.7),
    keeper_dive=dict(roll=-1.15, lean=0.05, hL=-0.15, kL=0.25, hR=0.5, kR=0.9, sL=2.85, eL=0.08, bL=0.1, sR=2.95, eR=0.08, bR=0.12, z=1.38),
    knee_slide=dict(lean=-0.32, hL=0.25, kL=2.0, hR=0.12, kR=1.95, aL=0.28, aR=0.28, sL=0.25, eL=0.25, bL=1.95, sR=0.25, eR=0.25, bR=1.95, hx=-0.12, ptL=1.45, ptR=1.45),
    arms_up=dict(hL=0.12, kL=0.2, hR=0.02, kR=0.25, hop=0.35, **UP),
    despair=dict(sL=2.35, eL=1.75, bL=0.75, sR=2.35, eR=1.75, bR=0.75, hL=0.05, kL=0.1, hR=-0.05, kR=0.1, lean=0.08),
    ref_whistle=dict(sR=1.5, eR=1.9, bR=0.25, sL=0.1, eL=0.2, hL=0.05, kL=0.1, hR=-0.05, kR=0.1),
    ref_point=dict(sR=1.75, eR=0.05, bR=0.15, sL=0.1, eL=0.3, hL=0.1, kL=0.15, hR=-0.1, kR=0.15),
)
