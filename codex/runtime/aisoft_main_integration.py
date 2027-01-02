"""#327 direct Git history, merge-tree and ordinary single-ref publication.

These are cooperative Git/contract checks. Neither a marker nor this module
proves physical authorship, human approval, root custody or OS isolation.
The standalone pre-push entry has only standard-library dependencies.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import subprocess
import sys
import tempfile
from urllib.parse import unquote


ZERO = "0" * 40
SHA = re.compile(r"^[0-9a-f]{40}$")
MAX_GIT_OUTPUT = 16 * 1024 * 1024
MODULE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
CANONICAL_TEMPLATE_PATHS = frozenset(
    "docs/changes/_template/" + role + ".md"
    for role in ("summary", "spec", "plan", "verification")
)


class GitError(ValueError):
    def __init__(self, code, message, receipt=None):
        super().__init__(message)
        self.code = code
        self.receipt = receipt


def require(condition, message, code="GIT_OBJECT_DENIED"):
    if not condition:
        raise GitError(code, message)


def oid(value, optional=False):
    if optional and value is None:
        return None
    require(type(value) is str and SHA.fullmatch(value), "exact SHA-1 required")
    return value


def valid_path(value):
    try:
        length = len(value.encode("utf-8")) if type(value) is str else 0
    except UnicodeError as exc:
        raise GitError("SCOPE_DENIED", "invalid scope path encoding") from exc
    require(0 < length <= 1024
            and not value.startswith("/") and not any(c in value for c in "\\\0\r\n\t*?[")
            and not any(p in {"", ".", "..", ".git"} for p in value.split("/")),
            "invalid exact scope path", "SCOPE_DENIED")
    return value


def git_environment(extra=None, config=()):
    """Discard caller Git/SSH/Python settings; retain only explicit overrides."""
    env = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
           "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_ATTR_NOSYSTEM": "1",
           "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0",
           "GIT_OPTIONAL_LOCKS": "0", "GIT_ASKPASS": "/usr/bin/false"}
    fixed = [("core.hooksPath", "/dev/null"), ("core.fsmonitor", "false"),
             ("core.attributesFile", "/dev/null"), ("push.followTags", "false"),
             ("push.default", "nothing"), ("commit.gpgSign", "false")]
    fixed.extend((("push.recurseSubmodules", "no"), ("submodule.recurse", "false"),
                  ("push.gpgSign", "false")))
    # A broker supplies the manifest-bound credential override, never a caller
    # environment. Keep the original ordering (empty helper, then fixed helper).
    if extra:
        count = int(extra.get("GIT_CONFIG_COUNT", "0"))
        require(0 <= count <= 64, "invalid fixed Git configuration")
        for i in range(count):
            fixed.append((extra["GIT_CONFIG_KEY_" + str(i)], extra["GIT_CONFIG_VALUE_" + str(i)]))
    fixed.extend(config)
    env["GIT_CONFIG_COUNT"] = str(len(fixed))
    for i, (key, value) in enumerate(fixed):
        env["GIT_CONFIG_KEY_" + str(i)] = key
        env["GIT_CONFIG_VALUE_" + str(i)] = value
    return env


def _runner(argv, *, cwd=None, env=None):
    return subprocess.run(argv, cwd=cwd, env=env, text=True, capture_output=True,
                          timeout=60, check=False)


@dataclass(frozen=True)
class Commit:
    sha: str
    tree: str
    parents: tuple[str, ...]


def _manifest_digest(path):
    """Bounded public contract input, without following aliases or links."""
    path = Path(path).absolute()
    try:
        require(not any(p.is_symlink() for p in (path, *path.parents)),
                "canonical manifest is linked", "BROKER_SURFACE_GAP")
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_size <= 4 * 1024 * 1024,
                "canonical manifest is not a bounded regular file", "BROKER_SURFACE_GAP")
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError as exc:
        raise GitError("BROKER_SURFACE_GAP", "canonical manifest unavailable") from exc


@dataclass(frozen=True)
class TemplateScopeContext:
    """Cooperative binding of existing manifests; never a human approval grant."""
    repository_url: str
    holder: bool
    fingerprints: tuple[tuple[Path, str], ...]

    def verify(self):
        require(type(self.holder) is bool and self.fingerprints,
                "template context missing", "BROKER_SURFACE_GAP")
        require(all(_manifest_digest(path) == digest for path, digest in self.fingerprints),
                "canonical template context drifted", "BROKER_SURFACE_GAP")


@dataclass(frozen=True)
class ExistingMainTemplateContext:
    """Project-source binding (#445): update a template only where a freshly
    read target main already holds it as a canonical regular file.

    The main entry proves only that the path exists; it never proves content
    trust, origin or human approval. read_main repeats the fresh remote read so
    every verify() refuses a moved main; the client read and the server receive
    remain non-atomic.
    """
    repository_url: str
    main: str
    read_main: object

    def verify(self):
        oid(self.main)
        require(callable(self.read_main), "template baseline reader missing", "BROKER_SURFACE_GAP")
        try:
            current = self.read_main()
        except GitError:
            raise
        except Exception as exc:  # a broker refusal must keep any publication receipt
            raise GitError("BASE_BRANCH_STALE", "fresh main unavailable for the template baseline") from exc
        require(current == self.main, "main moved after the template baseline was read",
                "BASE_BRANCH_STALE")


def _template_manifest_paths():
    root = Path(__file__).resolve().parent
    system = Path("/usr/local/share/aisoft")
    if root.name == "runtime" and root.parent.name == "codex":
        selected = root.parent / "config"
    else:
        require(root == Path("/usr/local/lib/aisoft-host-access"),
                "template runtime location is not canonical", "BROKER_SURFACE_GAP")
        selected = system
    return tuple(directory / name for directory in (selected, system)
                 for name in ("host-access-broker.json", "gitea-governance.json"))


def template_scope_context(contract, project_id):
    """Reuse canonical access/governance parsing, with no new CLI authority."""
    qualified_broker_environment()
    from aisoft_host_access.contract import AccessContractError, load_access_contract
    paths = _template_manifest_paths()
    fingerprints = tuple((path, _manifest_digest(path)) for path in paths)
    require(fingerprints[0][1] == fingerprints[2][1]
            and fingerprints[1][1] == fingerprints[3][1],
            "source/installed template manifests differ", "BROKER_SURFACE_GAP")
    try:
        canonical = load_access_contract(paths[0], paths[1])
        require(contract is None or (contract.path.absolute() == paths[0].absolute()
                                    and contract == canonical),
                "caller contract differs from canonical template binding", "BROKER_SURFACE_GAP")
        project = canonical.project(project_id)
        repository = next(item for item in canonical.governance.repositories
                          if item.name == project.repository)
    except (AccessContractError, ValueError, StopIteration, OSError) as exc:
        if isinstance(exc, GitError):
            raise
        raise GitError("BROKER_SURFACE_GAP", "template project binding unavailable") from exc
    context = TemplateScopeContext(
        canonical.governance.base_url.rstrip("/") + "/" + canonical.governance.owner + "/" + project.repository,
        repository.vendors_change_templates, fingerprints)
    context.verify()
    return context


@dataclass(frozen=True)
class Scope:
    paths: tuple[str, ...]
    history_head: str | None = None
    history_paths: tuple[str, ...] = ()
    context: TemplateScopeContext | None = None

    def verify(self):
        if self.context is not None:
            self.context.verify()


SCOPE_LIMIT = 512


def exact_paths(items, key="git_scope", directory=None):
    """Check the ordered projection before deriving a membership set."""
    require(isinstance(items, (list, tuple)) and 0 < len(items) <= SCOPE_LIMIT,
            f"{key}: {len(items) if isinstance(items, (list, tuple)) else 0} items, "
            f"expected 1..{SCOPE_LIMIT}", "SCOPE_UNKNOWN")
    require(all(isinstance(item, str) for item in items) and len(set(items)) == len(items),
            f"{key}: invalid or repeated item", "SCOPE_UNKNOWN")
    for name in items:
        valid_path(name)
        require(name == name.strip() and not name.startswith(("'", '"'))
                and not any(ch in name for ch in "\v\f\x1c\x1d\x1e\x85\u2028\u2029"),
                f"{key}: nonliteral item", "SCOPE_UNKNOWN")
        if directory and unquote(name).casefold().startswith("docs/changes/"):
            require(name.startswith(directory) or name in CANONICAL_TEMPLATE_PATHS,
                    "scope crosses another Issue or aliases its namespace", "SCOPE_DENIED")
    return tuple(items)


def scope_projection(front, directory, *, parsed=None, check_template=None):
    """Parse the literal blocks, including malformed tails a prefix regex would skip.

    The caller supplies the front matter without its closing delimiter. Only
    the committed Git reader can establish template authority.
    """
    lines = front.split("\n")

    def declaration(key):
        matches = [i for i, line in enumerate(lines)
                   if re.match(r"^\s*" + key + r"\s*:", line)]
        require(len(matches) <= 1, f"duplicate {key}", "SCOPE_UNKNOWN")
        return matches[0] if matches else None

    def table(key):
        index = declaration(key)
        if index is None and key == "git_history_paths":
            return ()
        require(index is not None and lines[index] == key + ":",
                f"missing or malformed {key}", "SCOPE_UNKNOWN")
        items = []
        for line in lines[index + 1:]:
            if re.match(r"^[A-Za-z_][A-Za-z0-9_-]*:(?: |$)", line):
                break
            require(line.startswith("  - ") and len(line) > 4,
                    f"{key}: malformed list after {len(items)} items", "SCOPE_UNKNOWN")
            items.append(line[4:])
            require(len(items) <= SCOPE_LIMIT, f"{key}: {len(items)} items exceed {SCOPE_LIMIT}", "SCOPE_UNKNOWN")
        result = exact_paths(items, key, directory)
        if parsed is not None:
            require(parsed.get(key) == items, f"{key}: parsed paths differ", "SCOPE_UNKNOWN")
        if check_template:
            for name in result:
                if name in CANONICAL_TEMPLATE_PATHS:
                    check_template(name)
        return result

    current = table("git_scope")
    index = declaration("git_history_head")
    anchor = None
    if index is not None:
        match = re.fullmatch(r"git_history_head: ([0-9a-f]{40})", lines[index])
        require(match, "invalid history head projection", "SCOPE_UNKNOWN")
        anchor = match[1]
    if parsed is not None:
        require(parsed.get("git_history_head") == anchor
                and ("git_history_paths" in parsed) == (declaration("git_history_paths") is not None),
                "parsed history fields differ", "SCOPE_UNKNOWN")
    return Scope(current, anchor, table("git_history_paths"))


class GitRepository:
    def __init__(self, repo, *, runner=None, env=None, template_context=None):
        self.repo = Path(repo).resolve()
        self.runner = runner or _runner
        self.env = git_environment(env)
        self.template_context = template_context

    def run(self, *args, allowed=(0,), env=None):
        try:
            result = self.runner(["git", *args], cwd=str(self.repo), env=env or self.env)
        except UnicodeError as exc:
            code = "SCOPE_UNKNOWN" if args[0] == "show" else "GIT_OBJECT_DENIED"
            raise GitError(code, "invalid UTF-8 in Git output") from exc
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise GitError("GIT_CAPABILITY_GAP", "fixed Git operation unavailable") from exc
        require(len(result.stdout.encode()) <= MAX_GIT_OUTPUT
                and len(result.stderr.encode()) <= 65536, "Git output exceeds bound")
        require(result.returncode in allowed, "Git rejected objects/operation")
        return result

    def text(self, *args, **kwargs):
        return self.run(*args, **kwargs).stdout.strip()

    def assert_supported(self):
        common = Path(self.text("rev-parse", "--git-common-dir"))
        if not common.is_absolute():
            common = self.repo / common
        require(self.text("rev-parse", "--show-object-format") == "sha1", "unsupported object format")
        require(self.text("rev-parse", "--is-shallow-repository") == "false", "shallow repository denied")
        require(not self.text("for-each-ref", "--format=%(refname)", "refs/replace"), "replace refs denied")
        for name in ("info/grafts", "objects/info/alternates", "info/attributes", "shallow"):
            require(not (common / name).exists(), "graft/alternate/attributes/shallow denied")
        # Include the active config.worktree when standard worktreeConfig is
        # enabled. The extension itself is valid; unsafe per-worktree settings
        # are rejected by the same rules as common repository configuration.
        keys = self.text("config", "--name-only", "--list").lower().splitlines()
        for key in keys:
            require(not (key.startswith(("include.", "includeif.", "filter."))
                         or key.endswith((".driver", ".receivepack", ".uploadpack", ".proxy", ".vcs"))
                         or key in {"core.gitproxy", "core.sshcommand", "core.worktree"}),
                    "unsupported Git configuration", "GIT_CONFIG_DENIED")

    def commit(self, sha):
        oid(sha)
        raw = self.run("cat-file", "commit", sha).stdout
        tree = None
        parents = []
        for line in raw.split("\n\n", 1)[0].splitlines():
            if line.startswith("tree "):
                require(tree is None, "duplicate tree")
                tree = oid(line[5:])
            elif line.startswith("parent "):
                parents.append(oid(line[7:]))
        require(tree is not None and len(parents) <= 2, "unsupported commit parent shape", "DAG_DENIED")
        return Commit(sha, tree, tuple(parents))

    def ancestor(self, before, after):
        oid(before); oid(after)
        return self.run("merge-base", "--is-ancestor", before, after, allowed=(0, 1)).returncode == 0

    def delta_paths(self, before, after, *, capacity=None):
        oid(before); oid(after)
        # Every commit, including an add subsequently reverted, is inspected.
        out = self.run("diff", "--no-ext-diff", "--no-renames", "--name-only", "-z", before, after, "--").stdout
        paths = tuple(p for p in out.split("\0") if p)
        require(capacity is None or len(paths) <= capacity,
                "per-commit delta exceeds approved exact scope", "SCOPE_DENIED")
        for name in paths:
            valid_path(name)
            entry = self.text("ls-tree", after, "--", name)
            require(not entry or entry.startswith(("100644 blob ", "100755 blob ")),
                    "changed symlink/submodule denied", "SCOPE_DENIED")
            if name in CANONICAL_TEMPLATE_PATHS:
                self._template_tree(after, name, required=True)
        return paths

    def _template_tree(self, head, name, *, required=False):
        parts = name.split("/")
        for index in range(1, len(parts) + 1):
            path = "/".join(parts[:index])
            entry = self.text("ls-tree", head, "--", path)
            if not entry and not required:
                return
            prefix = "100644 blob " if index == len(parts) else "040000 tree "
            require(entry.startswith(prefix), "canonical template missing or nonregular", "SCOPE_DENIED")

    def _template_worktree(self, name):
        cursor = self.repo
        for part in name.split("/"):
            cursor /= part
            try:
                info = cursor.lstat()
            except FileNotFoundError:
                return
            except OSError as exc:
                raise GitError("SCOPE_DENIED", "canonical template path unreadable") from exc
            require(not stat.S_ISLNK(info.st_mode), "canonical template path is linked", "SCOPE_DENIED")
            require((cursor.name == name.rsplit("/", 1)[-1] and stat.S_ISREG(info.st_mode)
                     and not info.st_mode & 0o111) or (cursor != self.repo / name and stat.S_ISDIR(info.st_mode)),
                    "canonical template worktree type differs", "SCOPE_DENIED")

    def reject_merge_attributes(self, sha):
        names = self.run("ls-tree", "-r", "-z", "--name-only", sha).stdout.split("\0")
        for name in names:
            if name.rsplit("/", 1)[-1] == ".gitattributes":
                require("merge" not in self.run("show", sha + ":" + name).stdout,
                        "custom/unsupported merge attributes", "MERGE_DRIVER_DENIED")

    def merge_tree(self, first, main):
        oid(first); oid(main)
        bases = self.text("merge-base", "--all", first, main).splitlines()
        require(len(bases) == 1, "multiple/no merge base denied", "MERGE_BASE_DENIED")
        for sha in (first, main, bases[0]):
            self.reject_merge_attributes(sha)
        # merge-tree writes only into an owned temporary object directory.
        # It never edits the worktree, index, refs or shared object database.
        common = Path(self.text("rev-parse", "--git-common-dir"))
        if not common.is_absolute():
            common = self.repo / common
        with tempfile.TemporaryDirectory(prefix="aisoft-merge-tree-") as directory:
            env = dict(self.env, GIT_OBJECT_DIRECTORY=directory,
                       GIT_ALTERNATE_OBJECT_DIRECTORIES=str((common / "objects").resolve()))
            result = self.run("merge-tree", "--write-tree", "--no-messages", first, main,
                              allowed=(0, 1), env=env)
            require(result.returncode == 0, "main integration conflicts", "MERGE_CONFLICT")
            return oid(result.stdout.strip())

    def verify_history(self, *, head, main, original, remote, paths,
                       history_head=None, history_paths=(), require_main=True):
        self.assert_supported()
        oid(head); oid(main); oid(original, True); oid(remote, True)
        allowed = set(exact_paths(paths))
        historical = set(exact_paths(history_paths, "git_history_paths")) if history_paths else set()
        for anchor in (main if require_main else None, original, remote, history_head):
            if anchor is not None:
                require(self.ancestor(anchor, head), "required history lost", "NON_FAST_FORWARD")
        # Independently check reachable objects. Rev-list alone can omit a
        # missing blob or mislead a check that considers only the final diff.
        # Check object hashes/connectivity for the exact anchors. The typed
        # route and guard verify our refs separately; unrelated local ref-db
        # housekeeping (e.g. Finder's .DS_Store) is outside this Issue DAG.
        # Git versions lacking this explicit mode fail closed.
        self.run("fsck", "--strict", "--no-reflogs", "--no-dangling", "--no-references", head, main)
        relevant = set(self.text("rev-list", head, "^" + main).splitlines())
        require(len(relevant) <= 4096, "relevant history exceeds supported bound")
        chain = []
        seen = set()
        cursor = head
        template_paths = (allowed | historical) & CANONICAL_TEMPLATE_PATHS
        while cursor in relevant:
            commit = self.commit(cursor)
            require(commit.parents and cursor not in seen, "invalid first-parent chain", "DAG_DENIED")
            for name in template_paths:
                self._template_tree(cursor, name, required=(len(commit.parents) == 2
                    and bool(self.text("ls-tree", commit.parents[0], "--", name))))
            if len(commit.parents) == 2:
                first, second = commit.parents
                require(not self.ancestor(first, main) and self.ancestor(second, main),
                        "integration parents are not [Issue tip, manifest main]", "FOREIGN_MERGE_DENIED")
                require(not self.ancestor(second, first), "redundant/out-of-order main integration", "DAG_DENIED")
                require(commit.tree == self.merge_tree(first, second),
                        "integration tree contains extra content", "MERGE_TREE_DENIED")
            else:
                permitted = historical if history_head and self.ancestor(cursor, history_head) else allowed
                changed = self.delta_paths(commit.parents[0], cursor, capacity=len(permitted))
                require(set(changed) <= permitted, "per-commit delta exceeds approved exact scope", "SCOPE_DENIED")
            seen.add(cursor)
            chain.append(commit)
            cursor = commit.parents[0]
        require({c.sha for c in chain} == relevant, "candidate includes an unexamined side history", "DAG_DENIED")
        return tuple(reversed(chain))

    def scope(self, head, branch):
        """Read the machine projection of the approved mapped spec from Git.

        This is contract data, not a grant, creator identity or approval proof.
        A missing projection fails closed; no directory-wide fallback is used.
        """
        oid(head)
        match = re.fullmatch(r"change/([1-9][0-9]*)(?:-([a-z0-9]+(?:-[a-z0-9]+){1,3}))?", branch)
        require(match is not None, "invalid change branch", "SCOPE_UNKNOWN")
        number = match[1]
        directory = "docs/changes/" + branch.removeprefix("change/") + "/"
        names = self.text("ls-tree", "-r", "--name-only", head, "--", directory).splitlines()
        summaries = [name for name in names if Path(name).name == "00-summary.md" or Path(name).name.startswith("summary-")]
        require(len(summaries) == 1, "exact mapped summary missing", "SCOPE_UNKNOWN")
        summary = self.run("show", head + ":" + summaries[0]).stdout
        require(summary.startswith("---\n") and "\n---\n" in summary,
                "summary front matter missing", "SCOPE_UNKNOWN")
        summary_front = summary.split("\n---\n", 1)[0]
        def field(front, key):
            values = re.findall(r"^" + key + r":[ \t]*(.*)$", front, re.M)
            require(len(values) == 1, "mapped field missing or duplicate", "SCOPE_UNKNOWN")
            return values[0]
        for key, expected in (("issue", number), ("branch", branch)):
            require(field(summary_front, key) == expected,
                    "mapped summary binding differs", "SCOPE_UNKNOWN")
        status = field(summary_front, "status")
        require(status in {"approved", "pr-open"},
                "mapped summary lifecycle differs", "SCOPE_UNKNOWN")
        if status == "pr-open":
            issue_url = field(summary_front, "gitea_url")
            pull_url = field(summary_front, "pr_url")
            require(re.fullmatch(r"https?://\S+/issues/" + number, issue_url) is not None
                    and re.fullmatch(re.escape(issue_url.rsplit("/issues/", 1)[0])
                                     + r"/pulls/[1-9][0-9]*", pull_url) is not None,
                    "open PR summary lacks its exact repository URL", "SCOPE_UNKNOWN")
        spec_names = re.findall(r"^  spec: ([A-Za-z0-9._-]+)\s*$", summary_front, re.M)
        spec_name = spec_names[0] if len(spec_names) == 1 else "01-spec.md" if match[2] is None else ""
        require(spec_name and directory + spec_name in names, "exact mapped spec missing", "SCOPE_UNKNOWN")
        spec = self.run("show", head + ":" + directory + spec_name).stdout
        require(spec.startswith("---\n") and "\n---\n" in spec, "spec front matter missing", "SCOPE_UNKNOWN")
        front = spec.split("\n---\n", 1)[0]
        # #408: approval lives in the summary only; the spec carries no lifecycle
        # status and only its binding is checked.
        for key, expected in (("issue", number), ("branch", branch)):
            require(field(front, key) == expected,
                    "mapped spec binding differs", "SCOPE_UNKNOWN")
        context = None

        def check_template(name):
            nonlocal context
            require(callable(self.template_context), "canonical template context required", "SCOPE_DENIED")
            if context is None:
                context = self.template_context()
            require(isinstance(context, (TemplateScopeContext, ExistingMainTemplateContext)),
                    "invalid template context", "BROKER_SURFACE_GAP")
            context.verify()
            if isinstance(context, TemplateScopeContext):
                require(context.holder, "repository does not hold vendored templates", "SCOPE_DENIED")
            else:
                # #445: update only; a first-time add is never granted here.
                require(self.ancestor(context.main, head),
                        "candidate does not contain the fresh template baseline", "BASE_BRANCH_STALE")
                try:
                    self._template_tree(context.main, name, required=True)
                except GitError as exc:
                    raise GitError("SCOPE_DENIED", "project source updates only a template "
                                   "already canonical on fresh main") from exc
            require(field(summary_front, "gitea_url") == context.repository_url + "/issues/" + number,
                    "template scope repository binding differs", "SCOPE_UNKNOWN")
            self._template_tree(head, name)
            self._template_worktree(name)

        parsed = scope_projection(front, directory, check_template=check_template)
        scope, historical = parsed.paths, parsed.history_paths
        if isinstance(context, ExistingMainTemplateContext):
            # #445: a history anchor never widens the project-source template
            # set; every template it names must stay in the current exact scope.
            require(set(historical) & CANONICAL_TEMPLATE_PATHS <= set(scope),
                    "project-source history template is outside the current exact scope", "SCOPE_DENIED")
        result = Scope(scope, parsed.history_head, historical, context)
        result.verify()
        return result


def validate_pre_push(data, *, branch, head, remote):
    """Verify the actual advertised old-id, including first-ref all-zeroes."""
    oid(head); oid(remote, True)
    require(type(data) is bytes and len(data) <= 4096, "invalid hook input", "GUARD_DENIED")
    try:
        lines = data.decode("ascii").splitlines()
    except UnicodeError as exc:
        raise GitError("GUARD_DENIED", "invalid hook encoding") from exc
    require(len(lines) == 1, "exactly one advertised update required", "REMOTE_BRANCH_MOVED")
    fields = lines[0].split()
    require(fields == [head, head, "refs/heads/" + branch, remote or ZERO],
            "advertised head/ref/old-id moved", "REMOTE_BRANCH_MOVED")
    return hashlib.sha256(data).hexdigest()


class PushGuard:
    """Fixed code/argv copied from this module, never an editable repo hook."""
    def __init__(self, repository, branch, head, remote, *, remote_name="origin", facts=None):
        self.repository = repository
        self.branch = branch
        self.head = oid(head)
        self.remote = oid(remote, True)
        self.remote_name = remote_name
        self.facts = facts

    def __enter__(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="aisoft-pre-push-")
        self.directory = Path(self.temporary.name)
        self.program = self.directory / "guard.py"
        self.program.write_bytes(Path(__file__).read_bytes())
        self.program.chmod(0o400)
        self.program_hash = hashlib.sha256(self.program.read_bytes()).hexdigest()
        require(self.program_hash == MODULE_SHA256, "loaded guard module changed", "GUARD_DRIFT")
        self.receipt_path = self.directory / "receipt.json"
        self.nonce = secrets.token_hex(32)
        args = ["/usr/bin/python3", "-I", "-S", "-B", str(self.program), "_pre_push",
                str(self.repository.repo), self.branch, self.head, self.remote or ZERO,
                str(self.receipt_path), self.nonce, self.program_hash]
        # These strings are broker-owned values; quote every shell literal.
        def quote(value):
            return "'" + value.replace("'", "'\"'\"'") + "'"
        self.guard_argv = args
        self.hook = self.directory / "pre-push"
        self.hook.write_text("#!/bin/sh\nexec " + " ".join(map(quote, args)) + ' "$@"\n')
        self.hook.chmod(0o500)
        self.hook_hash = hashlib.sha256(self.hook.read_bytes()).hexdigest()
        self.env = git_environment(self.repository.env, config=(("core.hooksPath", str(self.directory)),
                                   ("remote." + self.remote_name + ".mirror", "false")))
        self.argv = ["git", "push", "--porcelain", self.remote_name,
                     self.head + ":refs/heads/" + self.branch]
        return self

    def assert_pinned(self):
        require(self.program.is_file() and self.hook.is_file()
                and hashlib.sha256(self.program.read_bytes()).hexdigest() == self.program_hash
                and hashlib.sha256(self.hook.read_bytes()).hexdigest() == self.hook_hash,
                "fixed guard code drift", "GUARD_DRIFT")

    def run(self, runner=None):
        self.assert_pinned()
        if self.facts is not None:
            # #483: only from here on can anything have been written.
            self.facts.receipt.update(possible_write=True, write_status="UNKNOWN")
        return (runner or self.repository.runner)(self.argv, cwd=str(self.repository.repo), env=self.env)

    def receipt(self):
        if not self.receipt_path.is_file():
            return None
        require(self.receipt_path.stat().st_size <= 8192, "guard receipt exceeds bound", "GUARD_DENIED")
        try:
            data = json.loads(self.receipt_path.read_text())
        except (ValueError, OSError) as exc:
            raise GitError("GUARD_DENIED", "guard receipt unreadable") from exc
        require(data.get("nonce") == self.nonce and data.get("head") == self.head
                and data.get("remote") == self.remote and data.get("program_sha256") == self.program_hash,
                "guard receipt binding differs", "GUARD_DENIED")
        return data

    def __exit__(self, kind, error, _traceback):
        if self.facts is not None and error is not None:
            self.facts.note("transport", error)
        try:
            self.temporary.cleanup()
        except Exception as exc:
            if self.facts is None:
                raise
            # #483: a failed cleanup is reported, but never replaces the error or
            # the write status the transport already established.
            failure = GitError("GUARD_CLEANUP_FAILED", "guard cleanup failed", dict(self.facts.receipt))
            self.facts.note("transport", failure)
            if kind is None:
                raise failure from exc


def _require_verified_update(result, executed, head, branch):
    require(executed is not None, "fixed guard was not executed", "GUARD_NOT_EXECUTED")
    require(result.returncode == 0, "ordinary push refused/transport failed", "REMOTE_BRANCH_MOVED")
    statuses = [line.split("\t") for line in result.stdout.splitlines()
                if len(line) >= 2 and line[1] == "\t"]
    require(len(statuses) == 1 and statuses[0][0] in {" ", "*"}
            and statuses[0][1] == head + ":refs/heads/" + branch,
            "transport did not perform the verified ref update", "PUSH_STATUS_INVALID")


def ordinary_push(repository, *, remote_name, branch, head, remote, read_remote, runner=None,
                  facts=None):
    """One attempt only. Preserve an actual/possible write on every failure.

    facts comes only from the expected-head push (#483). It is told about each
    failure when it happens, so a later one cannot take its place. It does not
    change what runs. Two things differ from the old push: a write counts as
    possible only once the command starts, and a failed guard cleanup is raised
    with the receipt instead of hiding it.
    """
    receipt = {"head": oid(head), "previous_head": oid(remote, True),
               "observed_remote_head": None, "possible_write": False,
               "guard_executed": False, "write_status": "NOT_ATTEMPTED"}
    if facts is not None:
        facts.receipt = receipt
    with PushGuard(repository, branch, head, remote, remote_name=remote_name, facts=facts) as guard:
        receipt.update(argv=guard.argv, guard_program_sha256=guard.program_hash,
                       guard_hook_sha256=guard.hook_hash, guard_argv=guard.guard_argv)
        guard.assert_pinned()
        if facts is None:
            receipt["possible_write"] = True
            receipt["write_status"] = "UNKNOWN"
        stage = "transport"
        try:
            result = guard.run(runner)
            guard.assert_pinned()
            executed = guard.receipt()
            receipt["guard_executed"] = executed is not None
            if executed is not None and executed.get("code") != "PASS":
                receipt.update(possible_write=False, write_status="REFUSED")
                raise GitError(executed["code"], "pre-push guard refused transport")
            if facts is not None:
                # The outcome of the command is known before the remote is read.
                try:
                    _require_verified_update(result, executed, head, branch)
                except GitError as exc:
                    facts.note(stage, exc)
            stage = "readback"
            receipt["observed_remote_head"] = oid(read_remote(), True)
            _require_verified_update(result, executed, head, branch)
            require(receipt["observed_remote_head"] == head, "remote readback differs", "PUSH_READBACK_UNKNOWN")
            receipt["write_status"] = "PUBLISHED"
            return receipt
        except Exception as exc:
            if facts is not None:
                facts.note(stage, exc)
            if receipt["observed_remote_head"] is None:
                try:
                    receipt["observed_remote_head"] = oid(read_remote(), True)
                except Exception:
                    pass
            code = getattr(exc, "code", "PUSH_READBACK_UNKNOWN")
            raise GitError(code, str(exc), dict(receipt)) from exc


def qualified_broker_environment():
    """Read-only cooperative version binding before the installed Git write.

    This checks the dispatch and FF modules, not root custody or OS closure.
    Old/mixed surfaces stop before invoking the wrapper. No installation.
    """
    wrapper = Path("/usr/local/libexec/aisoft/host-access-broker")
    installed = Path("/usr/local/lib/aisoft-host-access")
    source = Path(__file__).resolve().parent
    pairs = [(source / name, installed / name) for name in (
        "aisoft_main_integration.py", "aisoft_worktree_owner.py", "aisoft_change_name.py",
        "aisoft_host_access/__init__.py", "aisoft_host_access/cli.py",
        "aisoft_host_access/broker.py", "aisoft_host_access/contract.py")]
    def digest(path):
        import stat
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_size <= 4 * 1024 * 1024,
                "broker file missing/nonregular/oversized", "BROKER_SURFACE_GAP")
        return hashlib.sha256(path.read_bytes()).hexdigest()
    try:
        require(digest(wrapper) == "88c663af3a3e3b710cc271e7ff671e279d38fc357657330682a338d6ba3f4135",
                "installed wrapper version differs", "BROKER_SURFACE_GAP")
        require(all(digest(a) == digest(b) for a, b in pairs),
                "installed dispatch/FF surface is old or mixed", "BROKER_SURFACE_GAP")
        require(digest(source / "aisoft_main_integration.py") == MODULE_SHA256,
                "loaded Git module changed", "BROKER_SURFACE_GAP")
    except OSError as exc:
        raise GitError("BROKER_SURFACE_GAP", "installed FF surface is unavailable") from exc
    from aisoft_worktree_owner import caller_session, SESSION_RE
    session = caller_session()
    require(SESSION_RE.fullmatch(session or ""), "owner session missing/invalid", "BROKER_SURFACE_GAP")
    env = git_environment()
    env["AISOFT_SESSION_ID"] = session
    env.update(PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1", PYTHONSAFEPATH="1")
    return env


def publication_projection(value, head, *, started=True):
    """Bounded non-secret audit fields; an invalid reply cannot prove zero write."""
    result = {"head": oid(head), "possible_write": bool(started), "outcome": "UNKNOWN"}
    if type(value) is not dict:
        return result
    for key in ("head", "pushed_head", "observed_remote_head", "previous_head",
                "original_remote_head", "main", "observed_main"):
        item = value.get(key)
        if item is None or (type(item) is str and SHA.fullmatch(item)):
            if key != "head" or item == head:
                result[key] = item
    for key in ("code", "write_status"):
        item = value.get(key)
        if type(item) is str and re.fullmatch(r"[A-Z][A-Z0-9_]{0,63}", item):
            result[key] = item
    # Only a complete exact-H receipt can lower possible_write for a no-op.
    if (value.get("status") == "PASS" and value.get("operation") == "git.push.change"
            and value.get("code") in {"PUBLISHED", "NOOP"}
            and value.get("pushed_head") == head and value.get("observed_remote_head") == head):
        result["outcome"] = value["code"]
        result["possible_write"] = value["code"] == "PUBLISHED"
    return result


def publication_message(message, receipt):
    return message + "; publication=" + json.dumps(receipt, sort_keys=True, separators=(",", ":"))


def publication_reference(message):
    """Read the non-secret projection carried through the existing CLI error."""
    marker = "; publication="
    if marker not in message:
        return None
    try:
        data = json.loads(message.split(marker, 1)[1])
        require(type(data) is dict and type(data.get("possible_write")) is bool,
                "invalid publication projection")
        oid(data.get("head")); oid(data.get("observed_remote_head"), True)
        return data
    except (ValueError, TypeError):
        return None


def _pre_push(argv):
    require(len(argv) == 9, "invalid fixed pre-push argv", "GUARD_DENIED")
    repo, branch, head, remote, output, nonce, program_hash, _name, _url = argv
    remote = None if remote == ZERO else remote
    result = {"nonce": nonce, "head": head, "remote": remote, "program_sha256": program_hash}
    try:
        require(hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == program_hash,
                "guard program drift", "GUARD_DRIFT")
        data = sys.stdin.buffer.read(4097)
        result["input_sha256"] = validate_pre_push(data, branch=branch, head=head, remote=remote)
        repository = GitRepository(repo)
        require(repository.text("symbolic-ref", "--short", "HEAD") == branch
                and repository.text("rev-parse", "HEAD") == head,
                "local HEAD moved before transport", "HEAD_MOVED")
        require(not repository.text("status", "--porcelain"), "local worktree became dirty", "WORKTREE_DIRTY")
        result["code"] = "PASS"
    except GitError as exc:
        result["code"] = exc.code
    fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as stream:
        json.dump(result, stream, sort_keys=True)
        stream.flush()
        os.fsync(stream.fileno())
    return 0 if result["code"] == "PASS" else 1


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "_pre_push":
        raise SystemExit(_pre_push(sys.argv[2:]))
    raise SystemExit("only the fixed pre-push entry is executable")
