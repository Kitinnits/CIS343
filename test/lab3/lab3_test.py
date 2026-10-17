import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from language import AstPrinter, ParseError, Parser, Scanner


printer = AstPrinter()


def print_file_expression(source):
    tokens = Scanner(source).scan_tokens()
    expression = Parser(tokens).parse()
    print(printer.print(expression))


print("Arithmetic and comparison operators:")
print_file_expression(
    "17 + 3 * 43 - (54 / 1) % 2 == 7283 != 92938 <= 83844"
)

print("\nUnary operators:")
print_file_expression("!-1")

print("\nLiteral types:")
print_file_expression('"working" == true')
print_file_expression("false != none")
print_file_expression("45.67")

print("\nIndividual operators:")
operators = [
    "+", "-", "*", "/", "%", ">", ">=", "<", "<=", "==", "!=",
]
for operator in operators:
    print(f"{operator}:")
    print_file_expression(f"1 {operator} 2")

print("\nError cases:")
error_cases = {
    "unrecognized character": "1 @ 2",
    "unterminated string": '"unfinished',
    "invalid expression": "1 +",
}

for name, source in error_cases.items():
    print(f"{name}: {source}")
    try:
        print_file_expression(source)
    except ParseError as error:
        print(f"  {error}")
