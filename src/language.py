import sys
import enum

args = sys.argv[1:]

class TokenType(enum.Enum):
    IDENTIFIER = "IDENTIFIER"
    OPERATOR = "OPERATOR"
    LITERAL = "LITERAL"
    KEYWORD = "KEYWORD"
    EOF = "EOF"

class Token:
    def __init__(self, type, value, lexeme=None, line=None):
        self.type = type
        self.value = value
        self.lexeme = lexeme
        self.line = line

    def __repr__(self):
        return f"Token(type={self.type}, value={self.value}, lexeme={self.lexeme}, line={self.line})"


class Expr:
    pass


class Literal(Expr):
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"Literal({self.value!r})"


class Unary(Expr):
    def __init__(self, operator, right):
        self.operator = operator
        self.right = right

    def __repr__(self):
        return f"Unary({self.operator.lexeme!r}, {self.right!r})"


class Binary(Expr):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right

    def __repr__(self):
        return (
            f"Binary({self.left!r}, {self.operator.lexeme!r}, "
            f"{self.right!r})"
        )


class Logical(Expr):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right

    def __repr__(self):
        return (
            f"Logical({self.left!r}, {self.operator.lexeme!r}, "
            f"{self.right!r})"
        )


class Grouping(Expr):
    def __init__(self, expression):
        self.expression = expression

    def __repr__(self):
        return f"Grouping({self.expression!r})"


class Variable(Expr):
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"Variable({self.name.lexeme!r})"


class Assign(Expr):
    def __init__(self, name, value):
        self.name = name
        self.value = value

    def __repr__(self):
        return f"Assign({self.name.lexeme!r}, {self.value!r})"


class Statement:
    pass


class PrintStatement(Statement):
    def __init__(self, expression):
        self.expression = expression

    def __repr__(self):
        return f"PrintStatement({self.expression!r})"


class ExpressionStatement(Statement):
    def __init__(self, expression):
        self.expression = expression

    def __repr__(self):
        return f"ExpressionStatement({self.expression!r})"


class VarDeclaration(Statement):
    def __init__(self, name, initializer):
        self.name = name
        self.initializer = initializer

    def __repr__(self):
        return f"VarDeclaration({self.name.lexeme!r}, {self.initializer!r})"


class Block(Statement):
    def __init__(self, statements):
        self.statements = statements

    def __repr__(self):
        return f"Block({self.statements!r})"


class IfStatement(Statement):
    def __init__(self, condition, then_branch, else_branch):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch

    def __repr__(self):
        return (
            f"IfStatement({self.condition!r}, {self.then_branch!r}, "
            f"{self.else_branch!r})"
        )


class WhileStatement(Statement):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body

    def __repr__(self):
        return f"WhileStatement({self.condition!r}, {self.body!r})"


class AstPrinter:

    def print(self, expression):
        if isinstance(expression, (list, tuple)):
            return "\n".join(self.print(item) for item in expression)
        if isinstance(expression, PrintStatement):
            return self.parenthesize("print", expression.expression)
        if isinstance(expression, ExpressionStatement):
            return self.print(expression.expression)
        if isinstance(expression, VarDeclaration):
            initializer = (
                "none" if expression.initializer is None
                else self.print(expression.initializer)
            )
            return f"(var {expression.name.lexeme} {initializer})"
        if isinstance(expression, Block):
            statements = "\n".join(self.print(statement) for statement in expression.statements)
            return f"(block\n{statements}\n)" if statements else "(block)"
        if isinstance(expression, IfStatement):
            branches = [expression.condition, expression.then_branch]
            if expression.else_branch is not None:
                branches.append(expression.else_branch)
            return self.parenthesize("if", *branches)
        if isinstance(expression, WhileStatement):
            return self.parenthesize(
                "while",
                expression.condition,
                expression.body,
            )
        if isinstance(expression, Binary):
            return self.visit_binary(expression)
        if isinstance(expression, Logical):
            return self.parenthesize(
                expression.operator.lexeme,
                expression.left,
                expression.right,
            )
        if isinstance(expression, Grouping):
            return self.visit_grouping(expression)
        if isinstance(expression, Literal):
            return self.visit_literal(expression)
        if isinstance(expression, Unary):
            return self.visit_unary(expression)
        if isinstance(expression, Variable):
            return expression.name.lexeme
        if isinstance(expression, Assign):
            return f"(= {expression.name.lexeme} {self.print(expression.value)})"
        raise TypeError(f"Unsupported expression type: {type(expression).__name__}")

    def visit_binary(self, expression):
        return self.parenthesize(
            expression.operator.lexeme,
            expression.left,
            expression.right,
        )

    def visit_grouping(self, expression):
        return self.parenthesize("group", expression.expression)

    def visit_literal(self, expression):
        if expression.value is None:
            return "none"
        if isinstance(expression.value, bool):
            return str(expression.value).lower()
        return str(expression.value)

    def visit_unary(self, expression):
        return self.parenthesize(expression.operator.lexeme, expression.right)

    def parenthesize(self, name, *expressions):
        parts = [f"({name}"]
        parts.extend(f" {self.print(expression)}" for expression in expressions)
        parts.append(")")
        return "".join(parts)


class ParseError(Exception):
    pass


class RuntimeError(Exception):
    pass


class Environment:
    def __init__(self, enclosing=None):
        self.values = {}
        self.enclosing = enclosing

    def define(self, name, value):
        if name.lexeme in self.values:
            raise RuntimeError(
                f"Variable {name.lexeme!r} has already been declared "
                f"at line {name.line}."
            )
        self.values[name.lexeme] = value

    def get(self, name):
        if name.lexeme in self.values:
            return self.values[name.lexeme]
        if self.enclosing is not None:
            return self.enclosing.get(name)
        raise RuntimeError(
            f"Undefined variable {name.lexeme!r} at line {name.line}."
        )

    def assign(self, name, value):
        if name.lexeme in self.values:
            self.values[name.lexeme] = value
            return
        if self.enclosing is not None:
            self.enclosing.assign(name, value)
            return
        raise RuntimeError(
            f"Undefined variable {name.lexeme!r} at line {name.line}."
        )


class Interpreter:

    def __init__(self):
        self.environment = Environment()

    def interpret(self, statements):
        if isinstance(statements, (list, tuple)):
            for statement in statements:
                self.execute(statement)
            return None
        if isinstance(statements, Statement):
            self.execute(statements)
            return None
        return self.evaluate(statements)

    def execute(self, statement):
        if isinstance(statement, PrintStatement):
            value = self.evaluate(statement.expression)
            print(self.stringify(value))
        elif isinstance(statement, ExpressionStatement):
            self.evaluate(statement.expression)
        elif isinstance(statement, VarDeclaration):
            value = None
            if statement.initializer is not None:
                value = self.evaluate(statement.initializer)
            self.environment.define(statement.name, value)
        elif isinstance(statement, Block):
            self.execute_block(statement.statements, Environment(self.environment))
        elif isinstance(statement, IfStatement):
            if self.is_truthy(self.evaluate(statement.condition)):
                self.execute(statement.then_branch)
            elif statement.else_branch is not None:
                self.execute(statement.else_branch)
        elif isinstance(statement, WhileStatement):
            while self.is_truthy(self.evaluate(statement.condition)):
                self.execute(statement.body)
        else:
            raise RuntimeError(
                f"Unsupported statement type: {type(statement).__name__}"
            )

    def execute_block(self, statements, environment):
        previous = self.environment
        try:
            self.environment = environment
            for statement in statements:
                self.execute(statement)
        finally:
            self.environment = previous

    def stringify(self, value):
        if value is None:
            return "none"
        if isinstance(value, bool):
            return str(value).lower()
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)

    def evaluate(self, expression):
        if isinstance(expression, Literal):
            return expression.value
        if isinstance(expression, Variable):
            return self.environment.get(expression.name)
        if isinstance(expression, Assign):
            value = self.evaluate(expression.value)
            self.environment.assign(expression.name, value)
            return value
        if isinstance(expression, Grouping):
            return self.evaluate(expression.expression)
        if isinstance(expression, Unary):
            return self.evaluate_unary(expression)
        if isinstance(expression, Binary):
            return self.evaluate_binary(expression)
        if isinstance(expression, Logical):
            return self.evaluate_logical(expression)
        raise RuntimeError(
            f"Unsupported expression type: {type(expression).__name__}"
        )

    def evaluate_unary(self, expression):
        right = self.evaluate(expression.right)

        if expression.operator.lexeme == "-":
            self.check_number_operand(expression.operator, right)
            return -self.number_value(right)
        if expression.operator.lexeme == "!":
            return not self.is_truthy(right)

        raise RuntimeError(
            f"Unsupported unary operator {expression.operator.lexeme!r}"
        )

    def evaluate_binary(self, expression):
        left = self.evaluate(expression.left)
        right = self.evaluate(expression.right)
        operator = expression.operator.lexeme

        if operator == "-":
            self.check_number_operands(expression.operator, left, right)
            return self.number_value(left) - self.number_value(right)
        if operator == "+":
            if self.is_number(left) and self.is_number(right):
                return self.number_value(left) + self.number_value(right)
            if isinstance(left, str) and isinstance(right, str):
                return left + right
            raise RuntimeError(
                "Operands must be two numbers or two strings."
            )
        if operator == "*":
            self.check_number_operands(expression.operator, left, right)
            return self.number_value(left) * self.number_value(right)
        if operator == "/":
            self.check_number_operands(expression.operator, left, right)
            right = self.number_value(right)
            if right == 0:
                raise RuntimeError("Cannot divide by zero.")
            return self.number_value(left) / right
        if operator == "%":
            self.check_number_operands(expression.operator, left, right)
            right = self.number_value(right)
            if right == 0:
                raise RuntimeError("Cannot divide by zero.")
            return self.number_value(left) % right
        if operator == ">":
            self.check_number_operands(expression.operator, left, right)
            return self.number_value(left) > self.number_value(right)
        if operator == ">=":
            self.check_number_operands(expression.operator, left, right)
            return self.number_value(left) >= self.number_value(right)
        if operator == "<":
            self.check_number_operands(expression.operator, left, right)
            return self.number_value(left) < self.number_value(right)
        if operator == "<=":
            self.check_number_operands(expression.operator, left, right)
            return self.number_value(left) <= self.number_value(right)
        if operator == "==":
            return self.is_equal(left, right)
        if operator == "!=":
            return not self.is_equal(left, right)

        raise RuntimeError(f"Unsupported binary operator {operator!r}")

    def evaluate_logical(self, expression):
        left = self.evaluate(expression.left)
        if expression.operator.lexeme == "or":
            if self.is_truthy(left):
                return left
        elif not self.is_truthy(left):
            return left
        return self.evaluate(expression.right)

    def check_number_operand(self, operator, operand):
        if not self.is_number(operand):
            raise RuntimeError(
                f"Operand for {operator.lexeme!r} must be a number."
            )

    def check_number_operands(self, operator, left, right):
        if not self.is_number(left) or not self.is_number(right):
            raise RuntimeError(
                f"Operands for {operator.lexeme!r} must be numbers."
            )

    def is_number(self, value):
        return isinstance(value, (int, float, bool))

    def number_value(self, value):
        if isinstance(value, bool):
            return int(value)
        return value

    def is_truthy(self, value):
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        return True

    def is_equal(self, left, right):
        if self.is_number(left) and self.is_number(right):
            return self.number_value(left) == self.number_value(right)
        return type(left) is type(right) and left == right


class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    def parse(self):
        statements = []
        while not self.is_at_end():
            try:
                statements.append(self.statement())
            except ParseError as error:
                self.synchronize()

                if self.is_at_end():
                    raise
                print(f"Parse error: {error}")
        return statements

    def statement(self):
        if self.match_lexemes("for"):
            return self.for_statement()
        if self.match_lexemes("if"):
            return self.if_statement()
        if self.match_lexemes("while"):
            return self.while_statement()
        if self.match_lexemes("print"):
            return self.print_statement()
        if self.match_lexemes("var"):
            return self.var_declaration()
        if self.match_lexemes("{"):
            return self.block_statement()
        return self.expression_statement()

    def for_statement(self):
        self.consume_lexeme("(", "Expected '(' after 'for'")

        if self.match_lexemes(";"):
            initializer = None
        elif self.match_lexemes("var"):
            initializer = self.var_declaration()
        else:
            initializer = ExpressionStatement(self.expression())
            self.consume_lexeme(";", "Expected ';' after for initializer")

        condition = None
        if not self.check_lexeme(";"):
            condition = self.expression()
        self.consume_lexeme(";", "Expected ';' after for condition")

        increment = None
        if not self.check_lexeme(")"):
            increment = self.expression()
        self.consume_lexeme(")", "Expected ')' after for clauses")

        body = self.statement()

        if increment is not None:
            body = Block([body, ExpressionStatement(increment)])
        if condition is None:
            condition = Literal(True)

        loop = WhileStatement(condition, body)
        if initializer is not None:
            return Block([initializer, loop])
        return loop

    def if_statement(self):
        self.consume_lexeme("(", "Expected '(' after 'if'")
        condition = self.expression()
        self.consume_lexeme(")", "Expected ')' after if condition")
        then_branch = self.statement()
        else_branch = None
        if self.match_lexemes("else"):
            else_branch = self.statement()
        return IfStatement(condition, then_branch, else_branch)

    def while_statement(self):
        self.consume_lexeme("(", "Expected '(' after 'while'")
        condition = self.expression()
        self.consume_lexeme(")", "Expected ')' after while condition")
        body = self.statement()
        return WhileStatement(condition, body)

    def block_statement(self):
        statements = []
        while not self.check_lexeme("}") and not self.is_at_end():
            statements.append(self.statement())
        self.consume_lexeme("}", "Expected '}' after block")
        return Block(statements)

    def print_statement(self):
        value = self.expression()
        self.consume_lexeme(";", "Expected ';' after print value")
        return PrintStatement(value)

    def var_declaration(self):
        name = self.consume_type(
            TokenType.IDENTIFIER,
            "Expected variable name",
        )
        initializer = None
        if self.match_lexemes("="):
            initializer = self.expression()
        self.consume_lexeme(";", "Expected ';' after variable declaration")
        return VarDeclaration(name, initializer)

    def expression_statement(self):
        expression = self.expression()
        if self.check_lexeme(";"):
            self.advance()
        return ExpressionStatement(expression)

    def expression(self):
        return self.assignment()

    def assignment(self):
        expression = self.logical_or()

        if self.match_lexemes("="):
            equals = self.previous()
            value = self.assignment()

            if isinstance(expression, Variable):
                return Assign(expression.name, value)

            raise self.error(equals, "Invalid assignment target")

        return expression

    def logical_or(self):
        expression = self.logical_and()
        while self.match_lexemes("or"):
            operator = self.previous()
            right = self.logical_and()
            expression = Logical(expression, operator, right)
        return expression

    def logical_and(self):
        expression = self.equality()
        while self.match_lexemes("and"):
            operator = self.previous()
            right = self.equality()
            expression = Logical(expression, operator, right)
        return expression

    def equality(self):
        expression = self.comparison()

        while self.match_lexemes("!=", "=="):
            operator = self.previous()
            right = self.comparison()
            expression = Binary(expression, operator, right)

        return expression

    def comparison(self):
        expression = self.term()

        while self.match_lexemes(">", ">=", "<", "<="):
            operator = self.previous()
            right = self.term()
            expression = Binary(expression, operator, right)

        return expression

    def term(self):
        expression = self.factor()

        while self.match_lexemes("-", "+"):
            operator = self.previous()
            right = self.factor()
            expression = Binary(expression, operator, right)

        return expression

    def factor(self):
        expression = self.unary()

        while self.match_lexemes("/", "*", "%"):
            operator = self.previous()
            right = self.unary()
            expression = Binary(expression, operator, right)

        return expression

    def unary(self):
        if self.match_lexemes("!", "-"):
            operator = self.previous()
            return Unary(operator, self.unary())

        return self.primary()

    def primary(self):
        if self.match_lexemes("false"):
            return Literal(False)
        if self.match_lexemes("true"):
            return Literal(True)
        if self.match_lexemes("none"):
            return Literal(None)
        if self.check(TokenType.LITERAL):
            return Literal(self.advance().value)
        if self.check(TokenType.IDENTIFIER):
            return Variable(self.advance())
        if self.match_lexemes("("):
            expression = self.expression()
            self.consume_lexeme(")", "Expected ')' after expression")
            return Grouping(expression)

        raise self.error(self.peek(), "Expected expression")

    def synchronize(self):
        while not self.is_at_end():
            if self.previous().lexeme == ";":
                return

            if self.peek().lexeme in {
                "class", "def", "for", "if", "print", "return", "var", "while",
            }:
                return

            self.advance()

    def match_lexemes(self, *lexemes):
        for lexeme in lexemes:
            if self.check_lexeme(lexeme):
                self.advance()
                return True
        return False

    def consume_lexeme(self, lexeme, message):
        if self.check_lexeme(lexeme):
            return self.advance()
        raise self.error(self.peek(), message)

    def consume_type(self, token_type, message):
        if self.check(token_type):
            return self.advance()
        raise self.error(self.peek(), message)

    def check(self, token_type):
        return not self.is_at_end() and self.peek().type == token_type

    def check_lexeme(self, lexeme):
        return not self.is_at_end() and self.peek().lexeme == lexeme

    def advance(self):
        if not self.is_at_end():
            self.current += 1
        return self.previous()

    def is_at_end(self):
        return self.peek().type == TokenType.EOF

    def peek(self):
        return self.tokens[self.current]

    def previous(self):
        return self.tokens[self.current - 1]

    def error(self, token, message):
        location = f" at line {token.line}" if token.line is not None else ""
        return ParseError(f"{message}{location}")


class Scanner:
    KEYWORDS = {
        "and", "class", "else", "false", "for", "def", "if", "none",
        "or", "print", "return", "super", "this", "true", "var", "while",
    }

    def __init__(self, source):
        self.source = source
        self.tokens = []
        self.start = 0
        self.current = 0
        self.line = 1

    def scan_tokens(self):
        while self.current < len(self.source):
            self.start = self.current
            self.scan_token()
        self.tokens.append(Token(TokenType.EOF, None, "", self.line))
        return self.tokens

    def scan_token(self):
        char = self.advance()

        if char in " \r\t":
            return
        if char == "\n":
            self.line += 1
            return

        if char == "/" and self.match("/"):
            while self.peek() not in ("\n", ""):
                self.advance()
            return

        if char == '"':
            self.string()
            return
        if self.is_digit(char):
            self.number()
            return
        if self.is_alpha(char):
            self.identifier()
            return

        if char in "(){}[],.;+-*/%":
            self.add_token(TokenType.OPERATOR)
            return
        if char in "=!<>":
            if self.match("="):
                self.add_token(TokenType.OPERATOR)
            else:
                self.add_token(TokenType.OPERATOR)
            return
        if char == "&" and self.match("&"):
            self.add_token(TokenType.OPERATOR)
            return
        if char == "|" and self.match("|"):
            self.add_token(TokenType.OPERATOR)
            return

        print(f"Unrecognized character {char!r} at line {self.line}")

    def advance(self):
        char = self.source[self.current]
        self.current += 1
        return char

    def peek(self):
        if self.current >= len(self.source):
            return ""
        return self.source[self.current]

    def match(self, expected):
        if self.peek() != expected:
            return False
        self.current += 1
        return True

    def add_token(self, token_type, value=None):
        lexeme = self.source[self.start:self.current]
        if value is None:
            value = lexeme
        self.tokens.append(Token(token_type, value, lexeme, self.line))

    def string(self):
        while self.peek() not in ('"', ""):
            if self.peek() == "\n":
                self.line += 1
            self.advance()

        if self.peek() == "":
            print(f"Unterminated string at line {self.line}")
            return

        self.advance()
        value = self.source[self.start + 1:self.current - 1]
        self.add_token(TokenType.LITERAL, value)

    def number(self):
        while self.is_digit(self.peek()):
            self.advance()

        if self.peek() == "." and self.is_digit(self.peek_next()):
            self.advance()
            while self.is_digit(self.peek()):
                self.advance()

        lexeme = self.source[self.start:self.current]
        value = float(lexeme) if "." in lexeme else int(lexeme)
        self.add_token(TokenType.LITERAL, value)

    def peek_next(self):
        if self.current + 1 >= len(self.source):
            return ""
        return self.source[self.current + 1]

    def identifier(self):
        while self.is_alpha(self.peek()) or self.is_digit(self.peek()):
            self.advance()

        lexeme = self.source[self.start:self.current]
        token_type = TokenType.KEYWORD if lexeme in self.KEYWORDS else TokenType.IDENTIFIER
        self.add_token(token_type)

    def is_digit(self, char):
        return "0" <= char <= "9"

    def is_alpha(self, char):
        return ("a" <= char <= "z") or ("A" <= char <= "Z") or char == "_"


def parse_and_print(source):
    tokens = Scanner(source).scan_tokens()
    statements = Parser(tokens).parse()
    print(AstPrinter().print(statements))


def parse_and_interpret(source):
    tokens = Scanner(source).scan_tokens()
    statements = Parser(tokens).parse()
    Interpreter().interpret(statements)


if __name__ == "__main__":
    if len(args) < 1:
        try:
            print("Entering REPL mode. Press Ctrl+C to exit.")
            while True:
                user_input = input(">>> ")
                if not user_input.strip():
                    continue
                try:
                    parse_and_interpret(user_input)
                except (ParseError, RuntimeError) as error:
                    print(f"Error: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
            sys.exit(0)

    if len(args) == 1:
        file_path = args[0]
        try:
            with open(file_path, 'r') as file:
                content = file.read()
                parse_and_interpret(content)
                sys.exit(0)
        except FileNotFoundError:
            print(f"File not found: {file_path}")
            sys.exit(1)
        except (ParseError, RuntimeError) as error:
            print(f"Error: {error}")
            sys.exit(1)

    else:
        print("Error: Too many arguments provided. Correct usage:\nopen in repl mode: python language.py\nopen a file: python language.py <file_path>")
        sys.exit(1)
