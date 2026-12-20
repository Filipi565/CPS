
from cpsg.helpers import DeferredGeneratorList
from cpsg.lexer import Tokenizer, filters
from typing import Union, Callable
from functools import partial
from cpsg.tokens import *
from cpsg import ast

class ParseError(Exception):
    """A syntax error with the location of the unexpected token."""

def _check_block(block: Union[list[object], None], parser: "Parser") -> list[object]:
    if block is None:
        expected = "leftcurly"
        raise ParseError(
            f"linha {parser.current.line}, coluna {parser.current.column}: esperado {expected}, "
            f"encontrado {parser.current.text!r} ({parser.current.kind.name.lower()})"
        )
    return block

def _return(parser: "Parser") -> object:
    parser.advance()
    value = None if parser.current.kind == TokenKind.SEMICOLON else parser.parse_expression()
    parser.expect(TokenKind.SEMICOLON)
    return ast.Return(value)

def _if(parser: "Parser") -> object:
    parser.advance()
    # parser.expect(TokenKind.LEFTPAREN)
    # expression = parser.parse_expression()
    # parser.expect(TokenKind.RIGHTPAREN)

    token = parser.current

    if token.kind != TokenKind.LEFTPAREN:
        expected = "leftparen"
        raise ParseError(
            f"linha {token.line}, coluna {token.column}: esperado {expected}, "
            f"encontrado {token.text!r} ({token.kind.name.lower()})"
        )

    expression = parser.parse_postfix()

    block = _check_block(parser.parse_block(), parser)

    else_ = None
    elseif = []

    while parser.match(TokenKind.IDENTIFIER, "elif"):
        elseif.append(_elif(parser))

    if parser.match(TokenKind.IDENTIFIER, "else"):
        else_ = _else(parser)

    return ast.If(expression, block, elseif, else_)

def _elif(parser: "Parser") -> ast.ElseIf:
    token = parser.current

    # Parse the expression without advance (parse with the parentesis)
    if token.kind != TokenKind.LEFTPAREN:
        expected = "leftparen"
        raise ParseError(
            f"linha {token.line}, coluna {token.column}: esperado {expected}, "
            f"encontrado {token.text!r} ({token.kind.name.lower()})"
        )

    expression = parser.parse_postfix()
    block = _check_block(parser.parse_block(), parser)

    return ast.ElseIf(expression, block)

def _else(parser: "Parser") -> ast.Else:
    block = _check_block(parser.parse_block(), parser)
    return ast.Else(block)

def expression_error(parser: "Parser", rest: str) -> object:
    """A else keyword without a if"""
    token = parser.current
    raise ParseError(
        f"linha {token.line}, coluna {token.column}: {rest}"
    )

KEYWORDS: dict[str, Callable[["Parser"], object]] = {
    "return": _return,
    "if": _if,
    "else": partial(expression_error, rest="else sem if"),
    "elif": partial(expression_error, rest="elif sem if")
}

class Parser:
    def __init__(self, tokens: Tokenizer):
        tokens.apply_filter(filters.ignore_comments)
        self.tokens = DeferredGeneratorList(tokens)
        # if not self.tokens or self.tokens[-1].kind != TokenKind.EOF:
            # self.tokens.append(Token(TokenKind.EOF, "", 1, 1))
        self.position = 0

    @property
    def current(self) -> Token:
        return self.tokens[self.position]

    def next(self) -> Token:
        return self.tokens[self.position+1]

    def advance(self) -> Token:
        token = self.current
        if token.kind != TokenKind.EOF:
            self.position += 1
        return token

    def match(self, kind: TokenKind, text: Union[str, None] = None) -> bool:
        if self.current.kind != kind:
            return False
        if text is not None and self.current.text != text:
            return False
        self.advance()
        return True

    def expect(self, kind: TokenKind, text: Union[str, None] = None) -> Token:
        token = self.current
        if token.kind != kind or (text is not None and token.text != text):
            expected = text if text is not None else kind.name.lower()
            raise ParseError(
                f"linha {token.line}, coluna {token.column}: esperado {expected}, "
                f"encontrado {token.text!r} ({token.kind.name.lower()})"
            )
        return self.advance()

    def parse(self) -> ast.Program:
        declarations = []
        while self.current.kind != TokenKind.EOF:
            if self._is_keyword("import"):
                declarations.append(self.parse_import())
            elif self._is_keyword("class"):
                declarations.append(self.parse_class())
            else:
                declarations.append(self.parse_identifier())
        return ast.Program(declarations)

    def parse_class(self) -> object:
        self.expect(TokenKind.IDENTIFIER, "class")
        name = self.expect(TokenKind.IDENTIFIER).text
        bases = []

        if self.match(TokenKind.COLON):
            while self.match(TokenKind.COMMA):
                bases.append(self.expect(TokenKind.IDENTIFIER).text)

        block = _check_block(self.parse_block(), self)

    def parse_import(self) -> ast.Import:
        self.expect(TokenKind.IDENTIFIER, "import")
        parts = [self.expect(TokenKind.IDENTIFIER).text]
        while self.match(TokenKind.DOT):
            parts.append(self.expect(TokenKind.IDENTIFIER).text)
        self.expect(TokenKind.SEMICOLON)
        return ast.Import(".".join(parts))

    def parse_type(self) -> ast.TypeRef:
        name = self.expect(TokenKind.IDENTIFIER).text
        arguments = []
        mutable = False

        if self.match(TokenKind.LESSTHAN):
            arguments.append(self.parse_type())
            while self.match(TokenKind.COMMA):
                arguments.append(self.parse_type())
            self.expect(TokenKind.GREATERTHAN)

        if self.match(TokenKind.EXCLAMATION):
            mutable = True
        return ast.TypeRef(name, mutable, arguments)

    def _parse_function(self, return_type: ast.TypeRef, name: str) -> ast.Function:
        parameters = []
        if self.current.kind != TokenKind.RIGHTPAREN:
            parameters.append(self.parse_parameter())
            while self.match(TokenKind.COMMA):
                parameters.append(self.parse_parameter())
        self.expect(TokenKind.RIGHTPAREN)
        return ast.Function(return_type, name, parameters, self.parse_block())

    def _parse_definition(self, type: ast.TypeRef, name: str) -> ast.Definition:
        primary = self.parse_expression()
        self.expect(TokenKind.SEMICOLON)
        return ast.Definition(type, name, primary)

    def parse_identifier(self) -> object:
        return_type = self.parse_type()
        name = self.expect(TokenKind.IDENTIFIER).text

        if self.match(TokenKind.LEFTPAREN):
            return self._parse_function(return_type, name)

        elif self.match(TokenKind.SEMICOLON):
            return ast.Declaration(return_type, name)

        elif self.match(TokenKind.EQUAL):
            return self._parse_definition(return_type, name)

    def parse_parameter(self) -> ast.Parameter:
        parameter_type = self.parse_type()
        name = self.expect(TokenKind.IDENTIFIER).text
        return ast.Parameter(parameter_type, name)

    def parse_block(self) -> Union[list[object], None]:
        statements = []
        
        if self.match(TokenKind.SEMICOLON):
            return None

        self.expect(TokenKind.LEFTCURLY)
        while self.current.kind not in (TokenKind.RIGHTCURLY, TokenKind.EOF):
            statements.append(self.parse_statement())
        self.expect(TokenKind.RIGHTCURLY)
        return statements

    @staticmethod
    def _check_token(token: Token):
        if token.kind == TokenKind.EOF:
            raise ParseError(
                f"linha {token.line}, coluna {token.column}: expressão esperada"
            )

    def _looks_like_declaration(self, pos: Union[int, None] = None) -> bool:
        pos = pos or self.position
        pos += 1

        token = self.tokens[pos]

        self._check_token(token)

        if token.kind == TokenKind.IDENTIFIER:
            return True
        elif token.kind == TokenKind.EXCLAMATION:
            return self._looks_like_declaration(pos)
        else:
            return False

    def parse_statement(self) -> object:
        current = self.current
        if current.kind == TokenKind.IDENTIFIER:
            # if current.text == "return":
            #     self.advance()
            #     value = None if current.kind == TokenKind.SEMICOLON else self.parse_expression()
            #     self.expect(TokenKind.SEMICOLON)
            #     return ast.Return(value)
            keyword = KEYWORDS.get(current.text)
            if keyword is not None:
                return keyword(self)
            else:
                if self._looks_like_declaration():
                    return self.parse_identifier()
        
        expression = self.parse_expression()

        self.expect(TokenKind.SEMICOLON)
        return ast.ExpressionStatement(expression)

    def parse_expression(self, minimum_precedence: int = 0) -> object:
        left = self.parse_postfix()
        precedence = {TokenKind.PLUS: 10, TokenKind.MINUS: 10,
                      TokenKind.ASTERISK: 20, TokenKind.SLASH: 20}
        while self.current.kind in precedence and precedence[self.current.kind] >= minimum_precedence:
            operator_token = self.advance()
            operator_precedence = precedence[operator_token.kind]
            right = self.parse_expression(operator_precedence + 1)
            left = ast.Binary(left, operator_token.text, right)
        return left

    def parse_postfix(self) -> object:
        expression = self.parse_primary()
        while True:
            if self.match(TokenKind.DOT):
                member = self.expect(TokenKind.IDENTIFIER).text
                expression = ast.MemberAccess(expression, member)
            elif self.match(TokenKind.LEFTPAREN):
                arguments = []
                if self.current.kind != TokenKind.RIGHTPAREN:
                    arguments.append(self.parse_expression())
                    while self.match(TokenKind.COMMA):
                        arguments.append(self.parse_expression())
                self.expect(TokenKind.RIGHTPAREN)
                expression = ast.Call(expression, arguments)
            else:
                return expression

    def parse_primary(self) -> object:
        token = self.current
        if self.match(TokenKind.NUMBER):
            return ast.Number(int(token.text))
        if self.match(TokenKind.STRING):
            return ast.StringLiteral(token.text)
        if self.match(TokenKind.IDENTIFIER):
            return ast.Name(token.text)
        if self.match(TokenKind.LEFTPAREN):
            expression = self.parse_expression()
            self.expect(TokenKind.RIGHTPAREN)
            return expression
        raise ParseError(
            f"linha {token.line}, coluna {token.column}: expressão inesperada {token.text!r}"
        )

    def _is_keyword(self, word: str) -> bool:
        return self.current.kind == TokenKind.IDENTIFIER and self.current.text == word


def parse_tokens(tokens: Tokenizer) -> ast.Program:
    return Parser(tokens).parse()
