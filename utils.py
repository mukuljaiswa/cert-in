import csv, random, time, string

# CSV Reader for cyclic credentials
def read_csv(file_path):
    with open(file_path, newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        return list(reader)

def get_cyclic_user(users_list, index):
    return users_list[index % len(users_list)]

# Dynamic data generators
def generate_fullname():
    first_names = ["Ain", "Beta", "Cyber", "Hydro", "Mukul", "Zen", "Nova", "Echo"]
    last_names = ["Admin", "Tester", "Manager", "Builder", "Chief", "Creator"]
    return f"{random.choice(first_names)} {random.choice(last_names)}"

def generate_email():
    timestamp = str(int(time.time() * 1000))
    random_char = random.choice(string.ascii_lowercase)
    return f"user{timestamp}{random_char}@yopmail.com"

def generate_mobile():
    start_digit = random.choice(["9", "8", "7", "6"])
    remaining = ''.join(random.choices(string.digits, k=9))
    return start_digit + remaining
