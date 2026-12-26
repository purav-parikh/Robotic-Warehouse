#!/usr/bin/env python3

import csv
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from time import sleep

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.append(str(SCRIPT_DIR.parent))




USERS_FILE = SCRIPT_DIR / "users.csv"
PRODUCTS_FILE = SCRIPT_DIR / "products.csv"
ORDERS_FILE = SCRIPT_DIR / "orders.csv"
GRIPPER_IMPLEMENTATION = 1
START_POSITION = [0.4160902892378618, -0.00031921525087983554, 0.4881572486479919]
TAX_RATE = Decimal("0.13")
CENT = Decimal("0.01")

# Base, elbow, shoulder, and final gripper command for each shared approach.
APPROACH = {
    "sponge": (20, -20, 47, -180),
    "bottle": (12, -20, 47, -180),
    "rook": (6.5, -20, 52, -25),
    "witchhat": (-8, -20, 53, -55),
    "d12": (-1, -15, 52, -25),
    "bowl": (-15, -20, 51.7, -55),
}


def read_rows(path, allow_missing=False):
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            return list(csv.reader(file))
    except FileNotFoundError:
        if allow_missing:
            return []
        raise


def append_row(path, row):
    with path.open("a", encoding="utf-8", newline="") as file:
        csv.writer(file).writerow(row)


def lookup_products(scan):
    if not scan:
        return []

    catalog = [row for row in read_rows(PRODUCTS_FILE) if len(row) == 2]
    products = []

    for scanned_name in scan.split():
        found = False
        for name, price in catalog:
            if name.strip().lower() == scanned_name.lower():
                products.append((name.strip(), Decimal(price.strip())))
                found = True
        if not found:
            print(f"Warning: {scanned_name} is not in products.csv.")

    return products


def pack_products(arm, products):
    unsupported = [name for name, _ in products if name.lower() not in APPROACH]
    if unsupported:
        print("Order skipped. No packing routine for " + ", ".join(unsupported) + ".")
        return False

    for product_name, _ in products:
        name = product_name.lower()
        base, elbow, shoulder, gripper = APPROACH[name]
        print("Packing", product_name)

        arm.rotate_gripper(180)
        arm.rotate_base(base)
        arm.rotate_elbow(elbow)
        arm.rotate_shoulder(shoulder)
        sleep(2)
        arm.rotate_gripper(gripper)

        if name == "sponge":
            arm.rotate_shoulder(-46)
            arm.rotate_elbow(20)
            arm.rotate_base(-100)
            arm.rotate_elbow(20)
            arm.rotate_gripper(180)
            sleep(2)
        elif name == "witchhat":
            sleep(2)
            arm.rotate_elbow(20)
            arm.rotate_shoulder(-52)
            arm.rotate_base(-80)
            arm.rotate_elbow(30)
            arm.rotate_gripper(180)
            sleep(2)

        arm.home()
        sleep(1)

    return True


def saved_orders(userid=None):
    orders = []
    for row in read_rows(ORDERS_FILE, allow_missing=True):
        if len(row) == 3 and (userid is None or row[0] == userid):
            customer, items, total = row
            orders.append((customer, items, Decimal(total)))
    return orders


def print_heading(title):
    print("=" * 40)
    print(title)
    print("=" * 40)


def complete_order(userid, products):
    subtotal = sum((price for _, price in products), Decimal("0.00"))
    tax = (subtotal * TAX_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    total = subtotal + tax
    items = " ".join(name for name, _ in products)

    print_heading("INVOICE")
    print("Customer:", userid)
    print("-" * 40)
    for name, price in products:
        print(f"{name} ${price:.2f}")
    print("-" * 40)
    print(f"Subtotal: ${subtotal:.2f}")
    print(f"HST (13%): ${tax:.2f}")
    print(f"Total: ${total:.2f}")

    append_row(ORDERS_FILE, [userid, items, f"{total:.2f}"])
    orders = saved_orders(userid)
    print(f"Orders so far: {len(orders)}")
    print(f"Total spent: ${sum(total for _, _, total in orders):.2f}")
    print()


def customer_summary(userid):
    orders = saved_orders(userid)
    print_heading("CUSTOMER SUMMARY")
    print("Customer:", userid)
    if not orders:
        print("No orders found.")
    for number, (_, items, total) in enumerate(orders, start=1):
        print(f"Order {number}: {items} - ${total:.2f}")
    print(f"Total orders: {len(orders)}")
    print(f"Total spend: ${sum(total for _, _, total in orders):.2f}")


def overall_summary():
    orders = saved_orders()
    print_heading("OVERALL ORDER SUMMARY")
    if not orders:
        print("No orders yet.")
    for number, (userid, items, total) in enumerate(orders, start=1):
        print(f"Order {number} - {userid}: {items} - ${total:.2f}")
    print(f"Total orders: {len(orders)}")
    print(f"Total items recorded: {sum(len(items.split()) for _, items, _ in orders)}")
    print(f"Total collected: ${sum(total for _, _, total in orders):.2f}")


def hardware():
    from Common.qarm_interface_wrapper import BarcodeScanner, QArmInterface
    if not PRODUCTS_FILE.is_file():
        print(f"Place products.csv next to {Path(__file__).name} before running the program.")
        return

    arm = QArmInterface(GRIPPER_IMPLEMENTATION)
    try:
        arm.set_arm_position(START_POSITION)
        print("Welcome to the warehouse order system!")
        
        userid = "demo"

        while True:
            print("Please scan the order barcode now...")
            scan = BarcodeScanner.scan_barcode()
            print("Scanned:", scan)
            products = lookup_products(scan)

            if not products:
                print("No valid products in this order.")
            elif pack_products(arm, products):
                complete_order(userid, products)

            if input("Process another order? (y/n) ").strip().lower() != "y":
                break

        customer_summary(userid)
        overall_summary()
        print(f"Thank you for using the warehouse order system, {userid}. Goodbye!")
    finally:
        arm.end_arm_connection()


if __name__ == "__main__":
    if "--hardware" in sys.argv:
        hardware()
    else:
        from unittest.mock import Mock, patch
        arm = Mock()
        products = lookup_products("sponge witchhat")
        with patch(__name__ + ".sleep"):
            if products and pack_products(arm, products):
                print(len(arm.method_calls), "simulated arm commands")
                complete_order("demo", products)
                customer_summary("demo")
