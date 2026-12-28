import os
import subprocess
import sys
import tempfile
import unittest


INTERPRETER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "Befunge-93.py")


class DivisionTests(unittest.TestCase):
    def interpret(self, code, answers=""):
        with tempfile.TemporaryDirectory() as directory:
            program = os.path.join(directory, "program.bf")
            with open(program, "w") as handle:
                handle.write(code)
            return subprocess.run([sys.executable, INTERPRETER, program],
                                  input=answers, universal_newlines=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  timeout=5)

    def test_zero_divisor_pushes_the_answer_and_continues(self):
        for op in ("/", "%"):
            with self.subTest(op=op):
                result = self.interpret("10" + op + "2+.@", "oops\n-5\n")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("1 " + op + " 0", result.stdout)
                self.assertTrue(result.stdout.endswith("-3\n"))

    def test_nonzero_divisors_need_no_input(self):
        result = self.interpret("72/.72%.@")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "31\n")

    def test_closed_input_reports_why_the_program_stopped(self):
        result = self.interpret("10/.@")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("integer", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
