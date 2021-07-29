import re
from ast import parse, Expression, Str, Bytes, Num, Tuple, List, Set, Dict
from ast import NameConstant, UnaryOp, UAdd, USub, BinOp, Add, Sub
# from astunparse import unparse

# DOC : This function is a copy of ast.literal_eval with a customization that allows set of sets in the data
def bp_eval(data):
    if isinstance(data, str):
        data = parse(data, mode='eval')
    if isinstance(data, Expression):
        data = data.body
    def _convert(node):
        # print("---------------------------------------")
        # print(unparse(node))
        if isinstance(node, (Str, Bytes)):
            return node.s
        if isinstance(node, Num):
            return node.n
        elif isinstance(node, Tuple):
            return tuple(map(_convert, node.elts))
        elif isinstance(node, List):
            return list(map(_convert, node.elts))
        elif isinstance(node, Set):
            return list(map(_convert, node.elts)) # custom
        elif isinstance(node, Dict):
            return dict((_convert(k), _convert(v)) for k,v in zip(node.keys, node.values))
        elif isinstance(node, NameConstant):
            return node.value
        elif isinstance(node, UnaryOp) and isinstance(node.op, (UAdd, USub)) and isinstance(node.operand, (Num, UnaryOp, BinOp)):
            operand = _convert(node.operand)
            if isinstance(node.op, UAdd):
                return + operand
            else:
                return - operand
        elif isinstance(node, BinOp) and isinstance(node.op, (Add, Sub)) and isinstance(node.right, (Num, UnaryOp, BinOp)) and isinstance(node.left, (Num, UnaryOp, BinOp)):
            left = _convert(node.left)
            right = _convert(node.right)
            if isinstance(node.op, Add):
                return left + right
            else:
                return left - right
        raise ValueError('malformed node or string: ' + repr(node))
    return _convert(data)


# DOC : This function transforms a blueprint into a python dictionnary
def format_bp(content):
    content = re.sub(r"(--|#).*", "", content)                              # remove commented lines
    content = re.sub(r"<LOC[^>]+>", "", content)                            # remove LOC balises
    content = re.sub(r"[A-Za-z_-]+[ ]*{" , r"{", content)                   # remove 'UnitBlueprint', 'Sound', that break the dict format
    content = re.sub(r"([A-Za-z0-9_-]+)[ ]*=" , r"'\1':", content)          # quote keys and colon separator => "Damage = 100" becomes "'Damage': 100"
    content = content.replace("true", "True").replace("false", "False")     # capital letter for python
    return content
