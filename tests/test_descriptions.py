"""Tests for friendly_dis._descriptions."""

from __future__ import annotations

from friendly_dis._descriptions import _describe_instrumented, _ordinal, _q, describe


class TestOrdinal:
    def test_first(self) -> None:
        assert _ordinal(1) == "1st"

    def test_second(self) -> None:
        assert _ordinal(2) == "2nd"

    def test_third(self) -> None:
        assert _ordinal(3) == "3rd"

    def test_fourth(self) -> None:
        assert _ordinal(4) == "4th"

    def test_eleventh(self) -> None:
        assert _ordinal(11) == "11th"

    def test_twelfth(self) -> None:
        assert _ordinal(12) == "12th"

    def test_thirteenth(self) -> None:
        assert _ordinal(13) == "13th"

    def test_twenty_first(self) -> None:
        assert _ordinal(21) == "21st"

    def test_non_int(self) -> None:
        assert _ordinal("abc") == "abc"

    def test_none(self) -> None:
        assert _ordinal(None) == "None"


class TestQ:
    def test_non_empty(self) -> None:
        assert _q("foo") == "'foo'"

    def test_empty(self) -> None:
        assert _q("") == ""


class TestDescribeStackOps:
    def test_pop_top(self) -> None:
        assert describe("POP_TOP", None, None, "") == "Remove the top of stack"

    def test_push_null(self) -> None:
        assert describe("PUSH_NULL", None, None, "") == "Push a NULL onto the stack"

    def test_copy_with_arg(self) -> None:
        result = describe("COPY", 2, 2, "")
        assert "2nd" in result

    def test_copy_zero_arg(self) -> None:
        result = describe("COPY", 0, 0, "")
        assert "Copy" in result

    def test_swap(self) -> None:
        result = describe("SWAP", 3, 3, "")
        assert "3rd" in result

    def test_swap_no_arg(self) -> None:
        result = describe("SWAP", None, None, "")
        assert "Swap" in result

    def test_cache(self) -> None:
        assert "cache" in describe("CACHE", 0, None, "").lower()

    def test_nop(self) -> None:
        assert "nothing" in describe("NOP", None, None, "").lower()

    def test_reserved(self) -> None:
        assert "unused" in describe("RESERVED", None, None, "").lower()

    def test_extended_arg(self) -> None:
        assert "Extend" in describe("EXTENDED_ARG", 0, 0, "")

    def test_resume(self) -> None:
        assert "resume" in describe("RESUME", 0, 0, "").lower()

    def test_resume_check(self) -> None:
        assert "resume" in describe("RESUME_CHECK", 0, 0, "").lower()

    def test_not_taken(self) -> None:
        assert "not taken" in describe("NOT_TAKEN", None, None, "").lower()

    def test_enter_executor(self) -> None:
        assert "JIT" in describe("ENTER_EXECUTOR", None, None, "")


class TestDescribeLoadOps:
    def test_load_const(self) -> None:
        result = describe("LOAD_CONST", 0, 42, "42")
        assert "42" in result

    def test_load_const_no_repr(self) -> None:
        result = describe("LOAD_CONST", 0, 42, "")
        assert "constant" in result.lower()

    def test_load_const_immortal(self) -> None:
        result = describe("LOAD_CONST_IMMORTAL", 0, 42, "42")
        assert "42" in result

    def test_load_const_mortal(self) -> None:
        result = describe("LOAD_CONST_MORTAL", 0, 42, "42")
        assert "42" in result

    def test_load_small_int(self) -> None:
        result = describe("LOAD_SMALL_INT", 5, 5, "")
        assert "5" in result

    def test_load_small_int_no_arg(self) -> None:
        result = describe("LOAD_SMALL_INT", None, None, "")
        assert "small integer" in result.lower()

    def test_load_fast(self) -> None:
        result = describe("LOAD_FAST", 0, "x", "x")
        assert "'x'" in result

    def test_load_fast_no_repr(self) -> None:
        result = describe("LOAD_FAST", 0, "x", "")
        assert "local variable" in result.lower()

    def test_load_fast_borrow(self) -> None:
        result = describe("LOAD_FAST_BORROW", 0, "x", "x")
        assert "'x'" in result

    def test_load_fast_check(self) -> None:
        result = describe("LOAD_FAST_CHECK", 0, "x", "x")
        assert "check" in result.lower()

    def test_load_fast_check_no_repr(self) -> None:
        result = describe("LOAD_FAST_CHECK", 0, "x", "")
        assert "bound check" in result.lower()

    def test_load_fast_and_clear(self) -> None:
        result = describe("LOAD_FAST_AND_CLEAR", 0, "x", "x")
        assert "clear" in result.lower()

    def test_load_fast_and_clear_no_repr(self) -> None:
        result = describe("LOAD_FAST_AND_CLEAR", 0, "x", "")
        assert "clear" in result.lower()

    def test_load_fast_load_fast(self) -> None:
        result = describe("LOAD_FAST_LOAD_FAST", 0, ("x", "y"), "x, y")
        assert "two local" in result.lower()

    def test_load_fast_load_fast_no_repr(self) -> None:
        result = describe("LOAD_FAST_LOAD_FAST", 0, ("x", "y"), "")
        assert "two local" in result.lower()

    def test_load_fast_borrow_load_fast_borrow(self) -> None:
        result = describe("LOAD_FAST_BORROW_LOAD_FAST_BORROW", 0, ("x", "y"), "x, y")
        assert "two local" in result.lower()

    def test_load_name(self) -> None:
        result = describe("LOAD_NAME", 0, "foo", "foo")
        assert "'foo'" in result

    def test_load_name_no_repr(self) -> None:
        result = describe("LOAD_NAME", 0, "foo", "")
        assert "name" in result.lower()

    def test_load_global(self) -> None:
        result = describe("LOAD_GLOBAL", 0, "print", "print")
        assert "'print'" in result

    def test_load_global_no_repr(self) -> None:
        result = describe("LOAD_GLOBAL", 0, "print", "")
        assert "global" in result.lower()

    def test_load_global_module(self) -> None:
        result = describe("LOAD_GLOBAL_MODULE", 0, "os", "os")
        assert "module global" in result.lower()

    def test_load_global_builtin(self) -> None:
        result = describe("LOAD_GLOBAL_BUILTIN", 0, "print", "print")
        assert "builtin" in result.lower()

    def test_load_attr(self) -> None:
        result = describe("LOAD_ATTR", 0, "bar", "bar")
        assert "'bar'" in result

    def test_load_attr_no_repr(self) -> None:
        result = describe("LOAD_ATTR", 0, "bar", "")
        assert "attribute" in result.lower()

    def test_load_method(self) -> None:
        result = describe("LOAD_METHOD", 0, "run", "run")
        assert "method" in result.lower()

    def test_load_method_no_repr(self) -> None:
        result = describe("LOAD_METHOD", 0, "run", "")
        assert "method" in result.lower()

    def test_load_super_attr(self) -> None:
        result = describe("LOAD_SUPER_ATTR", 0, "x", "x")
        assert "super" in result.lower()

    def test_load_super_attr_no_repr(self) -> None:
        result = describe("LOAD_SUPER_ATTR", 0, "x", "")
        assert "super" in result.lower()

    def test_load_super_method(self) -> None:
        result = describe("LOAD_SUPER_METHOD", 0, "x", "x")
        assert "super" in result.lower()

    def test_load_super_method_no_repr(self) -> None:
        result = describe("LOAD_SUPER_METHOD", 0, "x", "")
        assert "super" in result.lower()

    def test_load_zero_super_attr(self) -> None:
        result = describe("LOAD_ZERO_SUPER_ATTR", 0, "x", "x")
        assert "zero-arg" in result.lower()

    def test_load_zero_super_attr_no_repr(self) -> None:
        result = describe("LOAD_ZERO_SUPER_ATTR", 0, "x", "")
        assert "zero-arg" in result.lower()

    def test_load_zero_super_method(self) -> None:
        result = describe("LOAD_ZERO_SUPER_METHOD", 0, "x", "x")
        assert "zero-arg" in result.lower()

    def test_load_zero_super_method_no_repr(self) -> None:
        result = describe("LOAD_ZERO_SUPER_METHOD", 0, "x", "")
        assert "zero-arg" in result.lower()

    def test_load_deref(self) -> None:
        result = describe("LOAD_DEREF", 0, "x", "x")
        assert "closure" in result.lower()

    def test_load_deref_no_repr(self) -> None:
        result = describe("LOAD_DEREF", 0, "x", "")
        assert "closure" in result.lower()

    def test_load_closure(self) -> None:
        result = describe("LOAD_CLOSURE", 0, "x", "x")
        assert "closure" in result.lower()

    def test_load_closure_no_repr(self) -> None:
        result = describe("LOAD_CLOSURE", 0, "x", "")
        assert "closure" in result.lower()

    def test_load_from_dict_or_deref(self) -> None:
        result = describe("LOAD_FROM_DICT_OR_DEREF", 0, "x", "x")
        assert "mapping" in result.lower()

    def test_load_from_dict_or_deref_no_repr(self) -> None:
        result = describe("LOAD_FROM_DICT_OR_DEREF", 0, "x", "")
        assert "mapping" in result.lower()

    def test_load_from_dict_or_globals(self) -> None:
        result = describe("LOAD_FROM_DICT_OR_GLOBALS", 0, "x", "x")
        assert "globals" in result.lower()

    def test_load_from_dict_or_globals_no_repr(self) -> None:
        result = describe("LOAD_FROM_DICT_OR_GLOBALS", 0, "x", "")
        assert "mapping" in result.lower()

    def test_load_locals(self) -> None:
        assert "locals" in describe("LOAD_LOCALS", None, None, "").lower()

    def test_load_build_class(self) -> None:
        assert "__build_class__" in describe("LOAD_BUILD_CLASS", None, None, "")

    def test_load_assertion_error(self) -> None:
        assert "AssertionError" in describe("LOAD_ASSERTION_ERROR", None, None, "")

    def test_load_common_constant(self) -> None:
        result = describe("LOAD_COMMON_CONSTANT", 0, None, "NotImplementedError")
        assert "NotImplementedError" in result

    def test_load_common_constant_no_repr(self) -> None:
        result = describe("LOAD_COMMON_CONSTANT", 0, None, "")
        assert "common constant" in result.lower()

    def test_load_special(self) -> None:
        result = describe("LOAD_SPECIAL", 0, None, "__exit__")
        assert "__exit__" in result

    def test_load_special_no_repr(self) -> None:
        result = describe("LOAD_SPECIAL", 0, None, "")
        assert "special" in result.lower()

    def test_load_attr_specialized(self) -> None:
        result = describe("LOAD_ATTR_INSTANCE_VALUE", 0, "x", "x")
        assert "instance value" in result.lower()

    def test_load_attr_specialized_no_repr(self) -> None:
        result = describe("LOAD_ATTR_SLOT", 0, "x", "")
        assert "slot" in result.lower()

    def test_load_super_attr_specialized(self) -> None:
        result = describe("LOAD_SUPER_ATTR_ATTR", 0, "x", "x")
        assert "super" in result.lower()

    def test_load_super_attr_specialized_no_repr(self) -> None:
        result = describe("LOAD_SUPER_ATTR_METHOD", 0, "x", "")
        assert "super" in result.lower()


class TestDescribeStoreOps:
    def test_store_fast(self) -> None:
        result = describe("STORE_FAST", 0, "x", "x")
        assert "'x'" in result

    def test_store_fast_no_repr(self) -> None:
        result = describe("STORE_FAST", 0, "x", "")
        assert "local variable" in result.lower()

    def test_store_fast_maybe_null(self) -> None:
        result = describe("STORE_FAST_MAYBE_NULL", 0, "x", "x")
        assert "null" in result.lower()

    def test_store_fast_maybe_null_no_repr(self) -> None:
        result = describe("STORE_FAST_MAYBE_NULL", 0, "x", "")
        assert "null" in result.lower()

    def test_store_fast_load_fast(self) -> None:
        result = describe("STORE_FAST_LOAD_FAST", 0, ("x", "y"), "x, y")
        assert "store" in result.lower() and "load" in result.lower()

    def test_store_fast_load_fast_no_repr(self) -> None:
        result = describe("STORE_FAST_LOAD_FAST", 0, ("x", "y"), "")
        assert "store" in result.lower() and "load" in result.lower()

    def test_store_fast_store_fast(self) -> None:
        result = describe("STORE_FAST_STORE_FAST", 0, ("x", "y"), "x, y")
        assert "two" in result.lower()

    def test_store_fast_store_fast_no_repr(self) -> None:
        result = describe("STORE_FAST_STORE_FAST", 0, ("x", "y"), "")
        assert "two" in result.lower()

    def test_store_name(self) -> None:
        result = describe("STORE_NAME", 0, "x", "x")
        assert "'x'" in result

    def test_store_name_no_repr(self) -> None:
        result = describe("STORE_NAME", 0, "x", "")
        assert "name" in result.lower()

    def test_store_global(self) -> None:
        result = describe("STORE_GLOBAL", 0, "x", "x")
        assert "'x'" in result

    def test_store_global_no_repr(self) -> None:
        result = describe("STORE_GLOBAL", 0, "x", "")
        assert "global" in result.lower()

    def test_store_attr(self) -> None:
        result = describe("STORE_ATTR", 0, "x", "x")
        assert "'x'" in result

    def test_store_attr_no_repr(self) -> None:
        result = describe("STORE_ATTR", 0, "x", "")
        assert "attribute" in result.lower()

    def test_store_deref(self) -> None:
        result = describe("STORE_DEREF", 0, "x", "x")
        assert "closure" in result.lower()

    def test_store_deref_no_repr(self) -> None:
        result = describe("STORE_DEREF", 0, "x", "")
        assert "closure" in result.lower()

    def test_store_subscr(self) -> None:
        assert "subscript" in describe("STORE_SUBSCR", None, None, "").lower()

    def test_store_slice(self) -> None:
        assert "slice" in describe("STORE_SLICE", None, None, "").lower()

    def test_store_attr_specialized(self) -> None:
        result = describe("STORE_ATTR_INSTANCE_VALUE", 0, "x", "x")
        assert "instance value" in result.lower()

    def test_store_attr_specialized_no_repr(self) -> None:
        result = describe("STORE_ATTR_SLOT", 0, "x", "")
        assert "slot" in result.lower()

    def test_store_subscr_specialized(self) -> None:
        result = describe("STORE_SUBSCR_DICT", 0, None, "")
        assert "dict" in result.lower()


class TestDescribeDeleteOps:
    def test_delete_fast(self) -> None:
        result = describe("DELETE_FAST", 0, "x", "x")
        assert "'x'" in result

    def test_delete_fast_no_repr(self) -> None:
        result = describe("DELETE_FAST", 0, "x", "")
        assert "local variable" in result.lower()

    def test_delete_name(self) -> None:
        result = describe("DELETE_NAME", 0, "x", "x")
        assert "'x'" in result

    def test_delete_name_no_repr(self) -> None:
        result = describe("DELETE_NAME", 0, "x", "")
        assert "name" in result.lower()

    def test_delete_global(self) -> None:
        result = describe("DELETE_GLOBAL", 0, "x", "x")
        assert "'x'" in result

    def test_delete_global_no_repr(self) -> None:
        result = describe("DELETE_GLOBAL", 0, "x", "")
        assert "global" in result.lower()

    def test_delete_attr(self) -> None:
        result = describe("DELETE_ATTR", 0, "x", "x")
        assert "'x'" in result

    def test_delete_attr_no_repr(self) -> None:
        result = describe("DELETE_ATTR", 0, "x", "")
        assert "attribute" in result.lower()

    def test_delete_deref(self) -> None:
        result = describe("DELETE_DEREF", 0, "x", "x")
        assert "closure" in result.lower()

    def test_delete_deref_no_repr(self) -> None:
        result = describe("DELETE_DEREF", 0, "x", "")
        assert "closure" in result.lower()

    def test_delete_subscr(self) -> None:
        assert "del" in describe("DELETE_SUBSCR", None, None, "").lower()


class TestDescribeUnaryOps:
    def test_negative(self) -> None:
        assert "-a" in describe("UNARY_NEGATIVE", None, None, "")

    def test_not(self) -> None:
        assert "not" in describe("UNARY_NOT", None, None, "").lower()

    def test_invert(self) -> None:
        assert "~a" in describe("UNARY_INVERT", None, None, "")

    def test_to_bool(self) -> None:
        assert "bool" in describe("TO_BOOL", None, None, "").lower()

    def test_to_bool_specialized(self) -> None:
        result = describe("TO_BOOL_INT", None, None, "")
        assert "int" in result.lower()
        assert "bool" in result.lower()


class TestDescribeBinaryOps:
    def test_add(self) -> None:
        result = describe("BINARY_OP", 0, None, "+")
        assert "add" in result.lower()

    def test_subtract(self) -> None:
        result = describe("BINARY_OP", 10, None, "-")
        assert "subtract" in result.lower()

    def test_multiply(self) -> None:
        result = describe("BINARY_OP", 5, None, "*")
        assert "multiply" in result.lower()

    def test_inplace_add(self) -> None:
        result = describe("BINARY_OP", 13, None, "+=")
        assert "inplace" in result.lower()

    def test_no_argrepr(self) -> None:
        result = describe("BINARY_OP", 0, None, "")
        assert "binary" in result.lower()

    def test_binary_subscr(self) -> None:
        assert "subscript" in describe("BINARY_SUBSCR", None, None, "").lower()

    def test_binary_slice(self) -> None:
        assert "slice" in describe("BINARY_SLICE", None, None, "").lower()

    def test_binary_op_specialized(self) -> None:
        result = describe("BINARY_OP_ADD_INT", 0, None, "")
        assert "add int" in result.lower()

    def test_compare_op(self) -> None:
        result = describe("COMPARE_OP", 2, "==", "==")
        assert "equal" in result.lower()

    def test_compare_op_no_repr(self) -> None:
        result = describe("COMPARE_OP", 2, None, "")
        assert "compare" in result.lower()

    def test_compare_op_specialized(self) -> None:
        result = describe("COMPARE_OP_INT", 0, None, "")
        assert "int" in result.lower()

    def test_is_op_true(self) -> None:
        result = describe("IS_OP", 0, 0, "")
        assert "a is b" in result

    def test_is_op_false(self) -> None:
        result = describe("IS_OP", 1, 1, "")
        assert "is not" in result

    def test_contains_op_in(self) -> None:
        result = describe("CONTAINS_OP", 0, 0, "")
        assert "a in b" in result

    def test_contains_op_not_in(self) -> None:
        result = describe("CONTAINS_OP", 1, 1, "")
        assert "not in" in result

    def test_contains_op_specialized(self) -> None:
        result = describe("CONTAINS_OP_DICT", 0, None, "")
        assert "dict" in result.lower()


class TestDescribeBuildOps:
    def test_build_tuple(self) -> None:
        result = describe("BUILD_TUPLE", 3, 3, "")
        assert "3" in result

    def test_build_tuple_no_arg(self) -> None:
        result = describe("BUILD_TUPLE", None, None, "")
        assert "tuple" in result.lower()

    def test_build_list(self) -> None:
        result = describe("BUILD_LIST", 2, 2, "")
        assert "list" in result.lower()

    def test_build_list_no_arg(self) -> None:
        result = describe("BUILD_LIST", None, None, "")
        assert "list" in result.lower()

    def test_build_set(self) -> None:
        result = describe("BUILD_SET", 2, 2, "")
        assert "set" in result.lower()

    def test_build_set_no_arg(self) -> None:
        result = describe("BUILD_SET", None, None, "")
        assert "set" in result.lower()

    def test_build_map(self) -> None:
        result = describe("BUILD_MAP", 2, 2, "")
        assert "dict" in result.lower()

    def test_build_map_no_arg(self) -> None:
        result = describe("BUILD_MAP", None, None, "")
        assert "dict" in result.lower()

    def test_build_string(self) -> None:
        result = describe("BUILD_STRING", 3, 3, "")
        assert "3" in result

    def test_build_string_no_arg(self) -> None:
        result = describe("BUILD_STRING", None, None, "")
        assert "string" in result.lower()

    def test_build_slice_2(self) -> None:
        result = describe("BUILD_SLICE", 2, 2, "")
        assert "start:stop" in result

    def test_build_slice_3(self) -> None:
        result = describe("BUILD_SLICE", 3, 3, "")
        assert "step" in result

    def test_build_slice_other(self) -> None:
        result = describe("BUILD_SLICE", 1, 1, "")
        assert "slice" in result.lower()

    def test_build_const_key_map(self) -> None:
        result = describe("BUILD_CONST_KEY_MAP", 2, 2, "")
        assert "constant keys" in result.lower()

    def test_build_const_key_map_no_arg(self) -> None:
        result = describe("BUILD_CONST_KEY_MAP", None, None, "")
        assert "constant keys" in result.lower()

    def test_build_interpolation(self) -> None:
        result = describe("BUILD_INTERPOLATION", None, None, "")
        assert "interpolation" in result.lower()

    def test_build_template(self) -> None:
        result = describe("BUILD_TEMPLATE", None, None, "")
        assert "template" in result.lower()


class TestDescribeCollectionMutationOps:
    def test_list_append(self) -> None:
        result = describe("LIST_APPEND", 1, 1, "")
        assert "append" in result.lower()

    def test_list_append_no_arg(self) -> None:
        result = describe("LIST_APPEND", None, None, "")
        assert "append" in result.lower()

    def test_list_extend(self) -> None:
        result = describe("LIST_EXTEND", 1, 1, "")
        assert "extend" in result.lower()

    def test_list_extend_no_arg(self) -> None:
        result = describe("LIST_EXTEND", None, None, "")
        assert "extend" in result.lower()

    def test_set_add(self) -> None:
        result = describe("SET_ADD", 1, 1, "")
        assert "add" in result.lower()

    def test_set_add_no_arg(self) -> None:
        result = describe("SET_ADD", None, None, "")
        assert "add" in result.lower()

    def test_set_update(self) -> None:
        result = describe("SET_UPDATE", 1, 1, "")
        assert "update" in result.lower()

    def test_set_update_no_arg(self) -> None:
        result = describe("SET_UPDATE", None, None, "")
        assert "update" in result.lower()

    def test_map_add(self) -> None:
        assert "dict" in describe("MAP_ADD", None, None, "").lower()

    def test_dict_merge(self) -> None:
        assert "merge" in describe("DICT_MERGE", None, None, "").lower()

    def test_dict_update(self) -> None:
        assert "update" in describe("DICT_UPDATE", None, None, "").lower()


class TestDescribeUnpackOps:
    def test_unpack_sequence(self) -> None:
        result = describe("UNPACK_SEQUENCE", 3, 3, "")
        assert "3" in result

    def test_unpack_sequence_no_arg(self) -> None:
        result = describe("UNPACK_SEQUENCE", None, None, "")
        assert "unpack" in result.lower()

    def test_unpack_ex(self) -> None:
        assert "starred" in describe("UNPACK_EX", None, None, "").lower()

    def test_unpack_sequence_specialized(self) -> None:
        result = describe("UNPACK_SEQUENCE_TUPLE", 0, None, "")
        assert "tuple" in result.lower()


class TestDescribeCallOps:
    def test_call(self) -> None:
        result = describe("CALL", 2, 2, "")
        assert "2 arguments" in result

    def test_call_one(self) -> None:
        result = describe("CALL", 1, 1, "")
        assert "1 argument" in result
        assert "arguments" not in result

    def test_call_no_arg(self) -> None:
        result = describe("CALL", None, None, "")
        assert "function" in result.lower()

    def test_call_kw(self) -> None:
        result = describe("CALL_KW", 3, 3, "")
        assert "keyword" in result.lower()

    def test_call_kw_no_arg(self) -> None:
        result = describe("CALL_KW", None, None, "")
        assert "keyword" in result.lower()

    def test_call_function_ex(self) -> None:
        assert "*args" in describe("CALL_FUNCTION_EX", None, None, "")

    def test_kw_names(self) -> None:
        result = describe("KW_NAMES", 0, ("a", "b"), "('a', 'b')")
        assert "keyword" in result.lower()

    def test_kw_names_no_repr(self) -> None:
        result = describe("KW_NAMES", 0, None, "")
        assert "keyword" in result.lower()

    def test_make_function(self) -> None:
        assert "function" in describe("MAKE_FUNCTION", None, None, "").lower()

    def test_set_function_attribute(self) -> None:
        result = describe("SET_FUNCTION_ATTRIBUTE", 0, None, "defaults")
        assert "defaults" in result

    def test_set_function_attribute_no_repr(self) -> None:
        result = describe("SET_FUNCTION_ATTRIBUTE", 0, None, "")
        assert "function attribute" in result.lower()

    def test_make_cell(self) -> None:
        result = describe("MAKE_CELL", 0, "x", "x")
        assert "cell" in result.lower()

    def test_make_cell_no_repr(self) -> None:
        result = describe("MAKE_CELL", 0, "x", "")
        assert "cell" in result.lower()

    def test_copy_free_vars(self) -> None:
        result = describe("COPY_FREE_VARS", 2, 2, "")
        assert "2" in result

    def test_copy_free_vars_no_arg(self) -> None:
        result = describe("COPY_FREE_VARS", None, None, "")
        assert "free variables" in result.lower()

    def test_return_value(self) -> None:
        assert "return" in describe("RETURN_VALUE", None, None, "").lower()

    def test_return_const(self) -> None:
        result = describe("RETURN_CONST", 0, None, "None")
        assert "None" in result

    def test_return_const_no_repr(self) -> None:
        result = describe("RETURN_CONST", 0, None, "")
        assert "constant" in result.lower()

    def test_return_generator(self) -> None:
        assert "generator" in describe("RETURN_GENERATOR", None, None, "").lower()

    def test_exit_init_check(self) -> None:
        result = describe("EXIT_INIT_CHECK", None, None, "")
        assert "__init__" in result

    def test_call_intrinsic_1(self) -> None:
        result = describe("CALL_INTRINSIC_1", 1, None, "INTRINSIC_PRINT")
        assert "INTRINSIC_PRINT" in result

    def test_call_intrinsic_1_no_repr(self) -> None:
        result = describe("CALL_INTRINSIC_1", 1, None, "")
        assert "intrinsic" in result.lower()

    def test_call_intrinsic_2(self) -> None:
        result = describe("CALL_INTRINSIC_2", 1, None, "INTRINSIC_PREP_RERAISE_STAR")
        assert "INTRINSIC_PREP_RERAISE_STAR" in result

    def test_call_intrinsic_2_no_repr(self) -> None:
        result = describe("CALL_INTRINSIC_2", 1, None, "")
        assert "intrinsic" in result.lower()

    def test_call_specialized(self) -> None:
        result = describe("CALL_BUILTIN_FAST", 0, None, "")
        assert "builtin fast" in result.lower()

    def test_call_kw_specialized(self) -> None:
        result = describe("CALL_KW_PY", 0, None, "")
        assert "keyword" in result.lower()


class TestDescribeJumpOps:
    def test_jump_forward(self) -> None:
        result = describe("JUMP_FORWARD", 5, 12, "to 12")
        assert "to 12" in result

    def test_jump_forward_no_repr(self) -> None:
        result = describe("JUMP_FORWARD", 5, 12, "")
        assert "forward" in result.lower()

    def test_jump_backward(self) -> None:
        result = describe("JUMP_BACKWARD", 5, 2, "to 2")
        assert "to 2" in result

    def test_jump_backward_no_repr(self) -> None:
        result = describe("JUMP_BACKWARD", 5, 2, "")
        assert "backward" in result.lower()

    def test_jump_backward_jit(self) -> None:
        result = describe("JUMP_BACKWARD_JIT", 5, 2, "to 2")
        assert "backward" in result.lower()

    def test_jump_backward_no_jit(self) -> None:
        result = describe("JUMP_BACKWARD_NO_JIT", 5, 2, "to 2")
        assert "backward" in result.lower()

    def test_jump_backward_no_interrupt(self) -> None:
        result = describe("JUMP_BACKWARD_NO_INTERRUPT", 5, 2, "to 2")
        assert "no interrupt" in result.lower()

    def test_jump_backward_no_interrupt_no_repr(self) -> None:
        result = describe("JUMP_BACKWARD_NO_INTERRUPT", 5, 2, "")
        assert "interrupt" in result.lower()

    def test_jump(self) -> None:
        result = describe("JUMP", 5, 10, "to 10")
        assert "to 10" in result

    def test_jump_no_repr(self) -> None:
        result = describe("JUMP", 5, 10, "")
        assert "jump" in result.lower()

    def test_jump_no_interrupt(self) -> None:
        result = describe("JUMP_NO_INTERRUPT", 5, 10, "to 10")
        assert "no interrupt" in result.lower()

    def test_jump_no_interrupt_no_repr(self) -> None:
        result = describe("JUMP_NO_INTERRUPT", 5, 10, "")
        assert "interrupt" in result.lower()

    def test_pop_jump_if_true(self) -> None:
        result = describe("POP_JUMP_IF_TRUE", 5, 10, "to 10")
        assert "true" in result.lower()

    def test_pop_jump_if_true_no_repr(self) -> None:
        result = describe("POP_JUMP_IF_TRUE", 5, 10, "")
        assert "true" in result.lower()

    def test_pop_jump_if_false(self) -> None:
        result = describe("POP_JUMP_IF_FALSE", 5, 10, "to 10")
        assert "false" in result.lower()

    def test_pop_jump_if_false_no_repr(self) -> None:
        result = describe("POP_JUMP_IF_FALSE", 5, 10, "")
        assert "false" in result.lower()

    def test_pop_jump_if_none(self) -> None:
        result = describe("POP_JUMP_IF_NONE", 5, 10, "to 10")
        assert "none" in result.lower()

    def test_pop_jump_if_none_no_repr(self) -> None:
        result = describe("POP_JUMP_IF_NONE", 5, 10, "")
        assert "none" in result.lower()

    def test_pop_jump_if_not_none(self) -> None:
        result = describe("POP_JUMP_IF_NOT_NONE", 5, 10, "to 10")
        assert "not none" in result.lower()

    def test_pop_jump_if_not_none_no_repr(self) -> None:
        result = describe("POP_JUMP_IF_NOT_NONE", 5, 10, "")
        assert "not none" in result.lower()

    def test_jump_if_true(self) -> None:
        result = describe("JUMP_IF_TRUE", 5, 10, "to 10")
        assert "true" in result.lower()

    def test_jump_if_false(self) -> None:
        result = describe("JUMP_IF_FALSE", 5, 10, "to 10")
        assert "false" in result.lower()


class TestDescribeIterOps:
    def test_get_iter(self) -> None:
        assert "iterator" in describe("GET_ITER", None, None, "").lower()

    def test_get_yield_from_iter(self) -> None:
        assert "yield from" in describe("GET_YIELD_FROM_ITER", None, None, "")

    def test_for_iter(self) -> None:
        result = describe("FOR_ITER", 5, 20, "to 20")
        assert "to 20" in result

    def test_for_iter_no_repr(self) -> None:
        result = describe("FOR_ITER", 5, 20, "")
        assert "iterator" in result.lower()

    def test_for_iter_specialized(self) -> None:
        result = describe("FOR_ITER_LIST", 0, None, "")
        assert "list" in result.lower()

    def test_end_for(self) -> None:
        assert "for loop" in describe("END_FOR", None, None, "").lower()

    def test_pop_iter(self) -> None:
        assert "iterator" in describe("POP_ITER", None, None, "").lower()

    def test_get_len(self) -> None:
        assert "len" in describe("GET_LEN", None, None, "").lower()


class TestDescribeAsyncOps:
    def test_get_awaitable(self) -> None:
        assert "awaitable" in describe("GET_AWAITABLE", None, None, "").lower()

    def test_get_aiter(self) -> None:
        assert "async" in describe("GET_AITER", None, None, "").lower()

    def test_get_anext(self) -> None:
        assert "async" in describe("GET_ANEXT", None, None, "").lower()

    def test_end_async_for(self) -> None:
        assert "async" in describe("END_ASYNC_FOR", None, None, "").lower()

    def test_send(self) -> None:
        result = describe("SEND", 5, 10, "to 10")
        assert "generator" in result.lower()

    def test_send_no_repr(self) -> None:
        result = describe("SEND", 5, 10, "")
        assert "generator" in result.lower()

    def test_send_gen(self) -> None:
        result = describe("SEND_GEN", 0, None, "")
        assert "generator" in result.lower()

    def test_end_send(self) -> None:
        assert "generator" in describe("END_SEND", None, None, "").lower()

    def test_yield_value(self) -> None:
        assert "yield" in describe("YIELD_VALUE", None, None, "").lower()


class TestDescribeExceptionOps:
    def test_raise_0(self) -> None:
        result = describe("RAISE_VARARGS", 0, 0, "")
        assert "re-raise" in result.lower()

    def test_raise_1(self) -> None:
        result = describe("RAISE_VARARGS", 1, 1, "")
        assert "raise" in result.lower()

    def test_raise_2(self) -> None:
        result = describe("RAISE_VARARGS", 2, 2, "")
        assert "cause" in result.lower()

    def test_raise_other(self) -> None:
        result = describe("RAISE_VARARGS", 3, 3, "")
        assert "raise" in result.lower()

    def test_push_exc_info(self) -> None:
        assert "exception" in describe("PUSH_EXC_INFO", None, None, "").lower()

    def test_pop_except(self) -> None:
        assert "exception" in describe("POP_EXCEPT", None, None, "").lower()

    def test_pop_block(self) -> None:
        assert "block" in describe("POP_BLOCK", None, None, "").lower()

    def test_check_exc_match(self) -> None:
        assert "exception" in describe("CHECK_EXC_MATCH", None, None, "").lower()

    def test_check_eg_match(self) -> None:
        assert "exception group" in describe("CHECK_EG_MATCH", None, None, "").lower()

    def test_reraise(self) -> None:
        assert "re-raise" in describe("RERAISE", None, None, "").lower()

    def test_cleanup_throw(self) -> None:
        assert "throw" in describe("CLEANUP_THROW", None, None, "").lower()

    def test_setup_finally(self) -> None:
        result = describe("SETUP_FINALLY", 5, 10, "to 10")
        assert "finally" in result.lower()

    def test_setup_finally_no_repr(self) -> None:
        result = describe("SETUP_FINALLY", 5, 10, "")
        assert "finally" in result.lower()

    def test_setup_cleanup(self) -> None:
        result = describe("SETUP_CLEANUP", 5, 10, "to 10")
        assert "cleanup" in result.lower()

    def test_setup_cleanup_no_repr(self) -> None:
        result = describe("SETUP_CLEANUP", 5, 10, "")
        assert "cleanup" in result.lower()

    def test_setup_with(self) -> None:
        result = describe("SETUP_WITH", 5, 10, "to 10")
        assert "with" in result.lower()

    def test_setup_with_no_repr(self) -> None:
        result = describe("SETUP_WITH", 5, 10, "")
        assert "with" in result.lower()


class TestDescribeWithOps:
    def test_before_with(self) -> None:
        assert "__enter__" in describe("BEFORE_WITH", None, None, "")

    def test_before_async_with(self) -> None:
        assert "__aenter__" in describe("BEFORE_ASYNC_WITH", None, None, "")

    def test_with_except_start(self) -> None:
        assert "__exit__" in describe("WITH_EXCEPT_START", None, None, "")


class TestDescribeImportOps:
    def test_import_name(self) -> None:
        result = describe("IMPORT_NAME", 0, "os", "os")
        assert "'os'" in result

    def test_import_name_no_repr(self) -> None:
        result = describe("IMPORT_NAME", 0, "os", "")
        assert "import" in result.lower()

    def test_import_from(self) -> None:
        result = describe("IMPORT_FROM", 0, "path", "path")
        assert "'path'" in result

    def test_import_from_no_repr(self) -> None:
        result = describe("IMPORT_FROM", 0, "path", "")
        assert "import" in result.lower()


class TestDescribeMatchOps:
    def test_match_mapping(self) -> None:
        assert "mapping" in describe("MATCH_MAPPING", None, None, "").lower()

    def test_match_sequence(self) -> None:
        assert "sequence" in describe("MATCH_SEQUENCE", None, None, "").lower()

    def test_match_keys(self) -> None:
        assert "keys" in describe("MATCH_KEYS", None, None, "").lower()

    def test_match_class(self) -> None:
        result = describe("MATCH_CLASS", 2, 2, "")
        assert "2" in result

    def test_match_class_one(self) -> None:
        result = describe("MATCH_CLASS", 1, 1, "")
        assert "1 positional attribute" in result
        assert "attributes" not in result

    def test_match_class_no_arg(self) -> None:
        result = describe("MATCH_CLASS", None, None, "")
        assert "class pattern" in result.lower()


class TestDescribeFormatOps:
    def test_format_value_basic(self) -> None:
        result = describe("FORMAT_VALUE", 0, (None, False), "")
        assert "f-string" in result

    def test_format_value_with_converter(self) -> None:
        result = describe("FORMAT_VALUE", 1, (str, False), "str")
        assert "str" in result

    def test_format_value_with_format(self) -> None:
        result = describe("FORMAT_VALUE", 4, (None, True), "with format")
        assert "format" in result.lower()

    def test_format_value_string_argrepr(self) -> None:
        result = describe("FORMAT_VALUE", 0, "something", "something")
        assert "something" in result

    def test_format_value_no_argrepr(self) -> None:
        result = describe("FORMAT_VALUE", 0, "something", "")
        assert "f-string" in result

    def test_format_simple(self) -> None:
        assert "format" in describe("FORMAT_SIMPLE", None, None, "").lower()

    def test_format_with_spec(self) -> None:
        assert "format" in describe("FORMAT_WITH_SPEC", None, None, "").lower()

    def test_convert_value(self) -> None:
        result = describe("CONVERT_VALUE", 0, None, "str")
        assert "str" in result

    def test_convert_value_no_repr(self) -> None:
        result = describe("CONVERT_VALUE", 0, None, "")
        assert "convert" in result.lower()


class TestDescribeAnnotationOps:
    def test_setup_annotations(self) -> None:
        assert "__annotations__" in describe("SETUP_ANNOTATIONS", None, None, "")

    def test_annotations_placeholder(self) -> None:
        result = describe("ANNOTATIONS_PLACEHOLDER", None, None, "")
        assert "annotation" in result.lower()


class TestDescribeInterpreterOps:
    def test_interpreter_exit(self) -> None:
        assert "exit" in describe("INTERPRETER_EXIT", None, None, "").lower()


class TestDescribeInstrumented:
    def test_instrumented_call(self) -> None:
        result = describe("INSTRUMENTED_CALL", 2, 2, "")
        assert result.startswith("Instrumented:")
        assert "call" in result.lower()

    def test_instrumented_return_value(self) -> None:
        result = describe("INSTRUMENTED_RETURN_VALUE", None, None, "")
        assert result.startswith("Instrumented:")
        assert "return" in result.lower()

    def test_instrumented_instruction(self) -> None:
        result = describe("INSTRUMENTED_INSTRUCTION", None, None, "")
        assert "instrumented" in result.lower()

    def test_instrumented_line(self) -> None:
        result = describe("INSTRUMENTED_LINE", None, None, "")
        assert "instrumented" in result.lower()

    def test_instrumented_for_iter(self) -> None:
        result = describe("INSTRUMENTED_FOR_ITER", 5, 20, "to 20")
        assert "instrumented" in result.lower()
        assert "iterator" in result.lower()

    def test_instrumented_return_const(self) -> None:
        result = describe("INSTRUMENTED_RETURN_CONST", 0, None, "None")
        assert "instrumented" in result.lower()
        assert "None" in result

    def test_instrumented_not_taken(self) -> None:
        result = describe("INSTRUMENTED_NOT_TAKEN", None, None, "")
        assert "instrumented" in result.lower()

    def test_instrumented_pop_iter(self) -> None:
        result = describe("INSTRUMENTED_POP_ITER", None, None, "")
        assert "instrumented" in result.lower()

    def test_instrumented_end_async_for(self) -> None:
        result = describe("INSTRUMENTED_END_ASYNC_FOR", None, None, "")
        assert "instrumented" in result.lower()

    def test_instrumented_call_kw(self) -> None:
        result = describe("INSTRUMENTED_CALL_KW", 3, 3, "")
        assert "instrumented" in result.lower()

    def test_instrumented_unknown_base(self) -> None:
        # An INSTRUMENTED_ variant not in the map should still give something
        result = _describe_instrumented("INSTRUMENTED_SOMETHING_NEW", None, None, "")
        assert "instrumented" in result.lower()


class TestDescribeUnknown:
    def test_unknown(self) -> None:
        assert describe("TOTALLY_UNKNOWN_OP", None, None, "") == "Unknown operation"
