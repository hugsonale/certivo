"""Turns a source clip into a degraded clip with ffmpeg. Needs the ffmpeg and ffprobe programs."""
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

from . import loss
from .conditions import LIGHTING

FFMPEG = os.environ.get("EDGE_BENCH_FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("EDGE_BENCH_FFPROBE", "ffprobe")


class DegradeError(RuntimeError):
    pass


def ffmpeg_available():
    return shutil.which(FFMPEG) is not None and shutil.which(FFPROBE) is not None


def _run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise DegradeError(f"Command failed: {' '.join(cmd)}\n{r.stderr[-1500:]}")
    return r


def ffmpeg_version():
    return _run([FFMPEG, "-version"]).stdout.splitlines()[0]


def probe(path):
    r = _run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-count_packets",
              "-show_entries", "stream=width,height,nb_read_packets,duration:format=duration",
              "-of", "json", str(path)])
    d = json.loads(r.stdout)
    s = d["streams"][0]
    dur = float(s.get("duration") or d["format"]["duration"])
    return {"width": int(s["width"]), "height": int(s["height"]), "packets": int(s["nb_read_packets"]), "duration": dur}


def encoder_args(codec, kbps, keyint):
    b = f"{kbps}k"
    if codec == "h264":  # constrained-baseline style, low-latency, like a call
        return ["-c:v", "libx264", "-profile:v", "baseline", "-preset", "ultrafast", "-tune", "zerolatency",
                "-b:v", b, "-maxrate", b, "-bufsize", f"{max(kbps // 2, 50)}k", "-g", str(keyint), "-threads", "1"]
    if codec == "vp8":
        return ["-c:v", "libvpx", "-deadline", "realtime", "-cpu-used", "5", "-b:v", b, "-maxrate", b,
                "-g", str(keyint), "-error-resilient", "1", "-threads", "1"]
    if codec == "vp9":
        return ["-c:v", "libvpx-vp9", "-deadline", "realtime", "-cpu-used", "8", "-b:v", b, "-maxrate", b,
                "-g", str(keyint), "-error-resilient", "1", "-row-mt", "0", "-threads", "1"]
    raise DegradeError(f"Unknown codec {codec}")


def prefilter_args(cond, fps):
    """Frame rate, even size, optional resize and lighting. Output is lossless."""
    vf = [f"fps={fps}"]
    vf.append(f"scale=-2:{cond.height}" if cond.height else "scale=trunc(iw/2)*2:trunc(ih/2)*2")
    if LIGHTING[cond.lighting]:
        vf.append(LIGHTING[cond.lighting])
    vf.append("format=yuv420p")
    return ",".join(vf)


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def degrade(src, dst, cond, clip_id, fps, keyint, workdir):
    """Write the degraded clip to dst (lossless .mkv). Returns a record describing what was done."""
    src, dst, work = Path(src), Path(dst), Path(workdir)
    work.mkdir(parents=True, exist_ok=True)
    dst.parent.mkdir(parents=True, exist_ok=True)
    base = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-an"]
    lossless = ["-c:v", "ffv1", "-level", "3", "-pix_fmt", "yuv420p", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-map_metadata", "-1"]
    rec = {"clip_id": clip_id, "condition_id": cond.id, "packets": None, "dropped_packets": 0}
    if not cond.codec:  # clean: only normalise frame rate and size, no lossy step
        _run(base + ["-vf", prefilter_args(cond, fps)] + lossless + [str(dst)])
    else:
        pre = work / f"{clip_id}.{cond.id}.pre.mkv"
        _run(base + ["-vf", prefilter_args(cond, fps)] + lossless + [str(pre)])
        ext = {"vp8": "webm", "vp9": "webm", "h264": "mkv"}[cond.codec]
        segs = []
        if len(cond.bitrate_kbps) == 1:
            seg = work / f"{clip_id}.{cond.id}.s0.{ext}"
            _run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(pre)]
                 + encoder_args(cond.codec, cond.bitrate_kbps[0], keyint) + [str(seg)])
            segs.append(seg)
            joined = seg
        else:
            dur = probe(pre)["duration"]
            cut = round(dur * cond.switch_at, 3)
            for k, (ss, tt) in enumerate([(0, cut), (cut, None)]):
                seg = work / f"{clip_id}.{cond.id}.s{k}.{ext}"
                t_args = ["-ss", str(ss)] + (["-t", str(tt)] if tt else [])
                _run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y"] + t_args + ["-i", str(pre)]
                     + encoder_args(cond.codec, cond.bitrate_kbps[k], keyint) + [str(seg)])
                segs.append(seg)
            listing = work / f"{clip_id}.{cond.id}.list.txt"
            listing.write_text("".join(f"file '{s.resolve().as_posix()}'\n" for s in segs), encoding="utf-8")
            joined = work / f"{clip_id}.{cond.id}.joined.{ext}"
            _run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                  "-i", str(listing), "-c", "copy", str(joined)])
        n = probe(joined)["packets"]
        dropped = loss.drop_indices(n, cond.loss, cond.burst, f"{clip_id}|{cond.id}")
        rec.update(packets=n, dropped_packets=len(dropped))
        bsf = ["-bsf:v", f"noise=drop='{loss.to_ffmpeg_expr(dropped)}'"] if dropped else []
        # cfr + fixed rate makes lost frames show as freezes, as a stalled call would
        _run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(joined), "-c", "copy"]
             + bsf + [str(work / f"{clip_id}.{cond.id}.lossy.{ext}")])
        expected = probe(pre)["packets"]  # lossless source: one packet per frame
        # tpad repeats the last frame if the final packets were lost, so every clip keeps its full length
        _run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-err_detect", "ignore_err",
              "-i", str(work / f"{clip_id}.{cond.id}.lossy.{ext}"), "-fps_mode", "cfr", "-r", str(fps),
              "-vf", "tpad=stop=-1:stop_mode=clone", "-frames:v", str(expected)]
             + lossless + [str(dst)])
        for f in work.glob(f"{clip_id}.{cond.id}.*"):
            f.unlink()
    info = probe(dst)
    rec.update(width=info["width"], height=info["height"], sha256=_sha256(dst))
    return rec
