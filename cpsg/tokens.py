from dataclasses import dataclass
# from . import filters as filters
import enum

auto = enum.auto

class TokenKind(enum.Enum):
    NUMBER = auto()
    STRING = auto()
    IDENTIFIER = auto()
    REFERENCE = auto() # &
    LEFTPAREN = auto()
    RIGHTPAREN = auto()
    LEFTSQUARE = auto()
    RIGHTSQUARE = auto()
    LEFTCURLY = auto()
    RIGHTCURLY = auto()
    LESSTHAN = auto()
    GREATERTHAN = auto()
    EQUAL = auto()
    PLUS = auto()
    MINUS = auto()
    ASTERISK = auto()
    SLASH = auto()
    HASH = auto()
    DOT = auto()
    COMMA = auto()
    COLON = auto()
    SEMICOLON = auto()
    SINGLEQUOTE = auto()
    DOUBLEQUOTE = auto()
    COMMENT = auto()
    PIPE = auto()
    EOF = auto()
    UNEXPECTED = auto()
    EXCLAMATION = auto()

@dataclass
class Token:
    kind: TokenKind
    text: str
    line: int
    column: int

__all__ = ["Token", "TokenKind"]
