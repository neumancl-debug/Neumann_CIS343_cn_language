from Environment import Environment

class Callable:

    def arity(self):
        """Return the number of parameters."""
        raise NotImplementedError

    def call(self, evaluator, arguments):
        """Execute the callable with the given arguments."""
        raise NotImplementedError

class CN_Function(Callable):
    """Represents a user-defined function at runtime."""

    def __init__(self, declaration, closure):
        self.declaration = declaration
        self.closure = closure

    def arity(self):
        """Return the number of parameters."""
        return len(self.declaration.params)

    def call(self, evaluator, arguments, paren):
        environment = Environment(self.closure)
        
        for i in range(len(self.declaration.params)):
            environment.define(self.declaration.params[i].lexeme, arguments[i])

        try:
            evaluator.execute_block(self.declaration.body, environment)
        except ReturnException as return_value:
            return return_value.value
        return None

    def __str__(self):
        """Return a readable function name."""
        return f"<fn {self.declaration.name.lexeme}>"
        return f"<fn {self.declaration.name.lexeme}>"

class ReturnException(Exception):
    def __init__(self, value):
        self.value = value
