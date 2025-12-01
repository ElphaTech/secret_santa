import random
import string
import json

words = [
    "Tinsel", "Bauble", "Mistletoe", "Sleigh", "Reindeer", "Snowflake", "Holly", "Stocking",
    "Chimney", "Wreath", "Nutcracker", "Gingerbread", "Candycane", "Snowman", "Starlight",
    "Icicle", "Snowfall", "Fireplace", "Eggnog", "Poinsettia", "Rudolph", "Frosty", "Grinch",
    "Scrooge", "Elves", "Krampus", "Blitzen", "Dasher", "Comet", "Vixen", "Cupid", "Donner",
    "Prancer", "Jolly", "Cozy", "Merry", "Twinkly", "Snowy", "Festive", "Sparkling", "Glowing",
    "Wintry", "Fruitcake", "Shortbread", "Mincepie", "Sugarcookie", "Hotcocoa", "Mulledwine",
    "Northpole", "Workshop", "Midnightmass", "Winterwonder", "Snowscape", "Yulelog"
]


def genPassword() -> str:
    w1, w2 = random.sample(words, 2)
    digits = ''.join(random.choices(string.digits, k=2))
    if digits == '67':
        digits = '76'

    return f"{w1}{w2}{digits}"


def getNames() -> list:
    names = []
    print("Input names of participants below. Submit blank answer to end.")
    while True:
        name = input("> ").strip()
        if name:
            names.append(name)
        else:
            return names


def generate_single_cycle(names):
    if len(names) < 3:
        raise ValueError("Need at least 3 players for a proper loop.")

    names = names[:]               # copy
    random.shuffle(names)          # randomize order

    assignment = {}
    for i in range(len(names)):
        giver = names[i]
        # next person, looping back to start
        receiver = names[(i + 1) % len(names)]
        assignment[giver] = receiver

    return assignment


if __name__ == "__main__":
    names = getNames()
    assignments = generate_single_cycle(names)

    user_data = {
        'credentials': {},
        'targets': assignments,
        'wishlists': {}
    }

    for name in names:
        user_data['credentials'][name] = genPassword()
        user_data['wishlists'][name] = ''

        # Print Creds
        print()
        print(f'Username: {name}')
        print(f'Password: {user_data["credentials"][name]}')

    # Export
    with open('user_data.json', 'w') as f:
        json.dump(user_data, f, indent=4)
