"""Helpers of the edit scripts of experiment 135: every replacement must match exactly once;
nothing is written unless all do."""
import pathlib


class Edits:
    def __init__(self, path, expect_sha256=None, text=None):
        """`text`: start from this text and not from the file (a later pass of edits on the
        outcome of an earlier one); `path` is then only the file that apply(write=True) writes."""
        import hashlib
        self.path = pathlib.Path(path)
        self.text = self.path.read_text() if text is None else text
        self.sha_before = hashlib.sha256(self.text.encode()).hexdigest()
        if expect_sha256 is not None and self.sha_before != expect_sha256:
            raise SystemExit(f"{self.path.name} has SHA-256 {self.sha_before}, not {expect_sha256}: these edits were written for the other text")
        self.ops = []
        self.errors = []

    def rep(self, old, new):
        """Replace the text `old`, which must occur exactly once."""
        self.ops.append(("rep", old, new))

    def line(self, prefix, new):
        """Replace the whole line that begins with `prefix` (exactly one line must)."""
        self.ops.append(("line", prefix, new))

    def after(self, prefix, new):
        """Insert `new` as new line(s) after the line that begins with `prefix`."""
        self.ops.append(("after", prefix, new))

    def before(self, prefix, new):
        self.ops.append(("before", prefix, new))

    def between(self, start_prefix, end_prefix, new):
        """Replace the lines from the one that begins with `start_prefix` up to, and not
        including, the next line that begins with `end_prefix`, by `new` and one empty line."""
        self.ops.append(("between", (start_prefix, end_prefix), new))

    def apply(self, write=True):
        t = self.text
        for kind, a, b in self.ops:
            if kind == "rep":
                n = t.count(a)
                if n != 1:
                    self.errors.append((n, kind, a[:90])); continue
                t = t.replace(a, b)
            elif kind == "between":
                lines = t.split("\n")
                hit = [i for i, l in enumerate(lines) if l.startswith(a[0])]
                end = [k for k, l in enumerate(lines) if hit and k > hit[0] and l.startswith(a[1])]
                if len(hit) != 1 or not end:
                    self.errors.append((len(hit), kind, a[0][:60] + " ... " + a[1][:30])); continue
                lines[hit[0]:end[0]] = b.strip("\n").split("\n") + [""]
                t = "\n".join(lines)
            else:
                lines = t.split("\n")
                hit = [i for i, l in enumerate(lines) if l.startswith(a)]
                if len(hit) != 1:
                    self.errors.append((len(hit), kind, a[:90])); continue
                i = hit[0]
                if kind == "line": lines[i] = b
                elif kind == "after": lines[i + 1:i + 1] = b.split("\n")
                elif kind == "before": lines[i:i] = b.split("\n")
                t = "\n".join(lines)
        if self.errors:
            for e in self.errors: print("NO UNIQUE MATCH (found %d) %s: %r" % e)
            raise SystemExit("nothing written")
        if write: self.path.write_text(t)
        return t

