# DSArv Test File (Python Compatible)
# This code is valid Python but uses tokens defined in your lexer.

def main():
    # Variable Declarations using Type Hints
    count: int = 10
    velocity: float = 9.81
    message: str = "System Ready"

    # Data Structure Initialization
    values: list = [1, 2, 3, 4]

    # Logic and Arithmetic Operators
    while count > 0:
        count -= 1
        velocity = velocity * 2.0
        
        if count == 5:
            print(message)
        else:
            print("Processing...")

    return 0

if __name__ == "__main__":
    main()