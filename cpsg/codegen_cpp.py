from functools import partial

from cpsg import ast


class CodegenError(Exception):
    """The AST contains a construct that the C++ backend cannot emit yet."""


def cpp_type(type_ref: ast.TypeRef) -> str:
    names = {
        "void": "void",
        "int": "int_t",
        "bool": "bool",
        "String": "String",
        "byte": "byte",
        "sbyte": "sbyte",
        "short": "short_t",
        "ushort": "ushort",
        "uint": "uint",
        "long": "long_t",
        "ulong": "ulong",
        "IntPtr": "IntPtr",
        "UIntPtr": "UIntPtr"
    }
    if type_ref.name == "Array" and len(type_ref.arguments) == 1:
        value = f"Array<{cpp_type(type_ref.arguments[0])}>"
    else: 
        try:
            value = names[type_ref.name]
        except KeyError as error:
            raise CodegenError(f"não sei gerar o tipo do runtime {type_ref.name}") from error
    if not type_ref.mutable:
        return f"const {value}"
    return value


def split_program(
    program: ast.Program
) -> tuple[
        list[ast.Function],
        set[str],
        list[ast.Declaration],
        list[ast.Definition]
    ]:
    functions = []
    imports = set()
    declarations = []
    definitions = []

    for item in program.declarations:
        if isinstance(item, ast.Function):
            functions.append(item)
        if isinstance(item, ast.Import):
            imports.add(item.value)
        if isinstance(item, ast.Declaration):
            declarations.append(item)
        if isinstance(item, ast.Definition):
            definitions.append(item)

        # TODO

    return functions, imports, declarations, definitions

class CppGenerator:
    def __init__(self):
        self._literal_names: dict[int, str] = {}
        self._literal_counter = 0

    def generate(self, program: ast.Program) -> str:
        # functions = [item for item in program.declarations if isinstance(item, ast.Function)]
        # imports = {item.value for item in program.declarations if isinstance(item, ast.Import)}
        functions, imports, declarations, definitions = split_program(program)
        
        # if not any(function.name == "Main" for function in functions):
            # raise CodegenError("não encontrei a função Main")

        output = ["#include <cps.hpp>"]
        if "io" in imports:
            output.append("#include <stdlib/cpsio.h>")
            imports.remove("io")
        output.append("")

        output.extend(map(self._declaration, declarations))
        output.extend(map(self._definition, definitions))

        for function in functions:
            output.extend(self._function(function))
            output.append("")
        return "\n".join(output).rstrip() + "\n"

    def _definition(self, definition: ast.Definition) -> str:
        type_name = cpp_type(definition.type)

        if definition.type.mutable:
            if definition.type.name == "String":
                return f"{definition.type.name} {definition.name} = __CPSNewString({self._expression(definition.value)});"
            else:
                return f"{definition.type.name} &{definition.name} = __CPSNew<{type_name}>({self._expression(definition.value)});"
        else:
            return f"{type_name} {definition.name} = {self._expression(definition.value)}"

    def _declaration(self, declaration: ast.Declaration) -> str:
        type_name = cpp_type(declaration.type)

        if declaration.type.mutable:
            if declaration.type.name != "String":
                return  f"{type_name} &{declaration.name};"

        return f"{type_name} {declaration.name};"

    def _function(self, function: ast.Function, identation = 0) -> list[str]:
        self._literal_names = {}
        self._literal_counter = 0
        lines = []
        if function.name == "Main":
            lines.append("extern \"C\"")
        parameters = ", ".join(
            f"{cpp_type(parameter.type)} {parameter.name}" for parameter in function.parameters
        )
        lines += [f"{cpp_type(function.return_type)} {function.name}({parameters})", "{"]
        self._extend_lines_from_body(lines, function.body, identation)
        lines.append("}")
        return lines

    def _extend_lines_from_body(self, lines: list[str], body: list[object], identation = 0):
        for statement in body:
            lines.extend(self._statement(statement, identation + 4))

    def _statement(self, statement: object, identation = 0) -> list[str]:
        base = " " * identation
        if isinstance(statement, ast.Return):
            if statement.value is None:
                return [f"{base}return;"]
            lines = []#self._declare_string_literals(statement.value)
            lines.append(f"{base}return {self._expression(statement.value)};")
            return lines
        if isinstance(statement, ast.ExpressionStatement):
            lines = []#self._declare_string_literals(statement.expression)
            lines.append(f"{base}{self._expression(statement.expression)};")
            return lines
        if isinstance(statement, ast.If):
            lines = []
            lines.append(f"{base}if ({self._expression(statement.expression)})")
            lines.append("%s{" % base)

            self._extend_lines_from_body(lines, statement.body, identation)

            lines.append("%s}" % base)

            for elseif in statement.elseif:
                lines.append(f"{base}else if ({self._expression(elseif.expression)})")
                lines.append("%s{" % base)

                self._extend_lines_from_body(lines, elseif.body, identation)

                lines.append("%s}" % base)

            if statement.else_ is not None:
                lines.append(f"{base}else")
                lines.append("%s{" % base)

                self._extend_lines_from_body(lines, statement.else_.body, identation)

                lines.append("%s}" % base)


            return lines

        if isinstance(statement, ast.Definition):
            lines = []
            type = statement.type
            typename = cpp_type(type)
            # value = f"    {typename} {statement.name} = "
            
            # if typename == "String" and type.mutable:
            #     value += f"__CPSNewString({self._expression(statement.value)});"
            # else:
            #     value += f"{self._expression(statement.value)};"

            if type.mutable:
                value = f"{base}{typename} {statement.name} = "
                if typename == "String":
                    new = "__CPSNewString"
                else:
                    new = f"__CPSNew<{typename}>"
                    value = f"{base}{typename} &{statement.name} = "

                value += f"{new}({self._expression(statement.value)});"
            else:
                value = f"{base}{typename} {statement.name} = {self._expression(statement.value)};"

            lines.append(value)
            return lines
        raise CodegenError(f"comando não suportado: {statement.__class__.__name__}")

    # def _declare_string_literals(self, expression: object) -> list[str]:
    #     lines: list[str] = []
    #     for literal in self._find_string_literals(expression):
    #         key = id(literal)
    #         if key in self._literal_names:
    #             continue
    #         suffix = "" if self._literal_counter == 0 else f"_{self._literal_counter}"
    #         name = f"_random_name{suffix}"
    #         self._literal_counter += 1
    #         self._literal_names[key] = name
    #         value = json.dumps(literal.value, ensure_ascii=False)
    #         lines.append(f"    String {name} = {value};")
    #     return lines

    def _find_string_literals(self, expression: object) -> list[ast.StringLiteral]:
        if isinstance(expression, ast.StringLiteral):
            return [expression]
        if isinstance(expression, ast.Call):
            literals = self._find_string_literals(expression.callee)
            for argument in expression.arguments:
                literals.extend(self._find_string_literals(argument))
            return literals
        if isinstance(expression, ast.MemberAccess):
            return self._find_string_literals(expression.object)
        if isinstance(expression, ast.Binary):
            return self._find_string_literals(expression.left) + self._find_string_literals(expression.right)
        return []

    def _expression(self, expression: object) -> str:
        if isinstance(expression, ast.Number):
            return str(expression.value)
        if isinstance(expression, ast.StringLiteral):
            # try:
            #     return self._literal_names[id(expression)]
            # except KeyError as error:
            #     raise CodegenError("literal String não foi inicializado") from error
            return f"\"{expression.value}\""
        if isinstance(expression, ast.Name):
            return expression.value
        if isinstance(expression, ast.MemberAccess):
            return f"{self._expression(expression.object)}.{expression.member}"
        if isinstance(expression, ast.Call):
            arguments = ", ".join(self._expression(argument) for argument in expression.arguments)
            return f"{self._expression(expression.callee)}({arguments})"
        if isinstance(expression, ast.Binary):
            return f"({self._expression(expression.left)} {expression.operator} {self._expression(expression.right)})"
        raise CodegenError(f"expressão não suportada: {type(expression).__name__}")


def generate_cpp(program: ast.Program) -> str:
    return CppGenerator().generate(program)
