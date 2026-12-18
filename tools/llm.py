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
Any spec may end with `@EFFORT` (low, medium, high, xhigh, max), e.g. `reader@low`. Without it, a role (or a model
that a role names) runs at the effort data/models.json gives that role, else at the command line's own default.
Only the claude backend takes an effort (`--effort`); the others ignore it and record none.
Claude Fable is refused (notes/preferences.md, 2026-12-17).

EVERY CALL'S RECORD names the model asked for (`model`), the effort, and, where the backend reports it, the model
that actually served the call (`served`). When the two differ the record has `served_differs: true` and a line
"MODEL DIFFERS" goes to stderr: an alias or a fallback has moved to a model that was never selftested
(notes/workflow.md §0).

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
EFFORTS = ("low", "medium", "high", "xhigh", "max")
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


def resolve_full(spec):
    """'reader' | 'reader@low' | 'claude:opus' | 'opus' -> (backend, model, effort or None)."""
    spec = (spec or "reader").strip()
    effort = None
    if "@" in spec:
        spec, effort = spec.rsplit("@", 1)
        effort = effort.strip().lower()
        if effort not in EFFORTS:
            sys.exit(f"effort {effort!r}: not one of {', '.join(EFFORTS)}")
    role = None
    if ":" in spec and spec.split(":", 1)[0] in BACKENDS:
        backend, model = spec.split(":", 1)
    else:
        backend = backend_in_use()
        roles = config().get(backend, {}).get("roles", {})
        role = spec if spec in roles else None
        model = roles.get(spec, spec)
        if ":" in model and model.split(":", 1)[0] in BACKENDS:   # a role may name another vendor's model
            backend, model = model.split(":", 1)
    if any(f in model.lower() for f in FORBIDDEN):
        sys.exit(f"{model}: Claude Fable is not used in this project without Tom's explicit permission "
                 "(notes/preferences.md).")
    if effort is None and backend == "claude":
        c = config().get("claude", {})
        efforts = c.get("effort", {})
        if role is None:                     # a model that a role names runs at that role's effort
            role = next((r for r, m in c.get("roles", {}).items() if m == model), None)
        effort = efforts.get(role) if role else None
    if backend != "claude":
        effort = None
    return backend, model, effort


def resolve(spec):
    """'reader' | 'claude:opus' | 'opus' -> (backend, model)."""
    return resolve_full(spec)[:2]


def label(spec):
    b, m, e = resolve_full(spec)
    return f"{b}:{m}" + (f" (effort {e})" if e else "")


def same_model(asked, served):
    """True if the model served is the one asked for (a context-window suffix such as [1m] aside)."""
    norm = lambda x: re.sub(r"\[[^\]]*\]$", "", (x or "").strip().lower())
    return norm(asked) == norm(served)


def main_model(usage, key):
    """The model that did most of the work in a per-model usage table: {name: {key: tokens}} -> name or None."""
    best, top = None, -1
    for name, u in (usage or {}).items():
        n = (u or {}).get(key) or 0
        if n > top:
            best, top = name, n
    return best


def images_in(prompt):
    seen = []
    for m in IMG_RE.findall(prompt):
        if m not in seen and os.path.exists(m):
            seen.append(m)
    return seen


def _claude(prompt, model, cwd, system, timeout, effort=None):
    r = subprocess.run(
        ["claude", "-p", prompt, "--model", model, "--output-format", "json",
         # lean: own system prompt, only the Read tool, no settings/MCP -> about half the per-call cost
         "--system-prompt", system, "--tools", "Read", "--allowedTools", "Read",
         "--strict-mcp-config", "--setting-sources", ""] + (["--effort", effort] if effort else []),
        capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL, cwd=cwd)
    try:
        j = json.loads(r.stdout)
    except ValueError:
        raise RuntimeError((r.stdout + r.stderr)[:300])
    if j.get("is_error") or not (j.get("result") or "").strip():
        raise RuntimeError(str(j.get("result"))[:300])
    u = j.get("usage", {})
    served = main_model(j.get("modelUsage"), "outputTokens")
    return j["result"], {"cost": j.get("total_cost_usd"), "completion_tokens": u.get("output_tokens"),
                         "turns": j.get("num_turns"), "served": served}


def _gemini(prompt, model, cwd, system, timeout, effort=None):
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
    tok = served = None
    try:
        models = stats.get("models", {})
        tok = sum(m.get("tokens", {}).get("candidates", 0) for m in models.values())
        served = main_model({k: v.get("tokens", {}) for k, v in models.items()}, "candidates")
    except AttributeError:
        pass
    return text, {"cost": None, "completion_tokens": tok, "served": served}


def _codex(prompt, model, cwd, system, timeout, effort=None):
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
    model ('backend:model', as asked), effort, served ('backend:model' that answered, where the backend reports it;
    with served_differs: true if it is not the one asked for), attempts, or error. A refusal by an output filter
    is not retried."""
    backend, model, effort = resolve_full(spec)
    cwd = cwd or os.getcwd()
    last = None
    for attempt in range(attempts):
        t0 = time.time()
        try:
            text, rec = CALLERS[backend](prompt, model, cwd, system, timeout, effort=effort)
            served = rec.pop("served", None)
            rec.update({"seconds": round(time.time() - t0, 1), "model": f"{backend}:{model}", "effort": effort,
                        "served": f"{backend}:{served}" if served else None, "attempts": attempt + 1})
            if served and not same_model(model, served):
                rec["served_differs"] = True
                print(f"MODEL DIFFERS: asked for {backend}:{model}, served by {backend}:{served} "
                      "(notes/workflow.md §0: selftest the new model before using it for a book)", file=sys.stderr)
            return text, rec
        except Exception as e:  # noqa: BLE001
            last = repr(e)[:400]
            if is_refusal(last):
                break
            time.sleep(5)
    return None, {"error": last, "model": f"{backend}:{model}", "effort": effort}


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
