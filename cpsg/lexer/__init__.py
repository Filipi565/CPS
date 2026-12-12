from typing import Callable, Protocol, Union, AnyStr, TypeGuard
from cpsg.tokens import *
import string
import os

OPERATORS = set("-=+!")
SPACE = set(" \t\r\n")
IDENTIFIER_CHAR = set(string.ascii_letters + "_")
CHAR_AND_NUMBER = IDENTIFIER_CHAR.union(map(chr, range(48, 58))) # 0 -> 48; 9 -> 57
ATOM = {
    "(": TokenKind.LEFTPAREN,
    ")": TokenKind.RIGHTPAREN,
    "[": TokenKind.LEFTSQUARE,
    "]": TokenKind.RIGHTSQUARE,
    "{": TokenKind.LEFTCURLY,
    "}": TokenKind.RIGHTCURLY,
    "<": TokenKind.LESSTHAN,
    ">": TokenKind.GREATERTHAN,
    "=": TokenKind.EQUAL,
    "+": TokenKind.PLUS,
    "-": TokenKind.MINUS,
    "*": TokenKind.ASTERISK,
    "#": TokenKind.HASH,
    ".": TokenKind.DOT,
    ",": TokenKind.COMMA,
    ":": TokenKind.COLON,
    ";": TokenKind.SEMICOLON,
    "\'": TokenKind.SINGLEQUOTE,
    "\"": TokenKind.DOUBLEQUOTE,
    "|": TokenKind.PIPE,
    "!": TokenKind.EXCLAMATION,
}

def is_space(char: str) -> bool:
    return char in SPACE

is_digit = str.isdecimal

def is_identifier(char: str) -> bool:
    return char in IDENTIFIER_CHAR

def is_char_or_number(char: str) -> bool:
    return char in CHAR_AND_NUMBER

_FilterFunc = Callable[[Token], bool]

class Tokenizer:
    def __init__(self, source: str) -> None:
        source += "\0"
        self.lenght = len(source)
        self.source = source
        self.line = 1
        self.column = 0
        self.index = 0
        self.filter: _FilterFunc = lambda t: True

    def apply_filter(self, filter: _FilterFunc) -> None:
        self.filter = filter

    def peek(self) -> str:
        return self.source[self.index]

    def get(self) -> str:
        v = self.peek()
        self.index += 1

        if v == "\n":
            self.line += 1
            self.column = 0
        else:
            self.column += 1

        return v

    def slash_or_comment(self) -> Token:
        start = self.index
        self.get()
        if self.peek() == "/":
            self.get()
            start = self.index
            while self.peek() != "\0":
                if self.get() == "\n":
                    return self._token(TokenKind.COMMENT, self.source[start:self.index-1])
            return self._token(TokenKind.COMMENT, self.source[start:self.index])
        else:
            return self._token(TokenKind.SLASH, self.source[start])

    def identifier(self) -> Token:
        start = self.index
        # eof = 0
        while is_char_or_number(self.peek()):
            self.get()

        return self._token(TokenKind.IDENTIFIER, self.source[start:self.index])

    def number(self) -> Token:
        start = self.index
        self.get()
        while is_digit(self.peek()):
            self.get()

        return self._token(TokenKind.NUMBER, self.source[start:self.index])

    def string(self) -> Token:
        quote = self.get()
        start = self.index
        escaped = False
        while self.peek() != "\0":
            char = self.get()
            if char == quote and not escaped:
                return self._token(TokenKind.STRING, self.source[start:self.index - 1])
            if char == "\\" and not escaped:
                escaped = True
            else:
                escaped = False
        return self._token(TokenKind.UNEXPECTED, self.source[start:self.index])

    def _token(self, kind: TokenKind, source: str) -> Token:
        return Token(kind, source, self.line, self.column)

    def atom(self, kind: TokenKind) -> Token:
        self.index += 1
        return Token(kind, self.source[self.index-1], self.line, self.column)

    def next(self) -> Token:
        while is_space(self.peek()):
            self.get()
        value = self.peek()

        if value == "\0":
            return Token(TokenKind.EOF, self.source[self.index-1:], self.line, self.column)

        elif is_identifier(value):
            return self.identifier()
        elif is_digit(value):
            return self.number()
        elif value in ("'", '\"'):
            return self.string()
        elif value == "/":
            return self.slash_or_comment()
        elif value in ATOM.keys():
            return self.atom(ATOM[value])
        else:
            return self.atom(TokenKind.UNEXPECTED)

    def __next__(self) -> Token:
        try:
            token = self.next()
        except IndexError:
            raise StopIteration

        if not self.filter(token):
            return next(self)
        return token

    def __iter__(self):
        return self

class _SupportsRead(Protocol[AnyStr]): # type: ignore
    def read(self, n: Union[int, None] = -1) -> AnyStr: ...

def _is_path_type(o: object) -> TypeGuard[os.PathLike]:
    return hasattr(o, "__fspath__")

def _supports_read(o: object) -> TypeGuard[_SupportsRead]:
    return hasattr(o, "read")

def tokenize(source: Union[_SupportsRead[str], str, os.PathLike]) -> Tokenizer:
    if isinstance(source, str):
        return Tokenizer(source)
    elif _is_path_type(source):
        with open(source, "r") as f:
            return Tokenizer(f.read())
    elif _supports_read(source):
        return Tokenizer(source.read())
    else:
        raise TypeError("expected a file or str, got {0.__name__}".format(type(source)))
