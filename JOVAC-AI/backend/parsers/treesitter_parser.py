"""Grammar-backed parsing. No regex fallback or execution of source."""
from functools import lru_cache
import importlib

MODULES = {"java":"tree_sitter_java", "c":"tree_sitter_c", "cpp":"tree_sitter_cpp", "javascript":"tree_sitter_javascript"}
@lru_cache(maxsize=4)
def grammar(language):
    from tree_sitter import Language
    return Language(importlib.import_module(MODULES[language]).language())

def tree_for(code, language):
    from tree_sitter import Parser
    return Parser(grammar(language)).parse(code.encode("utf-8"))

def walk(root):
    stack = [root]
    while stack:
        n = stack.pop()
        yield n
        stack.extend(reversed(n.children))

def text(n):
    return n.text.decode("utf-8") if n is not None else ""

def validate_tree(code, language):
    tree = tree_for(code, language)
    if tree.root_node.has_error:
        bad = next((n for n in walk(tree.root_node) if n.is_error or n.is_missing), tree.root_node)
        raise ValueError(f"{language}: syntax error at line {bad.start_point.row + 1}, column {bad.start_point.column + 1}")
    return tree

def binding_names(node):
    """Extract only declared identifiers, not initializer expressions or array sizes."""
    if node is None:
        return []
    t = node.type
    if t in ("identifier", "field_identifier", "shorthand_property_identifier_pattern"):
        return [node]
    if t in ("init_declarator", "pointer_declarator", "reference_declarator",
             "array_declarator", "parenthesized_declarator", "attributed_declarator",
             "variable_declarator"):
        inner = node.child_by_field_name("declarator") or node.child_by_field_name("name")
        if inner is not None:
            return binding_names(inner)
        if t in ("reference_declarator", "parenthesized_declarator"):
            return [v for child in node.named_children for v in binding_names(child)]
        return []
    if t in ("array_pattern", "object_pattern", "rest_pattern", "structured_binding_declarator"):
        return [v for child in node.named_children for v in binding_names(child)]
    if t in ("assignment_pattern", "object_assignment_pattern"):
        return binding_names(node.child_by_field_name("left"))
    if t == "pair_pattern":
        return binding_names(node.child_by_field_name("value"))
    # Function declarations are not variables. Pointer-to-function declarations
    # are a separate advanced declarator case, not inferred from arbitrary names.
    return []

def declared_variables(root, language):
    variables = []
    seen = set()
    for node in walk(root):
        candidates = []
        if language in ("c", "cpp") and node.type in ("declaration", "field_declaration"):
            # The field occurs once per comma-separated declarator.
            for i, child in enumerate(node.children):
                if node.field_name_for_child(i) == "declarator":
                    candidates.extend(binding_names(child))
        elif language in ("java", "javascript") and node.type == "variable_declarator":
            candidates = binding_names(node.child_by_field_name("name"))
        elif language == "java" and node.type == "enhanced_for_statement":
            candidates = binding_names(node.child_by_field_name("name"))
        elif language == "javascript" and node.type == "for_in_statement" and node.child_by_field_name("kind") is not None:
            candidates = binding_names(node.child_by_field_name("left"))
        for name in candidates:
            key = (name.start_byte, name.end_byte)
            if key not in seen:
                seen.add(key)
                variables.append({"name":text(name), "line_number":name.start_point.row+1})
    return variables

class GenericLanguageParser:
    def __init__(self, language):
        self.language = language

    def parse(self, source_code):
        try:
            tree = validate_tree(source_code, self.language)
        except (ValueError, ImportError) as e:
            return {"success":False,"parse_error":str(e)}
        result = {k:[] for k in ("functions","classes","variables","loops","conditions","returns","imports")}
        result["success"] = True
        result["variables"] = declared_variables(tree.root_node, self.language)
        for n in walk(tree.root_node):
            t = n.type
            line = n.start_point.row + 1
            name = text(n.child_by_field_name("name") or n.child_by_field_name("declarator"))
            base = {"line_number":line}
            if t in ("method_declaration","constructor_declaration","function_definition","function_declaration","function_expression","arrow_function","method_definition"):
                result["functions"].append(dict(base,name=name or "(anonymous)",params=[],returns=[]))
            elif t in ("class_declaration","class_definition","class_specifier","struct_specifier","interface_declaration"):
                result["classes"].append(dict(base,name=name))
            elif t in ("for_statement","enhanced_for_statement","for_in_statement","while_statement","do_statement"):
                result["loops"].append(dict(base,type=t,iter_or_test=text(n.child_by_field_name("condition")),nesting_level=0))
            elif t in ("if_statement","switch_statement","switch_expression","conditional_expression","ternary_expression"):
                result["conditions"].append(dict(base,condition=text(n.child_by_field_name("condition"))))
            elif t == "return_statement":
                result["returns"].append(dict(base,value=text(n)))
            elif t in ("import_declaration","import_statement","preproc_include"):
                result["imports"].append(dict(base,name=text(n)))
        return result

def token_signature(code, language):
    root = validate_tree(code, language).root_node
    signature = []
    stack = [(root, False)]
    while stack:
        n, closing = stack.pop()
        if "comment" in n.type:
            continue
        if closing:
            signature.append(("end", n.type))
        elif n.child_count == 0:
            signature.append((n.type, text(n)))
        else:
            signature.append(("start", n.type))
            stack.append((n, True))
            stack.extend((c, False) for c in reversed(n.children))
    return signature
