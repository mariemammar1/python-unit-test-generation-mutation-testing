def add(left, right):
    return left + right

def divide(left, right):
    if right == 0:
        raise ValueError("division by zero")
    return left / right
