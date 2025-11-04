"""
This module processes a dataset of users and calculates statistics.
"""

import json
import statistics


def load_dataset(file):
    with open(file) as f:  # Use context manager for file handling
        data = json.load(f)
    return data


def avg_age(data):
    total = sum(d['age'] for d in data)  # Simplified calculation
    return total / len(data) if data else 0  # Avoid division by zero


def find_oldest(data):
    if not data:
        return None, None  # Handle empty dataset
    oldest_user = max(data, key=lambda user: user['age'])  # Find oldest user
    return oldest_user['name'], oldest_user['age']


def calc_std_dev(data):
    if len(data) < 2:
        return 0.0  # Handle insufficient data for standard deviation
    ages = [user['age'] for user in data]  # Use list comprehension
    return statistics.stdev(ages)


def print_summary(data):
    average_age = avg_age(data)
    print("Average age: ", average_age)
    name, age = find_oldest(data)
    if name:  # Check if a user was found
        print("Oldest user: ", name, "with age", age)
    else:
        print("No users found")
    print("Standard Deviation: ", calc_std_dev(data))


def main():
    path = "user_data.json"
    dataset = load_dataset(path)
    print_summary(dataset)
    print("Average age including oldest: ", avg_age(dataset))  # Fixed string + float issue


main()