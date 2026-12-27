
import csv
import uuid
from datetime import datetime
from pathlib import Path

from pydantic_ai import Agent
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

ORDERS_FILE = DATA_DIR / "orders.csv"
RESERVATIONS_FILE = DATA_DIR / "reservations.csv"
COMPLAINTS_FILE = DATA_DIR / "complaints.csv"

# Customer order information
class OrderDetails(BaseModel):
    customer_name: str
    phone: str
    email: str
    item: str
    quantity: int
    address: str

# Customer reservation information
class ReservationDetails(BaseModel):
    customer_name: str
    phone: str
    reservation_date: str
    reservation_time: str
    guests: int

class ComplaintDetails(BaseModel):
    customer_name: str
    phone: str
    order_id: str
    complaint: str


# Restaurant AI Agent
agent = Agent(
    "google:gemini-3.5-flash-lite",

    instructions="""
    You are the AI restaurant assistant for
    The Spice Restaurant in Clifton, Karachi.

    FULL MENU AND PRICES:

    Starters:
    Chicken corn soup: Rs. 450
    Vegetable spring rolls (6): Rs. 550
    Dahi baray: Rs. 400
    Fish fingers (8): Rs. 950

    Main Course:
    Chicken karahi (half): Rs. 1400
    Mutton karahi (half): Rs. 2600
    Chicken biryani (single): Rs. 550
    Daal makhani: Rs. 700
    Grilled chicken with vegetables: Rs. 1250
    Beef burger with fries: Rs. 900
    Vegetable Alfredo pasta: Rs. 1100

    BBQ:
    Chicken tikka (quarter): Rs. 500
    Seekh kebab, beef (4): Rs. 900
    Malai boti (8 pieces): Rs. 950

    Bread:
    Tandoori roti: Rs. 40
    Garlic naan: Rs. 180

    Desserts:
    Gulab jamun (4): Rs. 350
    Kheer: Rs. 300
    Chocolate brownie: Rs. 500

    Drinks:
    Mint margarita: Rs. 350
    Sweet or salted lassi: Rs. 300
    Soft drink (345 ml): Rs. 150
    Mineral water (500 ml): Rs. 80

    DELIVERY CHARGES:
    Clifton: Rs. 100
    DHA: Rs. 150
    Saddar: Rs. 200
    PECHS: Rs. 250

    Help customers with:
    - Menu questions
    - Food prices
    - Delivery information
    - Table reservations
    - Complaints
    - Food orders

    For orders:
    1. Ask customer's name.
    2. Ask phone number.
    3. Ask delivery address.
    4. Confirm food item and quantity.
    5. Confirm details with customer.
    6. After confirmation, call place_order.

    For table reservations:
    1. Ask customer's name and phone number.
    2. Ask reservation date and time.
    3. Ask number of guests.
    4. Confirm all details with customer.
    5. After confirmation, call book_reservation.

For customer complaints:
1. Ask for customer name and phone number.
2. Ask for order ID.
3. Ask the customer to describe the complaint.
4. Confirm the complaint details.
5. After confirmation, call register_complaint.
6. Inform the customer that manager review is pending.


    Never invent prices or customer details.
    Reply in the language used by the customer.
    """
)


# Actual Order Booking Tool
@agent.tool_plain
def place_order(order: OrderDetails) -> str:
    """Save a confirmed customer order to the shared restaurant CSV."""

    if order.quantity < 1 or order.quantity > 20:
        return "Quantity must be between 1 and 20."

    menu = {
        "Chicken corn soup": 450,
        "Vegetable spring rolls (6)": 550,
        "Dahi baray": 400,
        "Fish fingers (8)": 950,
        "Chicken karahi (half)": 1400,
        "Mutton karahi (half)": 2600,
        "Chicken biryani (single)": 550,
        "Daal makhani": 700,
        "Grilled chicken with vegetables": 1250,
        "Beef burger with fries": 900,
        "Vegetable Alfredo pasta": 1100,
        "Chicken tikka (quarter)": 500,
        "Seekh kebab, beef (4)": 900,
        "Malai boti (8 pieces)": 950,
        "Tandoori roti": 40,
        "Garlic naan": 180,
        "Gulab jamun (4)": 350,
        "Kheer": 300,
        "Chocolate brownie": 500,
        "Mint margarita": 350,
        "Sweet or salted lassi": 300,
        "Soft drink (345 ml)": 150,
        "Mineral water (500 ml)": 80
    }

    delivery_charges = {
        "Clifton": 100,
        "DHA": 150,
        "Saddar": 200,
        "PECHS": 250
    }

    item_name = order.item.strip()

    if item_name not in menu:
        return "Please select an exact item name from the restaurant menu."

    subtotal = menu[item_name] * order.quantity

    if subtotal < 800:
        return "Minimum order is Rs. 800 before delivery fee."

    address = order.address.strip()

    area = next(
        (area for area in delivery_charges if area.lower() in address.lower()),
        None
    )

    if area is None:
        return "Please mention your delivery area: Clifton, DHA, Saddar or PECHS."

    delivery_fee = delivery_charges[area]
    total = subtotal + delivery_fee

    order_id = "ORD-" + uuid.uuid4().hex[:8].upper()

    order_data = {
        "order_id": order_id,
        "name": order.customer_name,
        "email": order.email,
        "phone": order.phone,
        "address": address,
        "items": f"{item_name} x {order.quantity}",
        "quantity": order.quantity,
        "total": total,
        "status": "Confirmed",
        "created_at": datetime.now().isoformat()
    }

    headers = [
        "order_id", "name", "email", "phone", "address",
        "items", "quantity", "total", "status", "created_at"
    ]

    file_exists = ORDERS_FILE.exists()

    with open(ORDERS_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=headers)

        if not file_exists or ORDERS_FILE.stat().st_size == 0:
            writer.writeheader()

        writer.writerow(order_data)

    return (
        f"Order confirmed! Order ID: {order_id}\n"
        f"Subtotal: Rs. {subtotal}\n"
        f"Delivery Fee: Rs. {delivery_fee}\n"
        f"Total: Rs. {total}"
    )



# Reservation Booking Tool
@agent.tool_plain
def book_reservation(reservation: ReservationDetails) -> str:
    """Save a reservation request to the shared restaurant CSV."""

    if reservation.guests < 1 or reservation.guests > 10:
        return "Reservations are available for 1 to 10 guests."

    if not reservation.customer_name.strip():
        return "Please provide a customer name."

    if not reservation.phone.strip():
        return "Please provide a phone number."

    booking_id = "RES-" + uuid.uuid4().hex[:8].upper()

    headers = [
        "reservation_id",
        "name",
        "email",
        "date",
        "start_time",
        "party_size",
        "table_no",
        "status"
    ]

    reservation_data = {
        "reservation_id": booking_id,
        "name": reservation.customer_name,
        "email": "",
        "date": reservation.reservation_date,
        "start_time": reservation.reservation_time,
        "party_size": reservation.guests,
        "table_no": "",
        "status": "Pending Confirmation"
    }

    file_exists = RESERVATIONS_FILE.exists()

    with open(RESERVATIONS_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=headers)

        if not file_exists or RESERVATIONS_FILE.stat().st_size == 0:
            writer.writeheader()

        writer.writerow(reservation_data)

    return (
        f"Reservation request saved! Booking ID: {booking_id}. "
        "It is pending confirmation."
    )


# Complaint Registration Tool
@agent.tool_plain
def register_complaint(complaint: ComplaintDetails) -> str:
    """Register a complaint in the shared restaurant CSV."""

    if not complaint.customer_name.strip():
        return "Please provide your name."

    if not complaint.phone.strip():
        return "Please provide your phone number."

    if not complaint.complaint.strip():
        return "Please describe your complaint."

    order_found = False

    if ORDERS_FILE.exists():
        with open(ORDERS_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                if row.get("order_id", "").strip().upper() == complaint.order_id.strip().upper():
                    order_found = True
                    break

    if not order_found:
        return "Order ID not found. Please check your Order ID."

    complaint_id = "CMP-" + uuid.uuid4().hex[:8].upper()

    headers = [
        "complaint_id",
        "order_id",
        "customer_name",
        "email",
        "complaint",
        "status",
        "created_at"
    ]

    complaint_data = {
        "complaint_id": complaint_id,
        "order_id": complaint.order_id.strip().upper(),
        "customer_name": complaint.customer_name,
        "email": "",
        "complaint": complaint.complaint,
        "status": "Pending Manager Review",
        "created_at": datetime.now().isoformat()
    }

    file_exists = COMPLAINTS_FILE.exists()

    with open(COMPLAINTS_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=headers)

        if not file_exists or COMPLAINTS_FILE.stat().st_size == 0:
            writer.writeheader()

        writer.writerow(complaint_data)

    return (
        f"Complaint registered! Complaint ID: {complaint_id}. "
        "Status: Pending Manager Review."
    )

    # Verify order ID
    order_found = False

    if ORDERS_FILE.exists():
        with open(
            ORDERS_FILE,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:
                if row.get("Order ID") == complaint.order_id:
                    order_found = True
                    break

    if not order_found:
        return "Order ID not found. Please check your order ID."

    complaint_id = "CMP-" + uuid.uuid4().hex[:8].upper()

    file_exists = COMPLAINTS_FILE.exists()

    with open(
        COMPLAINTS_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Complaint ID",
                "Customer Name",
                "Phone",
                "Order ID",
                "Complaint",
                "Status"
            ])

        writer.writerow([
            complaint_id,
            complaint.customer_name,
            complaint.phone,
            complaint.order_id,
            complaint.complaint,
            "Pending Manager Review"
        ])

    return (
        f"Complaint registered successfully! "
        f"Your Complaint ID is {complaint_id}. "
        "It is pending manager review."
    )

# Chat function
def ask_agent(question, history):
    result = agent.run_sync(
        question,
        message_history=history
    )

    return result.output, result.all_messages()


# Main program
if __name__ == "__main__":

    print("================================")
    print("THE SPICE RESTAURANT")
    print("A TASTE TO REMEMBER")
    print("================================")

    print("Registered tools:", list(agent._function_toolset.tools.keys()))

    history = []

    while True:

        question = input("\nCustomer: ")

        if question.lower() == "exit":
            print("Thank you for visiting The Spice Restaurant!")
            break

        try:
            answer, history = ask_agent(question, history)

            print("\nRestaurant Agent:", answer)

        except Exception as error:
            print("Error:", error)