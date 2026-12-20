from dataclasses import dataclass, field
from typing import Union


@dataclass
class TypeRef:
    name: str
    mutable: bool
    arguments: list["TypeRef"] = field(default_factory=list)


@dataclass
class Program:
    declarations: list[object] = field(default_factory=list)


@dataclass
class Import:
    value: str


@dataclass
class Parameter:
    type: TypeRef
    name: str


@dataclass
class Function:
    return_type: TypeRef
    name: str
    parameters: list[Parameter]
    body: Union[list[object], None]


@dataclass
class Declaration:
    type: TypeRef
    name: str

@dataclass
class Definition:
    type: TypeRef
    name: str
    value: object


@dataclass
class Number:
    value: int


@dataclass
class StringLiteral:
    value: str


@dataclass
class Name:
    value: str


@dataclass
class MemberAccess:
    object: object
    member: str


@dataclass
class Call:
    callee: object
    arguments: list[object]


@dataclass
class Binary:
    left: object
    operator: str
    right: object


@dataclass
class Return:
    value: Union[object, None]


@dataclass
class ExpressionStatement:
    expression: object


@dataclass
class ElseIf:
    expression: object
    body: list[object]


@dataclass
class Else:
    body: list[object]


@dataclass
class If:
    expression: object
    body: list[object]
    elseif: list[ElseIf] = field(default_factory=list)
    else_: Union[Else, None] = field(default=None)

@dataclass
class Class:
    name: str
    bases: list[TypeRef]
    methods: dict[str, object]