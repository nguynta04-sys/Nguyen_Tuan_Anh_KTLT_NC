from flask import Flask, render_template, request

app = Flask(__name__)

# =========================
# KIỂM TRA BIỂU THỨC
# =========================
def is_valid(expression):
    stack = []
    for ch in expression:
        if ch == '(':
            stack.append(ch)
        elif ch == ')':
            if not stack:
                return False
            stack.pop()
    return len(stack) == 0


# =========================
# ĐỘ ƯU TIÊN TOÁN TỬ
# =========================
def precedence(op):
    if op in ('+', '-'):
        return 1
    if op in ('*', '/'):
        return 2
    return 0


# =========================
# TÁCH TOKEN (SỐ NHIỀU CHỮ SỐ)
# =========================
def tokenize(expression):
    tokens = []
    num = ''
    for ch in expression:
        if ch.isdigit():
            num += ch
        else:
            if num:
                tokens.append(num)
                num = ''
            if ch in '+-*/()':
                tokens.append(ch)
    if num:
        tokens.append(num)
    return tokens


# =========================
# INFIX → POSTFIX
# =========================
def infix_to_postfix(expression):
    stack = []
    output = []
    tokens = tokenize(expression)

    for token in tokens:
        if token.isdigit():
            output.append(token)
        elif token == '(':
            stack.append(token)
        elif token == ')':
            while stack and stack[-1] != '(':
                output.append(stack.pop())
            stack.pop()
        else:
            while stack and precedence(stack[-1]) >= precedence(token):
                output.append(stack.pop())
            stack.append(token)

    while stack:
        output.append(stack.pop())

    return output


# =========================
# TÍNH POSTFIX (STACK)
# =========================
def evaluate_postfix(postfix):
    stack = []

    for token in postfix:
        if token.isdigit():
            stack.append(float(token))
        else:
            b = stack.pop()
            a = stack.pop()

            if token == '+':
                stack.append(a + b)
            elif token == '-':
                stack.append(a - b)
            elif token == '*':
                stack.append(a * b)
            elif token == '/':
                stack.append(a / b)

    return stack[0]


# =========================
# CÂY BIỂU THỨC
# =========================
class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def build_expression_tree(postfix):
    stack = []

    for token in postfix:
        node = Node(token)

        if token not in '+-*/':
            stack.append(node)
        else:
            node.right = stack.pop()
            node.left = stack.pop()
            stack.append(node)

    return stack[0]


# =========================
# ĐỆ QUY TÍNH CÂY
# =========================
def evaluate_tree(node):
    if node.value.isdigit():
        return float(node.value)

    left_val = evaluate_tree(node.left)
    right_val = evaluate_tree(node.right)

    if node.value == '+':
        return left_val + right_val
    if node.value == '-':
        return left_val - right_val
    if node.value == '*':
        return left_val * right_val
    if node.value == '/':
        return left_val / right_val


# =========================
# ROUTE WEB
# =========================
@app.route("/", methods=["GET", "POST"])
def index():
    result_stack = None
    result_recursive = None
    postfix = None
    expression = ""

    if request.method == "POST":
        expression = request.form["expression"].replace(" ", "")

        if not is_valid(expression):
            result_stack = "Biểu thức không hợp lệ!"
        else:
            postfix = infix_to_postfix(expression)
            result_stack = evaluate_postfix(postfix)

            tree = build_expression_tree(postfix)
            result_recursive = evaluate_tree(tree)

    return render_template("index.html",
                           result_stack=result_stack,
                           result_recursive=result_recursive,
                           postfix=" ".join(postfix) if postfix else "",
                           expression=expression)


if __name__ == "__main__":
    app.run(debug=True)