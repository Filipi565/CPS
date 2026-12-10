from dataclasses import dataclass


@dataclass(frozen=True)
class CpsType:
    name: str
    arguments: tuple["CpsType", ...] = ()

    def __str__(self) -> str:
        if not self.arguments:
            return self.name
        args = ", ".join(map(str, self.arguments))
        return f"{self.name}<{args}>"


INT = CpsType("int")
VOID = CpsType("void")
STRING = CpsType("String")
FILE = CpsType("File")
BOOL = CpsType("bool")


def array_of(element: CpsType) -> CpsType:
    return CpsType("Array", (element,))


def from_ast(type_ref) -> CpsType:
    return CpsType(type_ref.name, tuple(from_ast(arg) for arg in type_ref.arguments))
