from Static.lexer import run

# Test the lexer
code = "==="
tokens, errors = run("test", code)
print("Tokens:", tokens)
print("Errors:", errors)