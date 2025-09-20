def is_f(value):
    return bool(value)

def equals(v1, v2):
    return v1 == v2

def not_equals(v1, v2):
    return v1 != v2

funcs = {
    "is": {
        "func": is_f,
        "types": ("bool")
    },
    "eq": {
        "func": equals,
        "types": ("string", "string")
    },
    "neq": {
        "func": not_equals,
        "types": ("string", "string")
    }
}