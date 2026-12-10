from error_handling import ErrorHandler
from token_type import TokenType
from expression_grammar import Binary, Break, Call, Function, If, Literal, Grouping, Logical, Return, Unary, Expression, Print, Var, Variable, Assign, Block, While

class ParseError(Exception):
    pass

# Parse class for handling expressions
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.error_handling = ErrorHandler()
        self.loop_depth = 0  

    # Parses the list of tokens and returns the resulting expression tree
    def expression(self):
        return self.assignment()
    
    # Parse equality expressions (== and !=)
    def equality(self):
        expr = self.comparison()

        while self.match(TokenType.BANG_EQUAL, TokenType.EQUAL_EQUAL):
            operator = self.previous()
            right = self.comparison()
            expr = Binary(expr, operator, right)

        return expr

    # Checks for a character type in the current token and advances if it matches
    def match(self, *types):
        for type in types:
            if self.check(type):
                self.advance()
                return True
        return False

    # Checks if the current token is of the given type without advancing
    def check(self, type):
        if self.is_at_end():
            return False
        return self.peek().type == type

    # Advances to the next token and returns the previous token
    def advance(self):
        if not self.is_at_end():
            self.current += 1
        return self.previous()

    # Checks if the parser has reached the end of the token list
    def is_at_end(self):
        return self.peek().type == TokenType.EOF

    # Returns the current token without advancing
    def peek(self):
        return self.tokens[self.current]

    # Returns the previous token
    def previous(self):
        return self.tokens[self.current - 1]

    # Parse comparison expressions (>, >=, <, <=)
    def comparison(self):
        expr = self.term()

        while self.match(
            TokenType.GREATER, 
            TokenType.GREATER_EQUAL, 
            TokenType.LESS, 
            TokenType.LESS_EQUAL):

            operator = self.previous()
            right = self.term()
            expr = Binary(expr, operator, right)

        return expr

    # Parse term expressions (+ and -)
    def term(self):
        expr = self.factor()

        while self.match(TokenType.PLUS, TokenType.MINUS):
        
            operator = self.previous()
            right = self.factor()
            expr = Binary(expr, operator, right)

        return expr

    # Parse factor expressions (* and /)
    def factor(self):
        expr = self.unary()

        while self.match(TokenType.STAR, TokenType.SLASH, TokenType.MODULO):
            operator = self.previous()
            right = self.unary()
            expr = Binary(expr, operator, right)

        return expr

    # Parse unary expressions (! and -)
    def unary(self):
        if self.match(TokenType.BANG, TokenType.MINUS):
            operator = self.previous()
            right = self.unary()
            return Unary(operator, right)

        return self.call()

    # Parse primary expressions (literals and grouped expressions)
    def primary(self):
        if self.match(TokenType.FALSE):
            return Literal(False)
        if self.match(TokenType.TRUE):
            return Literal(True)
        if self.match(TokenType.NULL):
            return Literal(None)

        if self.match(TokenType.NUMBER, TokenType.STRING):
            return Literal(self.previous().literal)

        # Parse variable expressions (identifiers)
        if self.match(TokenType.IDENTIFIER):
            return Variable(self.previous())

        if self.match(TokenType.LEFT_PAREN):
            expr = self.expression()
            self.consume(TokenType.RIGHT_PAREN, "Expect ')' after expression.")
            return Grouping(expr)
        
        if self.match(TokenType.STAR, TokenType.SLASH, TokenType.PLUS, TokenType.MODULO, TokenType.BANG_EQUAL, 
                      TokenType.EQUAL_EQUAL, TokenType.GREATER, TokenType.GREATER_EQUAL, 
                      TokenType.LESS, TokenType.LESS_EQUAL):
            operator = self.previous()
            raise self.error(operator, f"Missing left operand for {operator.lexeme}.")
            
        
        raise self.error(self.peek(), "Expect expression.")

    # Consumes a token of the expected type or raises an error if it doesn't match
    def consume(self, type, message):
        if self.check(type):
            return self.advance()
        raise self.error(self.peek(), message)

    # Handles parsing errors by reporting them and returning a ParseError instance
    def error(self, token, message):
        self.error_handling.error(token, message)
        return ParseError()

    # Synchronizes the parser after encountering an error to continue parsing subsequent statements.
    def synchronize(self):
        self.advance()

        while not self.is_at_end():
            if self.previous().type == TokenType.SEMICOLON:
                return

            if self.peek().type in (
                TokenType.CLASS,
                TokenType.FUN,
                TokenType.VAR,
                TokenType.FOR,
                TokenType.IF,
                TokenType.WHILE,
                TokenType.PRINT,
                TokenType.RETURN,
                TokenType.BREAK,
            ):
                return

            self.advance()

    # Parses the list of tokens and returns a list of statements (AST nodes).
    def parse(self):
        statements = []
        while not self.is_at_end():
            try:
                statements.append(self.declaration())
            except ParseError:
                self.synchronize()
        return statements

    # Parses a single statement, which can be either a print statement or an expression statement.
    def statement(self):
        if self.match(TokenType.VAR):
            return self.var_declaration()

        if self.match(TokenType.FOR):
                    return self.for_statement()
        
        if self.match(TokenType.IF):
                    return self.if_statement()

        if self.match(TokenType.WHILE):
            return self.while_statement()

        if self.match(TokenType.PRINT):
            return self.print_statement()

        if self.match(TokenType.LEFT_BRACE):
            return Block(self.block())

        if self.match(TokenType.BREAK):
            return self.break_statement()

        if self.match(TokenType.RETURN):
            keyword = self.previous()
            value = None
            if not self.check(TokenType.SEMICOLON):
                value = self.expression()
                
            self.consume(TokenType.SEMICOLON, "Expect ';' after return value.")
            return Return(keyword, value)

        return self.expression_statement()

    # Parses a print statement, which consists of the 'print' keyword followed by an expression and a semicolon.
    def print_statement(self):
        value = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after value.")
        return Print(value)

    # Parses an expression statement, which consists of an expression followed by a semicolon.
    def expression_statement(self):
        expr = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after expression.")
        return Expression(expr)

    # Parses a variable declaration statement, which consists of the 'var' keyword, an identifier, an optional initializer, and a semicolon.
    def declaration(self):
        try:
            if self.match(TokenType.FUN):
                return self.function_declaration()
            
            if self.match(TokenType.VAR):
                return self.var_declaration()
            return self.statement()
        
        except ParseError:
            self.synchronize()
            return None


    # Parses a variable declaration statement, which consists of the 'var' keyword, an identifier, an optional initializer, and a semicolon.
    def var_declaration(self):
        name = self.consume(TokenType.IDENTIFIER, "Expect variable name.")
        initializer = None

        if self.match(TokenType.EQUAL):
            initializer = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after variable declaration.")

        return Var(name, initializer)

    # Parses an assignment expression, which consists of an identifier, an equal sign, and an expression
    def assignment(self):
        expr = self.logic_or()

        if self.match(TokenType.EQUAL):
            equals = self.previous()
            value = self.assignment()

            if isinstance(expr, Variable):
                return Assign(expr.name, value)

            # If the left-hand side of the assignment is not a variable, raise an error indicating that the assignment target is invalid.
            raise self.error(equals, "Invalid assignment target.")

        return expr

    # Parses a block of statements enclosed in braces, returning a list of statements.
    def block(self):
        statements = []

        while not self.check(TokenType.RIGHT_BRACE) and not self.is_at_end():
            statements.append(self.declaration())
        self.consume(TokenType.RIGHT_BRACE, "Expect '}' after block.")
        return statements

    # Parses an if statement, which consists of the 'if' keyword, a condition in parentheses, a then branch, and an optional else branch.
    def if_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'if'.")
        condition = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after if condition.")

        then_branch = self.declaration()
        
        else_branch = None

        if self.match(TokenType.ELSE):
            else_branch = self.statement()

        if self.match(TokenType.BREAK):
            return self.break_statement()

        return If(condition, then_branch, else_branch)

    # Parses a logical OR expression, which consists of one or more logical AND expressions separated by the 'or' operator.
    def logic_or(self):
        expr = self.logic_and()

        while self.match(TokenType.OR):
            operator = self.previous()
            right = self.logic_and()
            expr = Logical(expr, operator, right)
        return expr

    # Parses a logical AND expression, which consists of one or more equality expressions separated by the 'and' operator.
    def logic_and(self):
        expr = self.equality()

        while self.match(TokenType.AND):
            operator = self.previous()
            right = self.equality()
            expr = Logical(expr, operator, right)
        return expr

    # Parses a while statement, which consists of the 'while' keyword, a condition in parentheses, and a body.
    def while_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'while'.")
        condition = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after condition.")

        self.loop_depth += 1
        try:
            body = self.statement()
        finally:
            self.loop_depth -= 1

        return While(condition, body)

    # Parses a for statement, which consists of the 'for' keyword, an optional initializer, a condition, an optional increment, and a body.
    def for_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'for'.")
        initializer = None
        if self.match(TokenType.SEMICOLON):
            initializer = None
        elif self.match(TokenType.VAR):
            initializer = self.var_declaration()
        else:
            initializer = self.expression_statement()

        condition = None
        if not self.check(TokenType.SEMICOLON):
            condition = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after loop condition.")

        increment = None
        if not self.check(TokenType.RIGHT_PAREN):
            increment = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after for clauses.")

        self.loop_depth += 1
        try:
            body = self.statement()
        finally:
            self.loop_depth -= 1

        if increment is not None:
            body = Block([body, Expression(increment)])

        if condition is None:
            condition = Literal(True)
        body = While(condition, body)

        if initializer is not None:
            body = Block([initializer, body])

        return body

    # Parses a break statement, which consists of the 'break' keyword and a semicolon.
    def break_statement(self):
        keyword = self.previous()
        self.consume(TokenType.SEMICOLON, "Expect ';' after 'break'.")

        if self.loop_depth == 0:
            raise self.error(keyword, "Cannot use 'break' outside of a loop.")
        return Break(keyword)

    def function_declaration(self):
        name = self.consume(TokenType.IDENTIFIER, "Expect function name.")
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after function name.")
        parameters = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                if len(parameters) >= 255:
                    raise self.error(self.peek(), "Cannot have more than 255 parameters.")
                parameters.append(self.consume(TokenType.IDENTIFIER, "Expect parameter name."))
                if not self.match(TokenType.COMMA):
                    break
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after parameters.")

        self.consume(TokenType.LEFT_BRACE, "Expect '{' before function body.")
        body = self.block()
        return Function(name, parameters, body)

    def parameters(self):
        parameters = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                if len(parameters) >= 255:
                    raise self.error(self.peek(), "Cannot have more than 255 parameters.")
                parameters.append(self.consume(TokenType.IDENTIFIER, "Expect parameter name."))
                if not self.match(TokenType.COMMA):
                    break
        return parameters

    def call(self):
        expr = self.primary()

        while True:
            if self.match(TokenType.LEFT_PAREN):
                expr = self.finish_call(expr)
            else:
                break

        return expr

    def finish_call(self, callee):
        arguments = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                if len(arguments) >= 255:
                    raise self.error(self.peek(), "Cannot have more than 255 arguments.")
                arguments.append(self.expression())
                if not self.match(TokenType.COMMA):
                    break
        paren = self.consume(TokenType.RIGHT_PAREN, "Expect ')' after arguments.")
        return Call(callee, paren, arguments)