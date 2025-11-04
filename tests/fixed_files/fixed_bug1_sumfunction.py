def calculate_sum(numbers):
    total = 0
    for i in range(len(numbers)):
        total += numbers[i]  # Corrected the operator from =+ to +=
    return total

print(calculate_sum([1, 2, 3]))