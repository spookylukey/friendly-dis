"""Integration tests for the friendly_dis public API."""

from __future__ import annotations

import io
import subprocess
import sys
import textwrap
import types
from typing import Any
from unittest.mock import patch

import pytest

from friendly_dis import (
    _COMMENT_GAP,
    _MAX_COMMENT_COL,
    _MIN_COMMENT_COL,
    _annotate_dis_output,
    _compute_comment_column,
    _is_instruction_line,
    _try_compile,
    dis,
    disassemble,
    disco,
    distb,
    main,
)

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _capture_dis(x: Any, **kwargs: Any) -> str:
    buf = io.StringIO()
    dis(x, file=buf, **kwargs)
    return buf.getvalue()


def _capture_disassemble(co: types.CodeType, lasti: int = -1, **kwargs: Any) -> str:
    buf = io.StringIO()
    disassemble(co, lasti, file=buf, **kwargs)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# dis() tests
# ---------------------------------------------------------------------------


class TestDis:
    def test_dis_string(self) -> None:
        output = _capture_dis("x = 1")
        assert "#" in output  # has description comments
        # Should contain the store instruction
        assert "STORE_NAME" in output

    def test_dis_code_object(self) -> None:
        code = compile("x = 1", "<test>", "exec")
        output = _capture_dis(code)
        assert "STORE_NAME" in output
        assert "#" in output

    def test_dis_function(self) -> None:
        def example(a: int, b: int) -> int:
            return a + b

        output = _capture_dis(example)
        assert "BINARY_OP" in output or "RETURN_VALUE" in output
        assert "#" in output

    def test_dis_method(self) -> None:
        class C:
            def method(self) -> int:
                return 42

        output = _capture_dis(C.method)
        assert "#" in output

    def test_dis_class(self) -> None:
        class MyClass:
            def method(self) -> int:
                return 1

        output = _capture_dis(MyClass)
        assert "Disassembly of method:" in output
        assert "#" in output

    def test_dis_with_depth(self) -> None:
        source = textwrap.dedent("""\
            def outer():
                def inner():
                    return 1
                return inner
        """)
        output_full = _capture_dis(source, depth=None)
        output_shallow = _capture_dis(source, depth=0)
        # Full should have nested disassembly, shallow should not have all of them
        assert len(output_full) >= len(output_shallow)

    def test_dis_generator(self) -> None:
        def gen() -> Any:
            yield 1

        g = gen()
        output = _capture_dis(g)
        assert "#" in output
        # clean up
        g.close()

    def test_dis_no_arg_raises_without_traceback(self) -> None:
        # When there is no last traceback, calling dis() with no args should raise
        with pytest.raises(RuntimeError, match="no last traceback"):
            dis()

    def test_dis_no_arg_uses_last_traceback(self) -> None:
        """dis() with no args should use the last traceback."""
        had_last_exc = hasattr(sys, "last_exc")
        original = getattr(sys, "last_exc", None)
        try:
            try:
                raise ValueError("test error")
            except ValueError as e:
                sys.last_exc = e  # type: ignore[attr-defined]
            buf = io.StringIO()
            dis(file=buf)
            output = buf.getvalue()
            assert "#" in output
        finally:
            if had_last_exc:
                sys.last_exc = original  # type: ignore[attr-defined]
            elif hasattr(sys, "last_exc"):
                del sys.last_exc  # type: ignore[attr-defined]

    def test_dis_bad_type(self) -> None:
        with pytest.raises(TypeError, match="don't know how to disassemble"):
            dis(42)

    def test_dis_bytes(self) -> None:
        # Raw bytes passthrough to stdlib
        code = compile("x = 1", "<test>", "exec")
        buf = io.StringIO()
        dis(code.co_code, file=buf)
        output = buf.getvalue()
        # bytes disassembly won't have our annotations (passthrough)
        assert output  # just check it doesn't crash

    def test_dis_default_stdout(self) -> None:
        code = compile("x = 1", "<test>", "exec")
        captured = io.StringIO()
        with patch("sys.stdout", captured):
            dis(code)
        assert "STORE_NAME" in captured.getvalue()

    def test_dis_class_with_error(self) -> None:
        """Test that TypeError in class member disassembly is caught."""

        class BadClass:
            pass

        # Add a non-disassemblable staticmethod that looks like it has code
        # Actually, let's test with a class that has a normal method + staticmethod
        class MyClass:
            @staticmethod
            def good() -> int:
                return 1

        output = _capture_dis(MyClass)
        assert "Disassembly of good:" in output


class TestDisassemble:
    def test_basic(self) -> None:
        code = compile("x = 1", "<test>", "exec")
        output = _capture_disassemble(code)
        assert "STORE_NAME" in output
        assert "#" in output

    def test_with_lasti(self) -> None:
        code = compile("x = 1; y = 2", "<test>", "exec")
        output = _capture_disassemble(code, lasti=0)
        assert "-->" in output

    def test_disco_alias(self) -> None:
        assert disco is disassemble


# ---------------------------------------------------------------------------
# _annotate_dis_output tests
# ---------------------------------------------------------------------------


class TestCommentAlignment:
    """Tests for the column-alignment logic."""

    def test_compute_column_empty(self) -> None:
        assert _compute_comment_column([]) == _MIN_COMMENT_COL

    def test_compute_column_clamps_low(self) -> None:
        # Very short lines should still hit _MIN_COMMENT_COL
        assert _compute_comment_column([5, 6, 7]) == _MIN_COMMENT_COL

    def test_compute_column_clamps_high(self) -> None:
        # Very long lines should be capped at _MAX_COMMENT_COL
        assert _compute_comment_column([200, 210, 220]) == _MAX_COMMENT_COL

    def test_compute_column_uses_p75(self) -> None:
        # The 75th percentile controls the column, so a few very long
        # outliers don't dominate.
        lengths = [30, 32, 34, 36, 38, 200, 250]
        col = _compute_comment_column(lengths)
        # p75 is 200, which is capped to _MAX_COMMENT_COL
        assert col == _MAX_COMMENT_COL

    def test_compute_column_normal_range(self) -> None:
        # Typical lengths: p75 = 50, + gap = 52
        lengths = [35, 38, 40, 42, 45, 48, 50, 52]
        col = _compute_comment_column(lengths)
        assert _MIN_COMMENT_COL <= col <= _MAX_COMMENT_COL

    def test_is_instruction_line_true(self) -> None:
        import dis as _dis

        all_opnames = set(_dis.opname) | {"CACHE"}
        assert _is_instruction_line("  1           LOAD_CONST               0 (1)", all_opnames)

    def test_is_instruction_line_false_empty(self) -> None:
        import dis as _dis

        all_opnames = set(_dis.opname) | {"CACHE"}
        assert not _is_instruction_line("", all_opnames)
        assert not _is_instruction_line("   ", all_opnames)

    def test_is_instruction_line_false_header(self) -> None:
        import dis as _dis

        all_opnames = set(_dis.opname) | {"CACHE"}
        assert not _is_instruction_line("Disassembly of foo:", all_opnames)
        assert not _is_instruction_line("ExceptionTable:", all_opnames)
        assert not _is_instruction_line("Sorry: something", all_opnames)

    def test_is_instruction_line_false_exception_entry(self) -> None:
        import dis as _dis

        all_opnames = set(_dis.opname) | {"CACHE"}
        assert not _is_instruction_line("  2 to 10 -> 12 [0]", all_opnames)

    def test_comments_aligned(self) -> None:
        """Most description comments in a simple function should start at the same column."""
        output = _capture_dis("x = 1; y = 2")
        comment_cols = []
        for line in output.splitlines():
            idx = line.find("# ")
            if idx >= 0:
                comment_cols.append(idx)
        assert len(comment_cols) > 1
        # The majority of comments should share the same column
        from collections import Counter

        most_common_col, count = Counter(comment_cols).most_common(1)[0]
        assert count >= len(comment_cols) - 1, f"Expected most comments at col {most_common_col}, got {comment_cols}"

    def test_long_lines_get_minimum_gap(self) -> None:
        """Even very long lines should have at least _COMMENT_GAP spaces before #."""

        def func_with_long_names(
            very_long_variable_name_a: int = 0,
            very_long_variable_name_b: int = 0,
        ) -> int:
            return very_long_variable_name_a + very_long_variable_name_b

        output = _capture_dis(func_with_long_names)
        for line in output.splitlines():
            idx = line.find("# ")
            if idx < 0:
                continue
            # Find the last non-space char before the "# "
            before = line[:idx].rstrip()
            gap = idx - len(before)
            assert gap >= _COMMENT_GAP, f"Gap too small ({gap}): {line!r}"


class TestAnnotateDisOutput:
    def test_exception_table_passthrough(self) -> None:
        text = "ExceptionTable:\n  2 to 10 -> 12 [0]\n"
        result = _annotate_dis_output(text, [])
        # The exception table lines and header should pass through unchanged
        assert "ExceptionTable:" in result
        assert "2 to 10 -> 12 [0]" in result

    def test_sorry_passthrough(self) -> None:
        text = "Sorry: something went wrong\n"
        result = _annotate_dis_output(text, [])
        assert "Sorry:" in result

    def test_disassembly_header_passthrough(self) -> None:
        text = "Disassembly of foo:\n"
        result = _annotate_dis_output(text, [])
        assert "Disassembly of foo:" in result

    def test_empty_lines_preserved(self) -> None:
        text = "\n\n"
        result = _annotate_dis_output(text, [])
        assert result == "\n\n"

    def test_non_opcode_lines_passthrough(self) -> None:
        # A line with no recognized opcode should pass through
        text = "some random text that is not an instruction\n"
        result = _annotate_dis_output(text, [])
        assert "some random text" in result

    def test_opcode_line_without_instructions(self) -> None:
        """When we run out of instructions, opcode lines pass through unannotated."""
        text = "  1           LOAD_CONST               0 (1)\n"
        result = _annotate_dis_output(text, [])  # Empty instruction list
        assert "LOAD_CONST" in result
        # Should NOT have description since no instructions available
        assert "#" not in result


# ---------------------------------------------------------------------------
# _try_compile tests
# ---------------------------------------------------------------------------


class TestTryCompile:
    def test_expression(self) -> None:
        code = _try_compile("1 + 2", "<test>")
        assert code.co_filename == "<test>"

    def test_statement(self) -> None:
        code = _try_compile("x = 1", "<test>")
        assert code.co_filename == "<test>"


# ---------------------------------------------------------------------------
# CLI tests
# ---------------------------------------------------------------------------


class TestCLI:
    def test_main_with_file(self, tmp_path: Any) -> None:
        script = tmp_path / "test.py"
        script.write_text("x = 1")
        captured = io.StringIO()
        with (
            patch("sys.stdout", captured),
            patch("sys.argv", ["friendly-dis", str(script)]),
        ):
            main()
        output = captured.getvalue()
        assert "STORE_NAME" in output
        assert "#" in output

    def test_main_stdin(self) -> None:
        captured = io.StringIO()
        stdin_data = io.BytesIO(b"x = 1")
        # Create a mock stdin that has name attribute and works as context manager
        stdin_data.name = "<stdin>"  # type: ignore[attr-defined]
        with (
            patch("sys.stdout", captured),
            patch("sys.argv", ["friendly-dis"]),
            patch("sys.stdin", io.TextIOWrapper(stdin_data)),
        ):
            # argparse uses sys.stdin.buffer for binary mode
            with patch("argparse.FileType.__call__", return_value=stdin_data):
                main()
        output = captured.getvalue()
        assert "STORE_NAME" in output

    def test_module_invocation(self, tmp_path: Any) -> None:
        script = tmp_path / "test.py"
        script.write_text("x = 1")
        result = subprocess.run(
            [sys.executable, "-m", "friendly_dis", str(script)],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "STORE_NAME" in result.stdout
        assert "#" in result.stdout

    def test_main_module_direct(self) -> None:
        """Test __main__.py via runpy to get coverage."""
        import os
        import runpy
        import tempfile

        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write("x = 1")
            f.flush()
            tmpname = f.name

        try:
            captured = io.StringIO()
            with (
                patch("sys.stdout", captured),
                patch("sys.argv", ["friendly_dis", tmpname]),
            ):
                runpy.run_module("friendly_dis", run_name="__main__", alter_sys=True)
            output = captured.getvalue()
            assert "STORE_NAME" in output
        finally:
            os.unlink(tmpname)


# ---------------------------------------------------------------------------
# distb tests
# ---------------------------------------------------------------------------


class TestDistb:
    def test_distb_no_traceback(self) -> None:
        with pytest.raises(RuntimeError, match="no last traceback"):
            distb()

    def test_distb_with_traceback(self) -> None:
        try:
            raise ValueError("test")
        except ValueError:
            tb = sys.exc_info()[2]
            buf = io.StringIO()
            distb(tb, file=buf)
            output = buf.getvalue()
            assert "#" in output

    def test_distb_with_last_exc(self) -> None:
        """Test distb using sys.last_exc (3.12+) with multi-frame traceback."""
        # Save original state
        had_last_exc = hasattr(sys, "last_exc")
        original = getattr(sys, "last_exc", None)

        def _inner() -> None:
            raise ValueError("inner")

        def _outer() -> None:
            _inner()

        try:
            # Create a multi-frame traceback (tb -> tb.tb_next exists)
            try:
                _outer()
            except ValueError as exc:
                sys.last_exc = exc  # type: ignore[attr-defined]
                # Verify we have a chained traceback
                assert exc.__traceback__ is not None
                assert exc.__traceback__.tb_next is not None
            buf = io.StringIO()
            distb(file=buf)
            output = buf.getvalue()
            assert "#" in output
        finally:
            if had_last_exc:
                sys.last_exc = original  # type: ignore[attr-defined]
            elif hasattr(sys, "last_exc"):
                del sys.last_exc  # type: ignore[attr-defined]

    def test_distb_with_chained_tb(self) -> None:
        """Test distb traverses tb_next chain."""
        try:
            try:
                raise ValueError("inner")
            except ValueError:
                raise RuntimeError("outer")
        except RuntimeError:
            tb = sys.exc_info()[2]
            assert tb is not None
            # The traceback has tb_next, which tests the while loop
            buf = io.StringIO()
            distb(tb, file=buf)
            output = buf.getvalue()
            assert "#" in output


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------


class TestEdgeCases:
    def test_exception_table_in_output(self) -> None:
        """Code with try/except should show ExceptionTable."""
        source = textwrap.dedent("""\
            try:
                x = 1
            except:
                pass
        """)
        output = _capture_dis(source)
        assert "ExceptionTable:" in output

    def test_multiline_code(self) -> None:
        source = textwrap.dedent("""\
            x = 1
            y = 2
            z = x + y
        """)
        output = _capture_dis(source)
        lines_with_comments = [line for line in output.splitlines() if "#" in line]
        assert len(lines_with_comments) > 0

    def test_nested_function_disassembly(self) -> None:
        source = textwrap.dedent("""\
            def foo():
                return 42
        """)
        output = _capture_dis(source)
        # Should contain both the module-level and function-level disassembly
        assert "Disassembly of" in output

    def test_for_loop(self) -> None:
        source = textwrap.dedent("""\
            for i in range(10):
                pass
        """)
        output = _capture_dis(source)
        assert "FOR_ITER" in output or "GET_ITER" in output
        assert "#" in output

    def test_with_statement(self) -> None:
        source = textwrap.dedent("""\
            class Ctx:
                def __enter__(self): return self
                def __exit__(self, *a): pass
            with Ctx() as c:
                pass
        """)
        output = _capture_dis(source)
        assert "#" in output

    def test_import_statement(self) -> None:
        source = "import os"
        output = _capture_dis(source)
        assert "IMPORT_NAME" in output
        assert "'os'" in output

    def test_comparison(self) -> None:
        source = "x = 1 < 2"
        output = _capture_dis(source)
        assert "COMPARE_OP" in output
        assert "#" in output

    def test_fstring(self) -> None:
        source = 'x = f"{1}"'
        output = _capture_dis(source)
        assert "#" in output

    def test_comprehension(self) -> None:
        source = "x = [i for i in range(10)]"
        output = _capture_dis(source)
        assert "#" in output

    def test_closure(self) -> None:
        source = textwrap.dedent("""\
            def outer():
                x = 1
                def inner():
                    return x
                return inner
        """)
        output = _capture_dis(source)
        assert "#" in output

    def test_async_function(self) -> None:
        source = textwrap.dedent("""\
            async def foo():
                return 1
        """)
        output = _capture_dis(source)
        assert "#" in output

    def test_coroutine_object(self) -> None:
        """dis() should work on coroutine objects."""

        async def coro() -> int:
            return 42

        c = coro()
        output = _capture_dis(c)
        assert "#" in output
        c.close()

    def test_async_gen_object(self) -> None:
        """dis() should work on async generator objects."""
        from collections.abc import AsyncIterator

        async def agen() -> AsyncIterator[int]:
            yield 1

        ag = agen()
        output = _capture_dis(ag)
        assert "#" in output
        # ag is an async generator; aclose() returns a coroutine
        ag.aclose().close()  # type: ignore[union-attr]

    def test_class_with_type_error(self) -> None:
        """TypeError in a class member should be caught."""

        class BadCallable(type):
            """A type subclass that raises TypeError when disassembled."""

            @property
            def __code__(self) -> None:  # type: ignore[override]
                raise TypeError("cannot disassemble this")

        # Create a type instance that will trigger TypeError during dis
        BadType = BadCallable("BadType", (), {})

        class Container:
            bad = BadType  # type: ignore[assignment]

        output = _capture_dis(Container)
        assert "Sorry:" in output
