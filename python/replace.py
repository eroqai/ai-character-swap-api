#!/usr/bin/env python3
"""Replace the people in a video with your characters through the eroq API (eroq Replace Pro).

    export EROQ_API_KEY=eroq_sk_...
    python replace.py dance.mp4 --character char:9c1e...
    python replace.py dance.mp4 --character char:9c1e... --character char:5b1d... \\
        --target "the dancer on the left" --target "the dancer on the right"
    python replace.py https://www.tiktok.com/@creator/video/7419999999999999999 --character char:9c1e... --start 3 --seconds 8
    python replace.py dance.mp4 --face me.jpg --heads-only --resolution 1080p

What it does, in order:
  1. A link (TikTok, Instagram Reel, YouTube Short) is brought in with POST /v1/uploads/link (free).
  2. The clip is cut to one shot of 2-10 s and converted to 24 fps with ffmpeg (Replace Pro's input),
     then uploaded with POST /v1/uploads (free within your plan's storage).
  3. Each --face photo becomes a character (POST /v1/uploads + POST /v1/characters, both free).
     A character made in the studio from several photos, with its identity sheet, holds the face
     better: pass it with --character char:<id> (GET /v1/characters lists yours).
  4. With several people and no --target, the first frame is read for free
     (POST /v1/videos/edits/people) to say who each character replaces.
  5. The price is shown (read live from GET /v1/models) and asked for; then POST /v1/videos/edits
     charges and answers 202 with a job id, polled on GET /v1/videos/generations/{id} (free).
     A failed render refunds itself.

Needs Python 3.8+, `requests`, and ffmpeg/ffprobe on the PATH (skip step 2 with --no-prepare
for a clip that is already 2-10 s at 24 fps).

Use your own face, a fictional character, or someone who has agreed: eroq's policy is fiction only;
nothing involving minors, no real identifiable people without consent, nothing illegal
(https://eroq.ai/legal/aup). Only bring clips you have the right to use.

Docs: https://eroq.ai/docs/video-edits  ·  https://eroq.ai/docs/uploads  ·  https://eroq.ai/docs/video-status
"""

import argparse
import base64
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time

import requests

API = os.environ.get("EROQ_API_URL", "https://eroq.ai").rstrip("/") + "/v1"
MODEL = "eroq-replace-pro"
MIN_SECONDS, MAX_SECONDS, GRACE = 2, 10, 0.15  # billed: whole seconds after a 0.15 s grace, 2 at least
IMAGE_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}


def client() -> requests.Session:
    key = os.environ.get("EROQ_API_KEY")
    if not key:
        sys.exit("Set EROQ_API_KEY first (see https://eroq.ai/docs/authentication).")
    session = requests.Session()
    session.headers["Authorization"] = f"Bearer {key}"
    return session


def call(session: requests.Session, method: str, path: str, **kwargs) -> requests.Response:
    """One API call. Waits out a 429 (Retry-After) and stops on an error answer."""
    timeout = kwargs.pop("timeout", 120)
    while True:
        res = session.request(method, API + path, timeout=timeout, **kwargs)
        if res.status_code == 429:
            wait = float(res.headers.get("Retry-After", "10"))
            print(f"rate limited, retrying in {wait:g}s", file=sys.stderr)
            time.sleep(wait)
            continue
        if res.status_code >= 400:
            try:
                body = res.json()
            except ValueError:
                body = {}
            error = body.get("error") or {}
            sys.exit(f"HTTP {res.status_code} {error.get('code', '')}: "
                     f"{error.get('message') or body.get('message') or res.text[:300]}")
        return res


def need(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        sys.exit(f"{tool} is not on the PATH: install ffmpeg, or pass --no-prepare with a clip "
                 f"that is already {MIN_SECONDS}-{MAX_SECONDS} s at 24 fps")
    return path


def probe_seconds(path: str) -> float:
    out = subprocess.run([need("ffprobe"), "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def prepare(path: str, start: float, seconds: float, workdir: str) -> str:
    """Cut one shot and convert it to 24 fps H.264 + AAC, the input Replace Pro takes."""
    length = probe_seconds(path) - start
    take = min(seconds or MAX_SECONDS, MAX_SECONDS, length)
    if take < MIN_SECONDS:
        sys.exit(f"only {length:.1f} s of clip after --start: Replace Pro takes {MIN_SECONDS}-{MAX_SECONDS} s")
    out = os.path.join(workdir, "source-24fps.mp4")
    subprocess.run([need("ffmpeg"), "-v", "error", "-y", "-ss", f"{start}", "-i", path, "-t", f"{take}",
                    "-vf", "fps=24", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    return out


def import_link(session: requests.Session, url: str) -> dict:
    """POST /v1/uploads/link: 201 with the file, or 202 with an id to poll."""
    res = call(session, "POST", "/uploads/link", json={"url": url})
    body = res.json()
    while body.get("status") != "succeeded":
        if body.get("status") == "failed":
            error = body.get("error") or {}
            sys.exit(f"the link could not be read: {error.get('message') or body}")
        time.sleep(3)
        body = call(session, "GET", f"/uploads/link/{body['id']}").json()
    source = body.get("source") or {}
    print(f"imported {source.get('platform', 'link')}: {source.get('seconds', '?')} s, "
          f"{source.get('width', '?')}x{source.get('height', '?')}")
    return body["file"]


def download(url: str, path: str) -> None:
    with requests.get(url, stream=True, timeout=600) as res:
        res.raise_for_status()
        with open(path, "wb") as out:
            for chunk in res.iter_content(chunk_size=1 << 20):
                out.write(chunk)


def upload_clip(session: requests.Session, path: str) -> dict:
    """The clip as the raw request body (Replace Pro takes 64 MB at most, so it is read whole)."""
    with open(path, "rb") as f:
        body = f.read()
    res = call(session, "POST", "/uploads", data=body, timeout=600,
               params={"filename": os.path.basename(path)}, headers={"Content-Type": "video/mp4"})
    return res.json()["file"]


def upload_image(session: requests.Session, path: str) -> dict:
    kind = IMAGE_TYPES.get(os.path.splitext(path)[1].lower())
    if not kind:
        sys.exit(f"{path}: a face photo must be a .jpg, .png or .webp")
    with open(path, "rb") as f:
        body = f.read()
    res = call(session, "POST", "/uploads", files={"file": (os.path.basename(path), body, kind)})
    return res.json()["file"]


def character_from_face(session: requests.Session, photo: str) -> str:
    """A character whose card is this photo (free). Without an identity sheet it holds the face less well."""
    file = upload_image(session, photo)
    name = "Cast " + os.path.splitext(os.path.basename(photo))[0][:60]
    created = call(session, "POST", "/characters", json={"name": name, "avatarUrl": file["url"]}).json()
    print(f"character {name}: char:{created['id']}")
    return f"char:{created['id']}"


def read_people(session: requests.Session, clip: str, count: int, workdir: str) -> list:
    """Free: one frame of the clip, read left to right ('who' = where each person is and what they do)."""
    frame = os.path.join(workdir, "frame.jpg")
    subprocess.run([need("ffmpeg"), "-v", "error", "-y", "-i", clip, "-frames:v", "1",
                    "-vf", "scale='min(1280,iw)':-2", "-q:v", "3", frame], check=True)
    with open(frame, "rb") as f:
        data_uri = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
    people = call(session, "POST", "/videos/edits/people", json={"frame": data_uri, "people": count}).json()["people"]
    return [person.get("who") for person in people][:count]


def rate(session: requests.Session, resolution: str) -> int:
    for model in call(session, "GET", "/models").json()["data"]:
        if model["id"] == MODEL:
            return model["video_pricing"]["credits_per_second"][resolution]
    sys.exit(f"{MODEL} is not in GET /v1/models")


def wait_for(session: requests.Session, job_id: str, every: float = 10, timeout: float = 5400) -> dict:
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        job = call(session, "GET", f"/videos/generations/{job_id}").json()
        if job["status"] in ("succeeded", "failed"):
            return job
        if job.get("phase") != last:
            last = job.get("phase")
            print(f"{job_id}: {last or job['status']}")
        time.sleep(every)
    sys.exit(f"{job_id}: still processing after {timeout:.0f}s - poll it again later")


def main() -> None:
    parser = argparse.ArgumentParser(description="Replace the people in a clip with your characters (eroq Replace Pro).")
    parser.add_argument("clip", help="a local MP4/MOV, or a public TikTok, Instagram Reel or YouTube Short link")
    parser.add_argument("--character", action="append", default=[], help="char:<id>, one per person replaced (up to 4)")
    parser.add_argument("--face", action="append", default=[], help="a face photo you have the right to use; becomes a character")
    parser.add_argument("--target", action="append", default=[], help="who each character replaces, by place and action, same order")
    parser.add_argument("--heads-only", action="store_true", help="keep the clip's clothes: only the heads are swapped")
    parser.add_argument("--resolution", default="768p", choices=["768p", "1080p"])
    parser.add_argument("--start", type=float, default=0, help="where the shot starts in the clip, in seconds")
    parser.add_argument("--seconds", type=float, default=0, help=f"length of the shot, {MIN_SECONDS}-{MAX_SECONDS} s (default: up to {MAX_SECONDS})")
    parser.add_argument("--note", default="", help='a short note, e.g. "they both laugh at the end"')
    parser.add_argument("--no-prepare", action="store_true", help="send the clip as it is (already 2-10 s at 24 fps)")
    parser.add_argument("--yes", action="store_true", help="do not ask before charging")
    parser.add_argument("--out", default="replaced", help="output file name, without extension")
    args = parser.parse_args()

    if not args.character and not args.face:
        sys.exit("name who goes in: --character char:<id> or --face photo.jpg (one per person, up to 4)")
    session = client()

    with tempfile.TemporaryDirectory() as workdir:
        is_link = args.clip.startswith(("http://", "https://"))
        local = None
        if is_link:
            file = import_link(session, args.clip)
            if args.no_prepare:
                source = f"upload:{file['id']}"
            else:
                local = os.path.join(workdir, "link.mp4")
                download(file["url"], local)
        else:
            local = args.clip
        if local:
            clip = local if args.no_prepare else prepare(local, args.start, args.seconds, workdir)
            source = f"upload:{upload_clip(session, clip)['id']}"
            print(f"clip uploaded as {source}")

        cast = args.character + [character_from_face(session, face) for face in args.face]
        if len(cast) > 4:
            sys.exit("Replace Pro replaces up to 4 people per clip")
        targets = args.target
        if not targets and len(cast) > 1 and local and shutil.which("ffmpeg"):
            targets = read_people(session, clip, len(cast), workdir)
            print("who is replaced: " + "; ".join(str(t) for t in targets))

        per_second = rate(session, args.resolution)
        if local and shutil.which("ffprobe"):
            billed = max(MIN_SECONDS, math.ceil(probe_seconds(clip) - GRACE))
            price = f"{billed} s x {per_second} credits = {billed * per_second} credits"
        else:
            price = f"{per_second} credits per second of clip"
        print(f"{MODEL} at {args.resolution}: {price}")
        if not args.yes and input("Start the render? [y/N] ").strip().lower() != "y":
            sys.exit("stopped, nothing was charged")

        body = {"model": MODEL, "source": source, "sheets": cast, "resolution": args.resolution}
        if targets:
            body["targets"] = targets
        if args.heads_only:
            body["outfits"] = [{"mode": "source"} for _ in cast]
        if args.note:
            body["prompt"] = args.note
        started = call(session, "POST", "/videos/edits", json=body).json()
        usage = started.get("usage", {})
        print(f"{started['model']}, {started.get('duration')}: {usage.get('credits_spent')} credits spent, "
              f"{usage.get('credits_remaining')} left - job {started['id']}")

    job = wait_for(session, started["id"])
    if job["status"] == "failed":
        error = job.get("error") or {}
        sys.exit(f"failed ({error.get('code')}): {error.get('message')} - credits refunded")
    if not job.get("data"):
        sys.exit("succeeded, but the file is no longer served: poll the job again for a fresh link")
    item = job["data"][0]
    path = args.out + ".mp4"
    download(item["url"], path)
    print(f"saved {path}")
    if item.get("library_id"):
        print(f"in your library as {item['library_id']}")


if __name__ == "__main__":
    main()
