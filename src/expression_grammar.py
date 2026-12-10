# AST classes for expressions in the CN language
class Expr:
    def accept(self, visitor):
        raise NotImplementedError()
    
class Literal(Expr):
        def __init__(self, value):
            self.value = value
        def accept(self, visitor):
            return visitor.visit_literal_expr(self)

class Binary(Expr):
    def __init__(self, left_expr, operator, right_expr):
        self.left = left_expr
        self.operator = operator
        self.right = right_expr
    def accept(self, visitor):
        return visitor.visit_binary_expr(self)

class Unary(Expr):
    def __init__(self, operator, right_expr):
        self.operator = operator
        self.right = right_expr
    def accept(self, visitor):
        return visitor.visit_unary_expr(self)

class Grouping(Expr):
    def __init__(self, expression):
        self.expression = expression
    def accept(self, visitor):
        return visitor.visit_grouping_expr(self)

class Stmt:
    def accept(self, visitor):
        raise NotImplementedError()

class Expression(Stmt):
    def __init__(self, expression):
        self.expression = expression
    def accept(self, visitor):
        return visitor.visit_expression_stmt(self)

class Print(Stmt):
    def __init__(self, expression):
        self.expression = expression
    def accept(self, visitor):
        return visitor.visit_print_stmt(self)

class Var(Stmt):
    def __init__(self, name, initializer):
        self.name = name
        self.initializer = initializer
    def accept(self, visitor):
        return visitor.visit_var_stmt(self)

class Variable(Expr):
    def __init__(self, name):
        self.name  = name
    def accept(self, visitor):
        return visitor.visit_variable_expr(self)

class Assign(Expression):
    def __init__(self, name, value):
        self.name = name
        self.value = value
    def accept(self, visitor):
        return visitor.visit_assign_expr(self)

class Block(Stmt):  
    def __init__(self, statements):
        self.statements = statements
    def accept(self, visitor):
        return visitor.visit_block_stmt(self)

class If(Stmt):
    def __init__(self, condition, then_branch, else_branch):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch
    def accept(self, visitor):
        return visitor.visit_if_stmt(self)
    
class Logical(Expr):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right
    def accept(self, visitor):
        return visitor.visit_logical_expr(self)
    
class While(Stmt):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body
    def accept(self, visitor):
        return visitor.visit_while_stmt(self)

class Break(Stmt):
    def __init__(self, keyword):
        self.keyword = keyword
    def accept(self, visitor):
        return visitor.visit_break_stmt(self)

class Function(Stmt):
    def __init__(self, name, params, body):
        self.name = name
        self.params = params
        self.body = body
    def accept(self, visitor):
        return visitor.visit_function_stmt(self)

class Call(Expr):
    def __init__(self, callee, paren, arguments):
        self.callee = callee
        self.paren = paren
        self.arguments = arguments
    def accept(self, visitor):
        return visitor.visit_call_expr(self)

class Return(Stmt):
    def __init__(self, keyword, value):
        self.keyword = keyword
        self.value = value
    def accept(self, visitor):
        return visitor.visit_return_stmt(self)