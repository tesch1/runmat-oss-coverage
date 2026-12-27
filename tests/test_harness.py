import types
import tempfile
import pathlib
import unittest

from runmat_oss import behaviors, octave, packages, process, report, runner, workarounds


class Translate(unittest.TestCase):
    def check(self, source, expected, reason=None):
        code, found = octave.exclusion(source, octave.octave_only_names())
        self.assertEqual((code, found), (expected, reason))

    def test_spelling(self):
        self.check("if (x != 1) # note\n y = !z; endif", "if (x ~= 1) % note\n y = ~z; end")

    def test_assert_and_strings(self):
        self.check('assert (f ("a\'b"), 1)', "oss_assert (f ('a''b'), 1)")

    def test_line_break_in_parentheses(self):
        self.check("f (1,\n 2)", "f (1, ...\n 2)")
        self.check("x = [1\n 2]", "x = [1\n 2]")
        self.check("f (1, # one\n 2)", "f (1, ... % one\n 2)")

    def test_exclusion(self):
        self.assertEqual(octave.exclusion("x++;", set())[1], "operator ++")
        self.assertEqual(octave.exclusion("y = rows (x);", {"rows"})[1], "function rows")

    def test_error_pattern(self):
        self.assertEqual(octave.split_error_pattern("<bad input> f (1)"), ("bad input", "f (1)"))


class FunctionEnd(unittest.TestCase):
    def test_adds_end(self):
        self.assertEqual(workarounds.function_end("function f(x)\nif x, y = x(end); end\n\nfunction g\nz = 1;\n"),
                         "function f(x)\nif x, y = x(end); end\n\nend\nfunction g\nz = 1;\nend\n")

    def test_leaves_terminated_files(self):
        for text in ("function f\nx = 'if';\nend\n", "x = 1;\n", "function f\n% if\n%{\nfor\n%}\ny = a';\nend\n",
                     "function f\nproperties = 1;\ns.end = 2;\nend\n"):
            self.assertEqual(workarounds.function_end(text), text)

    def test_change_of_one_file(self):
        self.assertEqual(workarounds.change(["function-end"], b"function f\n% \xe9\n", "f"), b"function f\n% \xe9\nend\n")
        self.assertEqual(workarounds.change([], b"function f\r\n", "f"), b"function f\r\n")

    def test_marks(self):
        self.assertEqual([report.colored({"PASS": n, "ERROR": 100 - n})[0] for n in (0, 9, 10, 89, 90)], list("🔴🔴🟡🟡🟢"))
        self.assertEqual(sorted(["octave-11.3.0", "2026-121", "v0.7.8", "v0.6.2"], key=report.order),
                         ["v0.6.2", "v0.7.8", "2026-121", "octave-11.3.0"])

    def test_file_name(self):
        text = "% note\nfunction [a, b] = test(x)\na = test2(x);\n"
        self.assertEqual(workarounds.file_name(text, "erot"), text.replace("= test(", "= erot("))
        self.assertEqual(workarounds.file_name("function test\nend\n", "a"), "function a\nend\n")
        self.assertEqual(workarounds.file_name("x = 1;\nfunction test\nend\n", "a"), "x = 1;\nfunction test\nend\n")

    def test_file_name_with_many_comment_lines(self):
        text = "% note\r\n" * 200 + "x = 1;\r\n"
        self.assertEqual(workarounds.file_name(text, "a"), text)

    def test_utf8(self):
        self.assertEqual(workarounds.utf8("M\xfcller").encode("latin-1"), "M\xfcller".encode())
        self.assertEqual(workarounds.utf8("M\xc3\xbcller"), "M\xc3\xbcller")


class Report(unittest.TestCase):
    def test_cause(self):
        self.assertEqual(report.cause("ERROR", "Undefined function: abc < f.m:3"), "missing name: abc")
        self.assertEqual(report.cause("ERROR", "size [1 2], expected [3 4]"), report.cause("ERROR", "size [5 6], expected [7 8]"))

    def test_compare(self):
        old, new = {"a": ("PASS", ""), "b": ("FAIL", "")}, {"a": ("ERROR", ""), "b": ("PASS", "")}
        self.assertEqual(report.compare(old, new, "octave"), (["a"], ["b"]))
        self.assertEqual(report.compare({"b": ("FAIL", "")}, {"a": ("FAIL", "")}, "parse-x"), (["a"], ["b"]))


class Limits(unittest.TestCase):
    def test_seconds(self):
        self.assertEqual(process.seconds("1-02:03:04"), 93784)
        self.assertAlmostEqual(process.seconds("3:04.5"), 184.5)

    def test_notice(self):
        self.assertTrue(packages.MATHWORKS.search(b"% Copyright 1984-2004 The MathWorks, Inc."))
        self.assertFalse(packages.MATHWORKS.search(b"% Copyright 2004 A. Person"))


class Folders(unittest.TestCase):
    def test_folder_of_a_stopped_run(self):
        options = types.SimpleNamespace(cpu=10, memory=1, min_free=0, keep=False)
        program = types.SimpleNamespace(gpu=False, is_octave=False)
        with tempfile.TemporaryDirectory() as work:
            old = pathlib.Path(work) / "tests" / "1" / "tmp"
            old.mkdir(parents=True)
            r = runner.Run(program, work, options).execute("echo ok\n", command=lambda f: ["/bin/sh", str(f)])
            self.assertEqual(r.out.strip(), "ok")

    def test_text_of_a_panic(self):
        options = types.SimpleNamespace(cpu=10, memory=1, min_free=0, keep=False)
        with tempfile.TemporaryDirectory() as work:
            r = runner.Run(types.SimpleNamespace(gpu=False), work, options)
            err = "\nthread 'main' panicked at crates/a/src/b.rs:10:5:\nindex out of bounds\nnote: more\n"
            self.assertEqual(r.classify(process.Result(101, "", err, 1, 1, None)),
                             ("CRASH", "panic: panicked at crates/a/src/b.rs:10:5: index out of bounds"))


class Behaviors(unittest.TestCase):
    def test_files(self):
        for name, b in behaviors.load().items():
            with self.subTest(name):
                self.assertIn("run.m", b["files"])
                self.assertTrue(b["expect"].strip())
                self.assertNotIn("#", b["title"])
                self.assertNotIn("\n", b["title"])


if __name__ == "__main__":
    unittest.main()
