import csv


def read_csv(file_name):
    """
    Read .csv file.
    - file: the .csv file with the full path
    """
    rows = []
    with open(file_name, encoding="utf-8") as file:
        file_reader = csv.reader(file)
        for row in file_reader:
            rows.append(row)
    return rows


cuisines = set()
staff_members = {}              # staff_id -> staff_name
staff_cuisine_links = set()     # (staff_id, cuisine_name)
menu_items = set()              # (item_name, price, cuisine_name)
registrations = set()           # (reg_datetime, member_phone, first, last)
orders = {}                     # order_id -> (order_datetime, payment, card_number, card_type, member_phone, total_price)
order_prep = {}                 # (order_id, item_name, staff_id) -> quantity
# TODO: Create classes or something

for line in read_csv("csv/staff.csv")[1:]:
    staff_id = line[0]
    name = line[1]
    cuisine = line[2]
    cuisines.add(cuisine)
    # Use first seen name for staff_id (assuming consistent)
    staff_members.setdefault(staff_id, name)
    staff_cuisine_links.add((staff_id, cuisine))

for line in read_csv("csv/menu.csv")[1:]:
    item_name = line[0]
    price = line[1]
    cuisine = line[2]
    cuisines.add(cuisine)
    menu_items.add((item_name, price, cuisine))

for line in read_csv("csv/registration.csv")[1:]:
    date = line[0]
    time = line[1]
    phone = line[2]
    firstname = line[3].replace("'", "''")
    lastname = line[4].replace("'", "''")
    reg_datetime = f"{date} {time}"
    registrations.add((reg_datetime, phone, firstname, lastname))

# Process orders
# !IMPORATNT!!! FIRST 100 ROWS ONLY! (? Header included?)
for line in read_csv("csv/order.csv")[1:100]:
    date = line[0]
    time = line[1]
    order_id = line[2]
    payment = line[3]
    card_number = line[4] or None
    card_type = line[5] or None
    item_name = line[6]
    total_price = line[7]
    phone = line[8] or None
    staff_id = line[11]

    order_datetime = f"{date} {time}"

    if order_id not in orders:
        if payment == 'cash':
            card_number = None
            card_type = None
        else:
            if not card_number or not card_type:
                print("Payment is not cash, but no card number or type.")
                exit(-1)
        orders[order_id] = (order_datetime, payment, card_number, card_type, phone, total_price)

    # Add preparation quantities
    key = (order_id, item_name, staff_id)
    order_prep[key] = order_prep.get(key, 0) + 1

with open("data.sql", "w+", encoding="utf-8") as file:
    # Cuisines
    for cuisine in sorted(cuisines):
        file.write(f"INSERT INTO cuisine (cuisine_name) VALUES ('{cuisine}') ON CONFLICT DO NOTHING;\n")
    file.write("\n")

    # Staff
    for staff_id in sorted(staff_members.keys()):
        name = staff_members[staff_id]
        file.write(f"INSERT INTO staff (staff_id, staff_name) VALUES ('{staff_id}', '{name}') ON CONFLICT DO NOTHING;\n")
    file.write("\n")

    # Staff-Cuisine links
    for staff_id, cuisine in sorted(staff_cuisine_links):
        file.write(f"INSERT INTO staff_cuisine (staff_id, cuisine_name) VALUES ('{staff_id}', '{cuisine}') ON CONFLICT DO NOTHING;\n")
    file.write("\n")

    # Menu items
    for item_name, price, cuisine in sorted(menu_items):
        file.write(f"INSERT INTO menu (item_name, price, cuisine_name) VALUES ('{item_name}', {price}, '{cuisine}') ON CONFLICT DO NOTHING;\n")
    file.write("\n")

    # Registrations
    for reg_datetime, phone, firstname, lastname in sorted(registrations):
        file.write(
            "INSERT INTO registration (reg_datetime, member_phone, member_firstname, member_lastname) "
            f"VALUES ('{reg_datetime}', '{phone}', '{firstname}', '{lastname}') ON CONFLICT DO NOTHING;\n"
        )
    file.write("\n")

    # Orders
    for order_id in sorted(orders.keys()):
        order_datetime, payment, card_number, card_type, member_phone, total_price = orders[order_id]
        card_number_sql = f"'{card_number}'" if card_number is not None else 'NULL'
        card_type_sql = f"'{card_type}'" if card_type is not None else 'NULL'
        member_phone_sql = f"'{member_phone}'" if member_phone is not None else 'NULL'
        file.write(
            "INSERT INTO total_order (order_id, order_datetime, payment, card_number, card_type, member_phone, total_price) "
            f"VALUES ('{order_id}', '{order_datetime}', '{payment}', {card_number_sql}, {card_type_sql}, {member_phone_sql}, {total_price}) ON CONFLICT DO NOTHING;\n"
        )
    file.write("\n")

    # Order preparation
    for (order_id, item_name, staff_id), quantity in sorted(order_prep.items()):
        file.write(
            "INSERT INTO order_preparation (parent_order_id, item_name, quantity, staff_id) "
            f"VALUES ('{order_id}', '{item_name}', {quantity}, '{staff_id}') ON CONFLICT DO NOTHING;\n"
        )
    file.write("\n")

    # Proof of insertion
    file.write(
        "SELECT COUNT(*) FROM total_order;"
    )
