from typing import Union
from pathlib import Path
import argparse
import sys

from cpsg.codegen_cpp import CodegenError, generate_cpp
from cpsg.checker import TypeCheckError, check_program
from cpsg.parser import ParseError, parse_tokens
from cpsg.lexer import tokenize


def compile_source(source_path: Path) -> str:
    with source_path.open("r", encoding="utf-8") as source_file:
        tokens = tokenize(source_file.read())
        program = parse_tokens(tokens)
    check_program(program)
    return generate_cpp(program)


def main() -> int:
    parser = argparse.ArgumentParser(prog="cpsg", description="Compilador CPS para C++")
    parser.add_argument("files", nargs="+", type=Path, help="arquivos-fonte .cps")
    parser.add_argument("--generate", "-g", action="store_true", help="gerar código C++ (padrão)")
    parser.add_argument("--check", action="store_true", help="analisar sem gerar arquivo")
    parser.add_argument("--output", "-o", type=Path, help="arquivo C++ de saída (apenas com uma entrada)")
    args = parser.parse_args()

    if args.output is not None and len(args.files) != 1:
        parser.error("--output só pode ser usado com um arquivo de entrada")

    files: list[Path] = args.files
    output: Union[Path, None] = args.output

    try:
        for source_path in files:
            cpp_source = compile_source(source_path)
            if args.check:
                print(f"{source_path}: análise sintática e de tipos concluída")
                continue

            output_path = output or source_path.with_suffix(".cpp")
            output_path.write_text(cpp_source, encoding="utf-8")
            print(f"C++ gerado em {output_path}")
    except (OSError, ParseError, TypeCheckError, CodegenError) as error:
        print(f"cpsg: erro: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
