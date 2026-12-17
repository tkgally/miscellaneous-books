#!/usr/bin/env python3
"""Vendor-neutral model calls: one prompt (with page images named in it by absolute path) -> one reply.

Every tool that asks a model to read a scan (ocr_model.py, ocr_fallback.py, judge.py, quality_audit.py,
audit_sample.py) calls `run()` here, so that a session run by any vendor's agent can do the work through that
vendor's headless command-line tool:

  backend  command line used                                         images
  -------  ------------------------------------------------------    ----------------------------------------
  claude   claude -p PROMPT --model M --output-format json …         the model opens them with its Read tool
  gemini   gemini -m M -p PROMPT --output-format json                each path is also given as @PATH
  codex    codex exec -m M -i IMG … --output-last-message F PROMPT   attached with -i

MODEL SPECS. A tool's --model takes either
  - a role: `reader` (drafts, judging, re-transcription checks), `checker` (the corrections pass: a different
    model from the reader), `light` (work that reads no scan) — resolved through data/models.json for the
    backend in use (env MB_BACKEND, else the first of claude, gemini, codex found on PATH); or
  - `backend:model`, e.g. `claude:opus`, `gemini:gemini-3-pro-preview`, `codex:gpt-5.2`; or
  - a bare model name, which is taken to be of the backend in use.
Claude Fable is refused (notes/preferences.md, 2026-12-17).

  llm.py which                       the backend in use and what each role resolves to
  llm.py selftest [--model reader]   transcribe the invented sample page (tests/sample) and show the reply:
                                     the first thing to run on a new vendor or a new model name

The claude backend is the one tested in this project's first sessions; gemini and codex are written from their
documentation (2026-12) and must be checked with `selftest` the first time they are used (notes/workflow.md §0).
"""
import json, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from refusal import is_refusal  # noqa: E402

BACKENDS = ("claude", "gemini", "codex")
FORBIDDEN = ("fable", "mythos")
SYSTEM = ("You are a meticulous transcriber and proofreader of scanned book pages. "
          "Follow the user's format instructions exactly.")
IMG_RE = re.compile(r"(/[^\s'\"`<>]+?\.(?:png|jpe?g))", re.I)


def config():
    p = os.path.join(REPO, "data", "models.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def backend_in_use():
    b = os.environ.get("MB_BACKEND", "").strip().lower()
    if b:
        if b not in BACKENDS:
            sys.exit(f"MB_BACKEND={b}: not one of {', '.join(BACKENDS)}")
        return b
    for b in BACKENDS:
        if shutil.which(b):
            return b
    sys.exit("No model command line found (claude, gemini or codex): see notes/workflow.md §0.")


def resolve(spec):
    """'reader' | 'claude:opus' | 'opus' -> (backend, model)."""
    spec = (spec or "reader").strip()
    if ":" in spec and spec.split(":", 1)[0] in BACKENDS:
        backend, model = spec.split(":", 1)
    else:
        backend = backend_in_use()
        roles = config().get(backend, {}).get("roles", {})
        model = roles.get(spec, spec)
        if ":" in model and model.split(":", 1)[0] in BACKENDS:   # a role may name another vendor's model
            backend, model = model.split(":", 1)
    if any(f in model.lower() for f in FORBIDDEN):
        sys.exit(f"{model}: Claude Fable is not used in this project without Tom's explicit permission "
                 "(notes/preferences.md).")
    return backend, model


def label(spec):
    b, m = resolve(spec)
    return f"{b}:{m}"


def images_in(prompt):
    seen = []
    for m in IMG_RE.findall(prompt):
        if m not in seen and os.path.exists(m):
            seen.append(m)
    return seen


def _claude(prompt, model, cwd, system, timeout):
    r = subprocess.run(
        ["claude", "-p", prompt, "--model", model, "--output-format", "json",
         # lean: own system prompt, only the Read tool, no settings/MCP -> about half the per-call cost
         "--system-prompt", system, "--tools", "Read", "--allowedTools", "Read",
         "--strict-mcp-config", "--setting-sources", ""],
        capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL, cwd=cwd)
    try:
        j = json.loads(r.stdout)
    except ValueError:
        raise RuntimeError((r.stdout + r.stderr)[:300])
    if j.get("is_error") or not (j.get("result") or "").strip():
        raise RuntimeError(str(j.get("result"))[:300])
    u = j.get("usage", {})
    return j["result"], {"cost": j.get("total_cost_usd"), "completion_tokens": u.get("output_tokens"),
                         "turns": j.get("num_turns")}


def _gemini(prompt, model, cwd, system, timeout):
    imgs = images_in(prompt)
    p = system + "\n\n" + prompt + "".join(f"\n@{x}" for x in imgs)
    r = subprocess.run(["gemini", "-m", model, "-p", p, "--output-format", "json"],
                       capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL, cwd=cwd)
    out = r.stdout.strip()
    try:
        j = json.loads(out)
        text = j.get("response") or ""
        err = j.get("error")
        stats = j.get("stats", {})
    except ValueError:
        text, err, stats = out, (r.stderr[:300] if r.returncode else None), {}
    if err or not text.strip():
        raise RuntimeError(str(err or r.stderr or "empty reply")[:300])
    tok = None
    try:
        tok = sum(m.get("tokens", {}).get("candidates", 0) for m in stats.get("models", {}).values())
    except AttributeError:
        pass
    return text, {"cost": None, "completion_tokens": tok}


def _codex(prompt, model, cwd, system, timeout):
    imgs = images_in(prompt)
    fd, last = tempfile.mkstemp(suffix=".txt", dir=cwd)
    os.close(fd)
    try:
        cmd = ["codex", "exec", "-m", model, "--skip-git-repo-check", "--sandbox", "read-only",
               "--output-last-message", last]
        for x in imgs:
            cmd += ["-i", x]
        cmd.append(system + "\n\n" + prompt)
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL, cwd=cwd)
        text = open(last, encoding="utf-8").read() if os.path.exists(last) else ""
        if r.returncode or not text.strip():
            raise RuntimeError((r.stderr or r.stdout or "empty reply")[-300:])
        return text, {"cost": None}
    finally:
        if os.path.exists(last):
            os.remove(last)


CALLERS = {"claude": _claude, "gemini": _gemini, "codex": _codex}


def run(prompt, spec, cwd=None, system=SYSTEM, timeout=900, attempts=3):
    """-> (reply text or None, record). The record has seconds, cost (None where the backend gives none),
    model ('backend:model'), attempts, or error. A refusal by an output filter is not retried."""
    backend, model = resolve(spec)
    cwd = cwd or os.getcwd()
    last = None
    for attempt in range(attempts):
        t0 = time.time()
        try:
            text, rec = CALLERS[backend](prompt, model, cwd, system, timeout)
            rec.update({"seconds": round(time.time() - t0, 1), "model": f"{backend}:{model}", "attempts": attempt + 1})
            return text, rec
        except Exception as e:  # noqa: BLE001
            last = repr(e)[:400]
            if is_refusal(last):
                break
            time.sleep(5)
    return None, {"error": last, "model": f"{backend}:{model}"}


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["which", "selftest"])
    ap.add_argument("--model", default="reader")
    a = ap.parse_args()
    if a.cmd == "which":
        b = backend_in_use()
        print("backend in use:", b, "(MB_BACKEND)" if os.environ.get("MB_BACKEND") else "(first found on PATH)")
        for role in config().get(b, {}).get("roles", {}):
            print(f"  {role:8} -> {label(role)}")
        return
    img = os.path.join(REPO, "tests", "sample", "selftest.png")
    if not os.path.exists(img):
        from PIL import Image, ImageDraw
        im = Image.new("L", (900, 500), 255)
        d = ImageDraw.Draw(im)
        for k, ln in enumerate(["12", "THE TEST PAGE.", "This is the first line of a short",
                                "page, set to test the model call; it", "ends here."]):
            d.text((80, 40 + 60 * k), ln, fill=0)
        im = im.resize((1800, 1000))
        im.save(img)
    text, rec = run(f"Transcribe the printed text of the page image {img} exactly, line for line. "
                    "Reply with the text only.", a.model, cwd=os.path.dirname(img))
    print(json.dumps(rec, ensure_ascii=False))
    print(text)
    sys.exit(0 if text else 1)


if __name__ == "__main__":
    main()
