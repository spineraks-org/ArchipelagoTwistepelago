
import random

spots = ["Red Spot"] * 6 + ["Blue Spot"] * 6 + ["Green Spot"] * 6 + ["Yellow Spot"] * 6

dots = []
limbs = ["Left Foot", "Right Foot", "Left Hand", "Right Hand"]
colors = ["Red", "Blue", "Green", "Yellow"]
for limb in limbs:
    for color in colors:
        dots.append(f"{limb} on {color}")

spots_now = random.sample(spots, 8)
dots_now = random.sample(dots, 8)
list = spots_now + dots_now

def calculate_possible(list):
    spots = [i for i in list if "Spot" in i]
    dots = [i for i in list if "Spot" not in i]
    possible = 0
    for i in dots:
        color = i.split(" on ")[1]
        for s in spots:
            if color in s:
                spots.remove(s)
                possible += 1
                break
    return possible

print(sorted(dots_now))
print(sorted(spots_now))
print(calculate_possible(dots_now + spots_now))