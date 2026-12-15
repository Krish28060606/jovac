import unittest
import importlib.util
from backend.parsers.parser_factory import ParserFactory
from backend.parsers.treesitter_parser import binding_names, declared_variables

GRAMMARS = all(importlib.util.find_spec(m) for m in ("tree_sitter","tree_sitter_java","tree_sitter_c","tree_sitter_cpp","tree_sitter_javascript"))

class TestVariableCounts(unittest.TestCase):
    def names(self, language, code):
        result = ParserFactory.get_parser(language).parse(code)
        self.assertTrue(result["success"], result.get("parse_error"))
        return [v["name"] for v in result["variables"]]
    def test_python_unpacking_and_reassignment(self):
        self.assertEqual(self.names("python","a,b = 1,2\na = 3"), ["a","b"])
    def test_python_scope(self):
        self.assertEqual(self.names("python","x=1\ndef f():\n    x=2\n    x=3"), ["x","x"])
    @unittest.skipUnless(GRAMMARS,"Tree-sitter unavailable")
    def test_cpp_user_sample(self):
        self.assertEqual(self.names("cpp","#include <iostream>\nusing namespace std;\nint main() {\n int a, b;\n cin >> a >> b;\n cout << a+b << endl;\n return 0;\n}"), ["a","b"])
    @unittest.skipUnless(GRAMMARS,"Tree-sitter unavailable")
    def test_c_and_cpp_declarators(self):
        for lang in ("c","cpp"):
            with self.subTest(language=lang):
                self.assertEqual(self.names(lang,"int main(){int a=10,b=20; int arr[5]; int *ptr; a=3; return 0;}"), ["a","b","arr","ptr"])
    @unittest.skipUnless(GRAMMARS,"Tree-sitter unavailable")
    def test_java(self):
        self.assertEqual(self.names("java","class Main { void f(){ int a,b; a=1; int c=2; } }"), ["a","b","c"])
    @unittest.skipUnless(GRAMMARS,"Tree-sitter unavailable")
    def test_javascript(self):
        self.assertEqual(self.names("javascript","let a,b; a=1; const [c,d]=[2,3];"), ["a","b","c","d"])

class FakePoint:
    row = 4
class FakeNode:
    def __init__(self, kind, text="", children=(), fields=(), offset=0):
        self.type = kind
        self.text = text.encode()
        self.children = list(children)
        self.named_children = self.children
        self.fields = list(fields)
        self.start_byte = offset
        self.end_byte = offset + len(text)
        self.start_point = FakePoint()
    def field_name_for_child(self, i):
        return self.fields[i]
    def child_by_field_name(self, name):
        return next((c for c,f in zip(self.children,self.fields) if f == name), None)

class TestDeclaratorExtraction(unittest.TestCase):
    def test_multiple_uninitialized_identifiers(self):
        a=FakeNode("identifier","a",offset=10)
        b=FakeNode("identifier","b",offset=13)
        node=FakeNode("declaration",children=[a,b],fields=["declarator","declarator"])
        self.assertEqual([v["name"] for v in declared_variables(node,"cpp")],["a","b"])
    def test_initializer_is_not_a_declaration(self):
        a=FakeNode("identifier","a",offset=10)
        other=FakeNode("identifier","other",offset=15)
        init=FakeNode("init_declarator",children=[a,other],fields=["declarator","value"])
        node=FakeNode("declaration",children=[init],fields=["declarator"])
        self.assertEqual([v["name"] for v in declared_variables(node,"c")],["a"])
