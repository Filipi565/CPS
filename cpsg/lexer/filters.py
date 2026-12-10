from . import Token, TokenKind

def ignore_comments(token: Token) -> bool:
    return token.kind != TokenKind.COMMENT