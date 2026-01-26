# DSArv Compatible Code (Standard Assignment)

# 1. Variable Declarations
# Use simple assignment instead of ": int" or "int x"
count = 10
velocity = 9.81
message = "System Ready"

# 2. Data Structure Initialization
values = [1, 2, 3, 4]

# 3. Logic
while count > 0:
    count -= 1
    velocity = velocity * 2.0
    
    if count == 5:
        print(message)
    else:
        print("Processing...")