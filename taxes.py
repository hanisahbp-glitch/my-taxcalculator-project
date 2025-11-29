import csv
import os

#function.py

def verify_user(ic_number: str, password: str) -> bool:
    """Verify if IC is valid and password matches last 4 digits."""
    if not ic_number.isdigit():
        return False
    if len(ic_number) != 12:
        return False
    return ic_number[-4:] == password

def calculate_tax(income: float, tax_relief: float) -> float:
    """Calculate progressive Malaysian tax (YA 2024/2025)."""
    try:
        income = float(income)
        tax_relief = float(tax_relief)
    except ValueError:
        raise ValueError("Income and tax relief must be numbers.")

    chargeable = max(0.0, income - tax_relief)

    # Progressive tax brackets (from LHDN official)
    brackets = [
        (5000, 0.00),
        (20000, 0.01),
        (35000, 0.03),
        (50000, 0.06),
        (70000, 0.11),
        (100000, 0.19),
        (400000, 0.25),
        (600000, 0.26),
        (2000000, 0.28),
        (float('inf'), 0.30)
    ]

    prev = 0.0
    tax = 0.0
    for upper, rate in brackets:
        if chargeable <= prev:
            break
        taxable = min(chargeable, upper) - prev
        tax += taxable * rate
        prev = upper

    return round(tax, 2)

def save_to_csv(data: dict, filename: str):
    """Save one record to CSV file."""
    file_exists = os.path.exists(filename)
    with open(filename, mode='a', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=data.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(data)

def read_from_csv(filename: str):
    """Read data from CSV and return a list of dictionaries."""
    if not os.path.exists(filename):
        return None
    with open(filename, mode='r', newline='') as file:
        reader = csv.DictReader(file)
        return list(reader)
    
# main.py

USERS_FILE = 'users.csv'
RECORDS_FILE = 'tax_records.csv'

def register_user():
    print("=== Registration ===")
    user_id = input("Enter user ID: ").strip()
    ic = input("Enter IC number: ").strip()

    if len(ic) != 12 or not ic.isdigit():
        print("IC must be exactly 12 digits and numbers only.")
        return None

    user_data = {'user_id': user_id, 'ic_number': ic}
    file_exists = os.path.exists(USERS_FILE)

    with open(USERS_FILE, mode='a', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=user_data.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(user_data)

    print("Registration successful! Password = last 4 digits of IC.")
    return user_id, ic

def login_user():
    print("=== Login ===")
    user_id = input("Enter user ID: ").strip()
    password = input("Enter password (last 4 digits of IC): ").strip()

    if not os.path.exists(USERS_FILE):
        print("No users registered yet.")
        return None, None

    with open(USERS_FILE, mode='r', newline='') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row['user_id'] == user_id:
                ic_number = row['ic_number']
                if verify_user(ic_number, password):
                    print("Login successful!")
                    return user_id, ic_number
                else:
                    print("Invalid password.")
                    return None, None

    print("User not found.")
    return None, None

def main_menu():
    while True:
        print("\n--- Malaysian Tax Input Program ---")
        print("\nChoose an option below:")
        print("  Login:        L")
        print("  Register:     R")
        print("  View Records: V")
        print("  Quit:         Q")
        choice = input("\nEnter your choice: ").strip().upper()

        if choice == 'R':
            register_user()

        elif choice == 'L':
            user_id, ic = login_user()
            if user_id:
                try:
                    income = float(input("Enter annual income (RM): ").strip())
                    relief = float(input("Enter total tax relief (RM): ").strip())
                except ValueError:
                    print("Income and relief must be numbers.")
                    continue

                tax = calculate_tax(income, relief)
                chargeable = max(0, income - relief)
                print(f"\nChargeable Income: RM{chargeable:,.2f}")
                print(f"Tax Payable: RM{tax:,.2f}")

                record = {
                    'user_id': user_id,
                    'ic_number': ic,
                    'income': income,
                    'tax_relief': relief,
                    'tax_payable': tax
                }
                save_to_csv(record, RECORDS_FILE)
                print("Record saved to", RECORDS_FILE)

        elif choice == 'V':
            records = read_from_csv(RECORDS_FILE)
            if not records:
                print("No tax records found.")
            else:
                print("\n--- Tax Records ---")
                for r in records:
                    print(f"{r['user_id']}\t{r['ic_number']}\tRM{r['income']}\tRelief: RM{r['tax_relief']}\tTax: RM{r['tax_payable']}")

        elif choice == 'Q':
            print("Goodbye! Thank you for using Malaysian Tax Input Program.")
            break

        else:
            print("Invalid choice, please try again.")

# run program

if __name__ == "__main__":
    main_menu()