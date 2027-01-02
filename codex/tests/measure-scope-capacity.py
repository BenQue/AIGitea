"""Measure isolated Git scope projections from two pinned commits. JSON lines, no network."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import tempfile
import time


BRANCH = "change/57-scope-fixture"
DOCS = [f"docs/changes/57-scope-fixture/{role}-scope-fixture-261201.md"
        for role in ("summary", "spec", "plan", "verification")]
VERSIONS = (298, 330, 334, 335, 336, 341, 357, 358, 371)
ROOT = Path(__file__).resolve().parents[2]


def paths(count, long=False):
    # Six short components plus a multibyte leaf. The long variant is parsed
    # from blobs only, independent of host filesystem filename limits.
    prefix = ("a" * 160 + "/") * 6 + "量" * 18 if long else "src/"
    return DOCS + [prefix + f"{i:04}" for i in range(count - 4)]


def table(key, items):
    return key + ":\n" + "".join("  - " + x + "\n" for x in items)


def fixture(repo, *, count=256, actual=4, length=1, replay=False, long=False,
            overlap=None, fault=None, dense=False):
    """Make real, deterministic commits and retain each authorized list in its Spec."""
    env = dict(PATH="/usr/bin:/bin", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    def git(*args, data=None):
        return subprocess.run(["git", *args], cwd=repo, input=data, env=env,
                              capture_output=True, check=True).stdout.decode().strip()

    git("init", "-q", "-b", "main")
    stream = bytearray()

    def write(ref, index, updates):
        stream.extend(f"commit refs/heads/{ref}\nmark :{index + 1}\n"
                      f"committer Fixture <test@example.invalid> {1700000000 + index} +0000\n"
                      "data 4\ntest\n".encode())
        if index:
            stream.extend(f"from :{index}\n".encode())
        for name, value in updates.items():
            raw = value.encode()
            stream.extend(f"M 100644 inline {name}\ndata {len(raw)}\n".encode() + raw + b"\n")
        stream.extend(b"\n")

    write("main", 0, {"base": "base"})
    header = f"---\nissue: 57\nbranch: {BRANCH}\n"
    summary = header + "status: approved\ndocuments:\n" + "".join(
        f"  {Path(name).name.split('-')[0]}: {Path(name).name}\n" for name in DOCS) + "---\n"
    sizes, used, versions = [], set(), []
    cursor = 0
    old = []
    for i in range(length):
        n = VERSIONS[min(i, 8)] if replay else count
        names = paths(n, long)
        if not i or (replay and i <= 8):
            versions.append(names)
            if overlap is not None:
                old = [name if j < overlap else f"old/{j}" for j, name in enumerate(names)]
            if fault == "duplicate":
                names[-1] = names[0]
            spec = header + table("git_scope", names)
            if old:
                spec += table("git_history_paths", old)
            if fault == "tail":
                spec += " - hidden\n"
            spec += "---\n"
            if fault == "oversize":
                spec += "x" * (16 << 20)
        if not i:
            updates = dict.fromkeys(names[:actual], "start")
            updates.update(dict(zip(DOCS, [summary, spec, "plan", "verification"])))
        elif replay and i == 42:
            updates = {DOCS[2]: "final plan", DOCS[3]: "final verification"}
        elif replay:
            width = 49 if i == 1 else 9 if i <= 12 else 8
            updates = {DOCS[1]: spec} if i <= 8 else {}
            for _ in range(width - len(updates)):
                updates[names[4 + cursor % 257]] = str(i)
                cursor += 1
        else:
            updates = dict.fromkeys(names[4:68] if dense else [DOCS[2]], str(i))
        if fault in ("first", "middle", "last") and i == {"first": 0, "middle": length // 2, "last": length - 1}[fault]:
            updates["outside"] = "deny"
        write(BRANCH, i + 1, updates)
        used.update(updates)
        sizes.append(len(updates))
    stream.extend(b"done\n")
    git("fast-import", "--quiet", data=stream)
    main, head = git("rev-parse", "main"), git("rev-parse", BRANCH)
    net = len(git("diff", "--name-only", main, head).splitlines())
    if replay:
        assert (len(versions), sum(sizes), len(used), net, max(sizes)) == (9, 384 + 2 * (length - 42), 261, 261, 49)
    def digest(items):
        return hashlib.sha256(json.dumps(items, ensure_ascii=False).encode()).hexdigest()

    return dict(main=main, head=head, commits=length, changes=sum(sizes), distinct=len(used), net=net,
                current_sha256=digest(names), history_sha256=digest(old), versions_sha256=list(map(digest, versions)),
                peak=max(sizes), spec_bytes=len(spec.encode()), payload=sum(len(x.encode()) for x in names + old),
                count=n, history=len(old), input_sha256=hashlib.sha256(stream).hexdigest())


def rss_reader():
    if sys.platform == "darwin":
        import ctypes as c
        lib = c.CDLL("/usr/lib/libproc.dylib")

        def read(pid):
            data = (c.c_uint64 * 32)()
            if lib.proc_pid_rusage(pid, 0, c.byref(data)):
                return 0
            children = (c.c_int * 64)()
            lib.proc_listchildpids(pid, children, c.sizeof(children))
            # rusage_info_v0.ri_resident_size in bytes.
            return data[8] + sum(read(child) for child in children if child)
    else:
        def read(pid):
            task = Path("/proc", str(pid))
            try:
                size = int((task / "statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE")
                children = (task / f"task/{pid}/children").read_text().split()
                return size + sum(read(int(child)) for child in children)
            except (OSError, IndexError, ValueError):
                return 0
    return lambda: read(os.getpid())


def cpu():
    values = [resource.getrusage(kind) for kind in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
    return sum(usage.ru_utime + usage.ru_stime for usage in values)


def measure(action, counters, batch):
    import threading
    read = rss_reader()
    initial = read()
    if not initial:
        raise RuntimeError("RSS unavailable")
    peak = initial
    samples = 0
    stopped = threading.Event()

    def sample():
        nonlocal peak, samples
        while not stopped.wait(0.005):
            peak = max(peak, read())
            samples += 1

    counters.update(processes=0, files=0)
    thread = threading.Thread(target=sample)
    thread.start()
    start, used = time.perf_counter(), cpu()
    try:
        outcomes = {action() for _ in range(batch)}
        wall, cost = time.perf_counter() - start, cpu() - used
    finally:
        stopped.set()
        thread.join()
    peak = max(read(), peak)
    if len(outcomes) != 1:
        raise RuntimeError("unstable result")
    return dict(outcome=outcomes.pop(), wall=wall, cpu=cost, batch=batch, samples=samples,
                idle=initial, peak=peak, delta=peak - initial, **counters)


def worker(runtime, runner, case):
    sys.path.insert(0, runtime)
    import aisoft_main_integration as integration
    from aisoft_host_access.broker import _default_runner
    from aisoft_loop.ticket_execution import scope_matches

    run = integration._runner if runner == "module" else _default_runner
    counters = {}
    results = {}
    cached = {}

    def counted(argv, **kwargs):
        counters["processes"] += 1
        if argv[1] == "ls-tree" and "-r" not in argv:
            counters["files"] += 1
        return run(argv, **kwargs)

    repo = integration.GitRepository(Path.cwd(), runner=counted)
    head, main = case["head"], case["main"]

    def project():
        try:
            nonlocal scope
            scope = repo.scope(head, BRANCH)
        except integration.GitError as exc:
            return exc.code
        return "PASS"

    def history(noop):
        try:
            chain = repo.verify_history(head=head, main=main, original=None, remote=head if noop else None,
                                        paths=scope.paths, history_head=scope.history_head,
                                        history_paths=scope.history_paths)
        except integration.GitError as exc:
            return exc.code
        if len(chain) != case["commits"]:
            raise RuntimeError("incomplete commit chain")
        return "PASS"

    scope = None
    results["read"] = measure(project, counters, 1)
    if results["read"]["outcome"] == "PASS":
        for field, items in (("current", scope.paths), ("history", scope.history_paths)):
            digest = hashlib.sha256(json.dumps(items, ensure_ascii=False).encode()).hexdigest()
            if digest != case[field + "_sha256"]:
                raise RuntimeError("projection differs from ordered input")
        results["history"] = measure(lambda: history(False), counters, 1)
        if case["noop"] and results["history"]["outcome"] == "PASS":
            results["noop"] = measure(lambda: history(True), counters, 1)
    if case["parse"]:
        # Cache only the unmodified Git subprocess responses, never the projection.
        def preload(argv, **kwargs):
            cached[tuple(argv)] = run(argv, **kwargs)
            return cached[tuple(argv)]

        repo.runner = preload
        project()
        repo.runner = lambda argv, **kw: cached[tuple(argv)]
        results["parse"] = measure(project, counters, 100)
        # RSS deltas smaller than a page are not meaningful. Measure Python
        # allocation separately, outside the elapsed/CPU sample.
        import tracemalloc
        tracemalloc.start()
        project()
        results["parse"]["allocated"] = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    if case["replay"]:
        versions = [paths(i) for i in VERSIONS]
        edges = [dict(from_scope=a, to_scope=b, authorization=f"fixture-{i}")
                 for i, b in enumerate(versions) for a in versions[:i]]
        raw = json.dumps({"scope_amendments": edges}, ensure_ascii=False).encode()

        def check():
            ctx = dict(scope=versions[-1], evidence=json.loads(raw))
            return "PASS" if scope_matches(ctx, dict(scope=versions[0])) else "DENIED"

        results["amendments"] = dict(measure(check, counters, 1), bytes=len(raw), edges=len(edges))
    return results


def scenarios():
    # Two independent runners exercise the same 4096-commit maximum.
    yield "limit", dict(count=512, length=4096)
    yield "over-limit", dict(count=256, length=4097)
    for n in (256, 257, 298, 371, 512, 513):
        yield f"scope-{n}", dict(count=n)
    for fault in ("tail", "duplicate", "oversize"):
        yield fault, dict(count=256, fault=fault)
    for n in (256, 261, 512):
        yield f"actual-{n}", dict(count=512, actual=n)
    yield "reference", dict(count=256, actual=256)
    for n in (0, 256, 512):
        yield f"overlap-{n}", dict(count=512, overlap=n)
    yield "long", dict(count=512, long=True, overlap=512)
    for length in (42, 43):
        yield f"replay-{length}", dict(replay=True, length=length)
    yield "dense", dict(count=512, length=9, dense=True)
    for fault in ("first", "middle", "last"):
        yield fault, dict(count=256, length=43, fault=fault)


def expected(name, case, old):
    if name in ("over-limit", "oversize"):
        return "GIT_OBJECT_DENIED"
    if name == "duplicate" or (name == "tail" and not old) or case["count"] > (256 if old else 512):
        return "SCOPE_UNKNOWN"
    if name in ("first", "middle", "last"):
        return "SCOPE_DENIED"
    return "PASS"


def pinned_sources(target, revision):
    import re
    if not re.fullmatch("[a-f0-9]{40}", revision):
        raise ValueError("full SHA required")
    archive = subprocess.check_output(["git", "archive", revision, "codex/runtime"], cwd=ROOT)
    target.mkdir()
    subprocess.run(["tar", "-x", "-C", str(target)], input=archive, check=True)
    return str(target / "codex/runtime")


def report(**fields):
    print(json.dumps(fields, sort_keys=True), flush=True)


def benchmark(args):
    import concurrent.futures
    import statistics
    script = Path(__file__).resolve()
    source = subprocess.check_output(["git", "show", f"{args.head}:{script.relative_to(ROOT)}"], cwd=ROOT)
    if script.read_bytes() != source or args.rounds < 3:
        raise ValueError("pin script and run at least three rounds")
    with tempfile.TemporaryDirectory() as folder:
        home = Path(folder).resolve()
        versions = [pinned_sources(home / key, rev)
                    for key, rev in (("old", args.baseline), ("new", args.head))]
        git_version = subprocess.check_output(["/usr/bin/git", "--version"], text=True).strip()
        memory = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
        report(platform=platform.platform(), arch=platform.machine(), cores=os.cpu_count(), ram=memory,
               git=git_version, python=sys.version, baseline=args.baseline, head=args.head,
               sha256=hashlib.sha256(source).hexdigest(), rounds=args.rounds, cache="one warmup per pair",
               rss="bytes, 5ms samples plus endpoints; shared pages double counted, short children may be missed",
               concurrency="two runners in parallel; up to three measured pairs concurrently for Git-heavy groups")
        for name, config in scenarios():
            if args.only and name not in args.only:
                continue
            repo = home / name
            repo.mkdir()
            case = fixture(repo, **config)
            case.update(noop=name.startswith(("scope-", "actual-")) or name == "reference",
                        parse=name.startswith(("scope-", "overlap-")) or name in ("long", "duplicate", "tail"),
                        replay=bool(config.get("replay")))
            report(scenario=name, fixture=case, load=os.getloadavg())
            stats = {}
            # Each trial runs in fresh interpreters using the identical object database.

            def pair(runner, trial):
                for i in (trial % 2, 1 - trial % 2):
                    cmd = [sys.executable, "-IB", str(script), "--worker", versions[i], runner, json.dumps(case)]
                    result = subprocess.check_output(cmd, cwd=repo, env=dict(PATH="/usr/bin:/bin", HOME=str(home)))
                    values = json.loads(result)
                    report(scenario=name, runner=runner, version=i, trial=trial, stages=values)
                    outcome = values.get("history", values["read"])["outcome"]
                    if outcome != expected(name, case, i == 0):
                        raise RuntimeError((name, runner, i, outcome))
                    for stage in ("parse", "noop", "amendments"):
                        if stage in values and values[stage]["outcome"] != (
                                values["read"]["outcome"] if stage == "parse" else "PASS"):
                            raise RuntimeError((name, runner, i, stage))
                    yield runner, i, trial, values

            workers = 6 if case["changes"] > 64 else 2
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                for trials in ([0], range(1, args.rounds + 1)):
                    jobs = [pool.submit(list, pair(runner, trial)) for trial in trials for runner in ("module", "broker")]
                    for job in jobs:
                        for runner, i, trial, values in job.result():
                            if trial:
                                for stage, data in values.items():
                                    stats.setdefault((runner, i, stage), []).append(data)
            for (runner, version, stage), values in sorted(stats.items()):
                metrics = {key: [v[key] for v in values] for key in ("wall", "cpu", "peak", "delta", "processes", "files")}
                if stage == "parse":
                    metrics["allocated"] = [v["allocated"] for v in values]
                report(scenario=name, runner=runner, version=version, stage=stage,
                       median={k: statistics.median(v) for k, v in metrics.items()},
                       worst={k: max(v) for k, v in metrics.items()})


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--worker":
        report(**worker(sys.argv[2], sys.argv[3], json.loads(sys.argv[4])))
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--baseline", required=True)
        parser.add_argument("--head", required=True)
        parser.add_argument("--rounds", type=int, default=3)
        parser.add_argument("--only", choices=dict(scenarios()), action="append")
        benchmark(parser.parse_args())
