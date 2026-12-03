"""Degradation conditions: codec, bitrate (and bitrate changes), packet loss, lighting."""
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "conditions_v0.json"

# Applied to the picture BEFORE encoding, as a camera in that room would see it.
LIGHTING = {
    "normal": "",
    "dim": "eq=gamma=0.7:brightness=-0.06,noise=alls=10:allf=t+u",
    "bright": "eq=gamma=1.35:contrast=1.1",
    "noisy": "noise=alls=22:allf=t+u",
}
CODECS = ("vp8", "h264", "vp9")


@dataclass(frozen=True)
class Condition:
    id: str
    codec: str = ""             # empty = no lossy re-encode ("clean")
    bitrate_kbps: tuple = ()
    switch_at: float = 0.5      # fraction of the clip where the bitrate changes
    height: int = 0             # 0 = keep the source height
    loss: float = 0.0
    burst: float = 3.0          # mean burst length, in packets
    lighting: str = "normal"


@dataclass
class ConditionSet:
    version: str
    fps: int
    keyframe_interval: int
    conditions: list = field(default_factory=list)
    sha256: str = ""


def load_conditions(path=None):
    p = Path(path) if path else DEFAULT_PATH
    raw = p.read_bytes()
    doc = json.loads(raw)
    out, ids = [], set()
    for c in doc["conditions"]:
        cond = Condition(
            id=c["id"], codec=c.get("codec", ""), bitrate_kbps=tuple(c.get("bitrate_kbps", ())),
            switch_at=c.get("switch_at", 0.5), height=c.get("height", 0), loss=c.get("loss", 0.0),
            burst=c.get("burst", 3.0), lighting=c.get("lighting", "normal"))
        if cond.id in ids:
            raise ValueError(f"Duplicate condition id {cond.id}")
        ids.add(cond.id)
        if cond.codec and cond.codec not in CODECS:
            raise ValueError(f"{cond.id}: codec must be one of {CODECS}")
        if cond.codec and not 1 <= len(cond.bitrate_kbps) <= 2:
            raise ValueError(f"{cond.id}: give one bitrate, or two for a mid-clip change")
        if not 0.0 <= cond.loss < 0.5:
            raise ValueError(f"{cond.id}: loss must be at least 0 and below 0.5")
        if cond.lighting not in LIGHTING:
            raise ValueError(f"{cond.id}: lighting must be one of {sorted(LIGHTING)}")
        if not cond.codec and (cond.loss or cond.lighting != "normal" or cond.height):
            raise ValueError(f"{cond.id}: a condition with no codec cannot add loss, lighting or resize")
        out.append(cond)
    if not any(c.id == "clean" for c in out):
        raise ValueError("A condition called 'clean' is required (the reference for the threshold).")
    return ConditionSet(version=doc["version"], fps=doc["fps"], keyframe_interval=doc["keyframe_interval_frames"],
                        conditions=out, sha256=hashlib.sha256(raw).hexdigest())
