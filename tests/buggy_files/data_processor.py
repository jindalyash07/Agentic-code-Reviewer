"""
This module processes a dataset of users and calculates statistics.
"""

import json
import statistics


def load_dataset(file):
    f = open(file)
    data = json.load(f)
    f.close
    return data


def avg_age(data):
    total = 0
    for d in data:
        total += d['age']
    return total / len(data)


def find_oldest(data):
    oldest = data[0]['age']
    name = None
    for user in data:
        if user['age'] > oldest:
            oldest = user['age']
            name = user['name']
    return name, oldest


def calc_std_dev(data):
    ages = []
    for i in range(len(data) + 1):  # ❌ will cause IndexError
        ages.append(data[i]['age'])
    return statistics.stdev(ages)


def print_summary(data):
    print("Average age: ", avg_age(data))
    name, age = find_oldest(data)
    print("Oldest user: ", name, "with age", age)
    print("Standard Deviation: ", calc_std_dev(data))


def main():
    path = "user_data.json"
    dataset = load_dataset(path)
    print_summary(dataset)
    print("Average age including oldest: " + avg_age(dataset))  # ❌ string + float error


main()
