from dataclasses import dataclass
from functools import partial
from typing import Union

from cpsg.types import CpsType, FILE, INT, STRING, VOID, BOOL, array_of, from_ast
from cpsg import ast


class TypeCheckError(Exception):
    """An invalid type or use of a name in a CPS program."""


@dataclass
class TypeSignature:
    mutable: bool
    is_freed: bool
    type: CpsType

@dataclass(frozen=True)
class FunctionSignature:
    parameters: tuple[TypeSignature, ...]
    return_type: TypeSignature

class TypeChecker:
    BUILTINS = {"int", "void", "String", "bool", "byte", "sbyte",
                "short", "ushort", "uint", "long", "ulong"}

    def __init__(self, program: ast.Program):
        self.program = program
        self.imports: set[str] = set()
        self.functions: dict[str, FunctionSignature] = {}
        self.declarations: dict[str, TypeSignature] = {}
        self.globalscope: dict[str, TypeSignature] = {}
        self.scope: dict[str, TypeSignature] = {}

    def check(self) -> ast.Program:
        for declaration in self.program.declarations:
            if isinstance(declaration, ast.If):
                raise TypeCheckError(f"if não é suportado fora de uma função")

        # for declaration in self.program.declarations:
            elif isinstance(declaration, ast.Import):
                if declaration.value != "io":
                    raise TypeCheckError(f"módulo não suportado: {declaration.value}")
                self.imports.add(declaration.value)

        # for declaration in self.program.declarations:
            elif isinstance(declaration, ast.Function):
                self._register_function(declaration)
            elif isinstance(declaration, (ast.Definition, ast.Declaration)):
                self._register_declaration(declaration)

        for declaration in self.program.declarations:
            if isinstance(declaration, ast.Function):
                self._check_function(declaration)
            elif isinstance(declaration, (ast.Definition, ast.Declaration)):
                self.globalscope[declaration.name] = self._resolve_type(declaration.type)

        main = self.functions.get("Main")
        if main is None:
            return self.program
        if main.return_type.type not in (INT,):
            raise TypeCheckError("Main precisa retornar int")
        valid_main_parameters = ((array_of(STRING),))
        main_parameters = tuple(map(lambda s: s.type, main.parameters))
        if main_parameters != valid_main_parameters:
            raise TypeCheckError("Main aceita apenas Array<String> como parâmetro")
        return self.program

    def _register_function(self, function: ast.Function) -> None:
        if function.name in self.functions:
            raise TypeCheckError(f"função duplicada: {function.name}")
        return_type = self._resolve_type(function.return_type)
        parameters = tuple(self._resolve_type(parameter.type) for parameter in function.parameters)
        self.functions[function.name] = FunctionSignature(parameters, return_type)

    def _register_declaration(self, declaration: Union[ast.Definition, ast.Declaration]):
        if declaration.name in self.declarations:
            raise TypeCheckError(f"declaração duplicada: {declaration.name}")
        signature = self._resolve_type(declaration.type)
        self.declarations[declaration.name] = signature

    def _resolve_type(self, type_ref: ast.TypeRef) -> TypeSignature:
        resolved = from_ast(type_ref)
        if resolved.name == "Array":
            if len(resolved.arguments) != 1:
                raise TypeCheckError("Array precisa receber exatamente um tipo, como Array<String>")
            self._resolve_cps_type(resolved.arguments[0])
            return TypeSignature(type_ref.mutable, False, resolved)
        self._resolve_cps_type(resolved)
        return TypeSignature(type_ref.mutable, False, resolved)

    def _resolve_cps_type(self, type_: CpsType) -> None:
        if type_.name not in self.BUILTINS and not (type_.name == "File" and "io" in self.imports):
            raise TypeCheckError(f"tipo desconhecido: {type_}")
        if type_.arguments:
            raise TypeCheckError(f"tipo não genérico recebeu argumentos: {type_}")

    def _check_block(self, block: list[object], scope: dict[str, TypeSignature], function_name: str) -> list[ast.Return]:
        scope = scope.copy()
        return_statements = []

        for statement in block:
            if isinstance(statement, ast.Return):
                return_statements.append(statement)
            elif isinstance(statement, ast.ExpressionStatement):
                self._expression_type(statement.expression)
            elif isinstance(statement, ast.Definition):
                self.scope[statement.name] = self._expression_type(statement.value, statement.type.mutable)
            elif isinstance(statement, ast.If):
                self._check_block(statement.body, self.scope, function_name)
            else:
                raise TypeCheckError(f"comando não suportado em {function_name}: {type(statement).__name__}")

        return return_statements

    def _check_function(self, function: ast.Function) -> None:
        signature = self.functions[function.name]
        self.scope = {}
        for parameter, parameter_type in zip(function.parameters, signature.parameters):
            if parameter.name in self.scope:
                raise TypeCheckError(f"parâmetro duplicado em {function.name}: {parameter.name}")
            self.scope[parameter.name] = parameter_type

        if function.body is None:
            return

        saw_value_return = False
        for statement in function.body:
            if isinstance(statement, ast.Return):
                actual = VOID if statement.value is None else self._expression_type(statement.value)
                if actual != signature.return_type:
                    raise TypeCheckError(
                        f"{function.name} retorna {actual}, mas declara {signature.return_type}"
                    )
                saw_value_return = True
            elif isinstance(statement, ast.ExpressionStatement):
                self._expression_type(statement.expression)
            elif isinstance(statement, ast.Definition):
                self.scope[statement.name] = self._expression_type(statement.value, statement.type.mutable)
            elif isinstance(statement, ast.If):
                self._check_block(statement.body, self.scope, function.name)
            else:
                raise TypeCheckError(f"comando não suportado em {function.name}: {type(statement).__name__}")

        if signature.return_type != VOID and not saw_value_return:
            raise TypeCheckError(f"a função {function.name} precisa retornar {signature.return_type.type}")

        for name, signature in self.scope.items():
            if signature.mutable and not signature.is_freed:
                raise TypeCheckError(f"{name} was never freed!")

    def _check_free(self, expression: ast.Call, name: ast.Name) -> bool:
        if name.value != "free":
            return False

        if len(expression.arguments) != 1:
            raise TypeCheckError("free espera exatamente um argumento")

        argument = expression.arguments[0]

        if not isinstance(argument, ast.Name):
            raise TypeCheckError("free aceita apenas variáveis")

        signature = self.scope.get(
            argument.value,
            self.globalscope.get(argument.value)
        )

        if signature is None:
            raise TypeCheckError(f"nome não declarado: {argument.value}")

        if not signature.mutable:
            raise TypeCheckError(f"free aceita apenas variáveis mutáveis")

        if signature.is_freed:
            raise TypeCheckError(f"free utilizado duas vezes na mesma variável")

        signature.is_freed = True

        if signature.type.name == "String":
            name.value = "__CPSFreeString"
        else:
            name.value = "__CPSFree"

        return True

    def _expression_type(self, expression: object, is_mutable: bool = False) -> TypeSignature:
        sig = partial(TypeSignature, is_mutable, False)
        if isinstance(expression, ast.Number):
            return sig(INT)
        if isinstance(expression, ast.StringLiteral):
            return sig(STRING)
        if isinstance(expression, ast.Name):
            if expression.value in {"true", "false"}:
                return sig(BOOL)
            if expression.value in self.scope:
                return self.scope[expression.value]
            if expression.value in self.globalscope:
                return self.globalscope[expression.value]
            if expression.value in ("Stdout", "Stderr", "Stdin") and "io" in self.imports:
                return sig(FILE)
            if expression.value in self.functions:
                raise TypeCheckError(f"função {expression.value} precisa ser chamada")
            raise TypeCheckError(f"nome não declarado: {expression.value}")
        if isinstance(expression, ast.MemberAccess):
            receiver_type = self._expression_type(expression.object).type
            if receiver_type == FILE and expression.member in ("Write", "WriteLine"):
                return TypeSignature(False, False, CpsType("FileMethod", (CpsType(expression.member),)))
            raise TypeCheckError(f"membro desconhecido: {receiver_type}.{expression.member}")
        if isinstance(expression, ast.Call):
            argument_types = tuple(self._expression_type(arg) for arg in expression.arguments)
            if isinstance(expression.callee, ast.MemberAccess):
                method_type = self._expression_type(expression.callee)
                method_name = method_type.type.arguments[0].name
                if len(argument_types) != 1:
                    raise TypeCheckError(f"{method_name} espera exatamente um argumento")
                if argument_types[0].type not in (STRING, INT):
                    raise TypeCheckError(f"{method_name} não aceita argumento do tipo {argument_types[0]}")
                return sig(INT)
            if isinstance(expression.callee, ast.Name):
                if self._check_free(expression, expression.callee):
                    return sig(VOID)
                signature = self.functions.get(expression.callee.value)
                if signature is None:
                    raise TypeCheckError(f"função não declarada: {expression.callee.value}")
                if argument_types != signature.parameters:
                    raise TypeCheckError(f"argumentos incompatíveis na chamada de {expression.callee.value}")
                return signature.return_type
            raise TypeCheckError("essa expressão não pode ser chamada")
        if isinstance(expression, ast.Binary):
            left = self._expression_type(expression.left).type
            right = self._expression_type(expression.right).type
            if left != INT or right != INT:
                raise TypeCheckError(f"operador {expression.operator} exige operandos int")
            return sig(INT)
        raise TypeCheckError(f"expressão não suportada: {type(expression).__name__}")


def check_program(program: ast.Program) -> ast.Program:
    return TypeChecker(program).check()
