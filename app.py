import streamlit as st
import csv
import uuid
from pathlib import Path
from datetime import datetime, timedelta
from agent import ask_agent

st.set_page_config(
    page_title="The Spice Restaurant",
    page_icon="🍽️",
    layout="wide"
)



st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(ellipse at top left, #e9dfc9 0%, transparent 45%),
        linear-gradient(135deg, #f8f4eb, #eee5d5);
    color: #26372c;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102c20, #244b35);
}

section[data-testid="stSidebar"] * {
    color: #fff8e9 !important;
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(135deg, #c58a36, #e0ad59);
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: bold;
    padding: 10px 22px;
    transition: 0.3s;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #a36d23;
    color: white;
    transform: translateY(-2px);
}

div[data-testid="stChatMessage"] {
    background: #fffdf8;
    border: 1px solid #e7dfd1;
    border-radius: 16px;
    padding: 15px;
}

div[data-testid="stForm"] {
    background: #fffdf8;
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #e7dfd1;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 18px;
    border-color: #e5d8c3;
    background: rgba(255, 253, 248, 0.9);
}

h1, h2, h3 {
    color: #183b2b;
}

[data-testid="stSelectbox"] > div > div {
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)



st.markdown("""
<div style="background:linear-gradient(120deg,#102c20,#315c43);padding:55px 20px;border:1px solid #c58a36;border-radius:25px;text-align:center;margin-bottom:35px;box-shadow:0 12px 35px rgba(24,59,43,0.18);">
<p style="color:#e2bb75;letter-spacing:5px;font-size:13px;font-weight:bold;">WELCOME TO</p>
<h1 style="color:#fff8e9;font-size:44px;font-family:Georgia,serif;margin:15px 0;">🍽️ The Spice Restaurant</h1>
<p style="color:#e6c98b;font-size:23px;font-style:italic;">A Taste to Remember</p>
<div style="width:90px;height:2px;background:#c58a36;margin:22px auto;"></div>
<p style="color:#fff8e9;font-size:14px;letter-spacing:1px;">AUTHENTIC FLAVOURS • FRESH INGREDIENTS • MEMORABLE DINING</p>
</div>
""", unsafe_allow_html=True)


st.title("🍽️ The Spice Restaurant")
st.subheader("A Taste to Remember")

# Restaurant menu from assignment PDF
menu = {
    "S1 Chicken corn soup": 450,
    "S2 Vegetable spring rolls (6)": 550,
    "S3 Dahi baray": 400,
    "S4 Fish fingers (8)": 950,
    "M1 Chicken karahi (half)": 1400,
    "M2 Mutton karahi (half)": 2600,
    "M3 Chicken biryani (single)": 550,
    "M4 Daal makhani": 700,
    "M5 Grilled chicken with vegetables": 1250,
    "M6 Beef burger with fries": 900,
    "M7 Vegetable Alfredo pasta": 1100,
    "B1 Chicken tikka (quarter)": 500,
    "B2 Seekh kebab, beef (4)": 900,
    "B3 Malai boti (8 pieces)": 950,
    "R1 Tandoori roti": 40,
    "R2 Garlic naan": 180,
    "D1 Gulab jamun (4)": 350,
    "D2 Kheer": 300,
    "D3 Chocolate brownie": 500,
    "K1 Mint margarita": 350,
    "K2 Sweet or salted lassi": 300,
    "K3 Soft drink (345 ml)": 150,
    "K4 Mineral water (500 ml)": 80
}

delivery_charges = {
    "Clifton": 100,
    "DHA": 150,
    "Saddar": 200,
    "PECHS": 250
}

# ================= AESTHETIC FOOD MENU =================

st.markdown("""
<h2 style="text-align:center;">Explore Our Menu</h2>
<p style="text-align:center; color:#8b795e;">
Discover your favourite flavours at The Spice Restaurant
</p>
""", unsafe_allow_html=True)

categories = {
    "All": list(menu.keys()),
    "Starters": list(menu.keys())[:4],
    "Main Course": list(menu.keys())[4:11],
    "BBQ": list(menu.keys())[11:14],
    "Rice & Bread": list(menu.keys())[14:16],
    "Desserts": list(menu.keys())[16:19],
    "Drinks": list(menu.keys())[19:]
}

selected_category = st.selectbox(
    "Choose Food Category",
    list(categories.keys()),
    key="visual_menu_category"
)

# Food pictures for menu cards
IMAGE_DIR = Path(__file__).parent / "images"

items_to_show = categories[selected_category]

for start in range(0, len(items_to_show), 3):

    row_items = items_to_show[start:start + 3]
    columns = st.columns(3)

    for col, item in zip(columns, row_items):

        item_code = item.split()[0]

        image_path = None

        for extension in [".jpg", ".jpeg", ".png"]:
            possible_path = IMAGE_DIR / f"{item_code}{extension}"

            if possible_path.exists():
                image_path = possible_path
                break

        with col:
            with st.container(border=True):

                if image_path:
                    st.image(str(image_path), use_container_width=True)
                else:
                    st.caption(f"Photo not found: {item_code}")

                st.markdown(f"### {item}")
                st.markdown(f"**Rs. {menu[item]}**")
                st.caption("Freshly prepared with our signature flavours.")

# Chat interface
# ================= KNOWLEDGE BASE CHAT =================

st.header("💬 Restaurant Assistant")

st.write(
    "Ask me about our menu, prices, delivery, "
    "reservations, complaints or restaurant policies."
)

kb_file = Path("data/restaurant_info.txt")


def load_knowledge_base():
    if kb_file.exists():
        return kb_file.read_text(encoding="utf-8")
    return ""


def get_answer(question):
    knowledge = load_knowledge_base()

    if not knowledge:
        return "Restaurant information file is missing."

    q = question.lower()

    if "biryani" in q:
        return "Chicken Biryani (Single) costs Rs. 550."

    elif "karahi" in q:
        return (
            "Chicken Karahi (Half) costs Rs. 1400. "
            "Mutton Karahi (Half) costs Rs. 2600."
        )

    elif "soup" in q:
        return "Chicken Corn Soup costs Rs. 450."

    elif "naan" in q:
        return "Garlic Naan costs Rs. 180."

    elif "burger" in q:
        return "Beef Burger with Fries costs Rs. 900."

    elif "pasta" in q:
        return "Vegetable Alfredo Pasta costs Rs. 1100."

    elif "kebab" in q:
        return "Beef Seekh Kebab (4) costs Rs. 900."

    elif "dessert" in q:
        return (
            "Gulab Jamun costs Rs. 350, Kheer costs Rs. 300, "
            "and Chocolate Brownie costs Rs. 500."
        )

    elif "menu" in q or "food" in q or "price" in q:
        return knowledge.split("DELIVERY POLICY")[0]

    elif any(word in q for word in [
        "delivery", "deliver", "charges", "fee",
        "area", "dha", "clifton", "saddar", "pechs",
        "minimum order", "payment"
    ]):
        parts = knowledge.split("DELIVERY POLICY")
        if len(parts) > 1:
            return "DELIVERY POLICY\n" + parts[1].split(
                "RESERVATION POLICY"
            )[0]

    elif any(word in q for word in [
        "reservation", "reserve", "booking",
        "book table", "table", "guest", "cancel"
    ]):
        parts = knowledge.split("RESERVATION POLICY")
        if len(parts) > 1:
            return "RESERVATION POLICY\n" + parts[1].split(
                "COMPLAINT POLICY"
            )[0]

    elif any(word in q for word in [
        "complaint", "complain", "refund",
        "manager", "order issue"
    ]):
        parts = knowledge.split("COMPLAINT POLICY")
        if len(parts) > 1:
            return "COMPLAINT POLICY\n" + parts[1].split(
                "ALLERGY AND FOOD INFORMATION"
            )[0]

    elif any(word in q for word in [
        "allergy", "allergen", "vegetarian",
        "halal", "ingredient", "food information"
    ]):
        parts = knowledge.split("ALLERGY AND FOOD INFORMATION")
        if len(parts) > 1:
            return "ALLERGY AND FOOD INFORMATION\n" + parts[1].split(
                "GENERAL CUSTOMER SERVICE"
            )[0]

    elif any(word in q for word in [
        "location", "address", "where", "restaurant",
        "timing", "hours", "open", "contact"
    ]):
        return knowledge.split("MENU AND PRICES")[0]

    else:
        return (
            "Sorry, I could not find this information "
            "in our restaurant knowledge base. "
            "Please contact our restaurant manager."
        )


if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent_history" not in st.session_state:
    st.session_state.agent_history = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


question = st.chat_input("Ask about our restaurant...")

if question:
    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user"):
        st.write(question)

    try:
        with st.chat_message("assistant"):
            with st.spinner("Restaurant AI Agent is thinking..."):
                answer, st.session_state.agent_history = ask_agent(
                    question,
                    st.session_state.agent_history
                )

            st.write(answer)

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

    except Exception as error:
        st.error(f"Agent error: {error}")

# Order system
st.divider()
st.header("🛒 Order Food")

st.write("Select your food items and quantities.")

with st.form("order_form"):

    name = st.text_input("Customer Name")
    email = st.text_input("Email Address")
    address = st.text_input("Delivery Address")
    phone = st.text_input("Phone Number")

    area = st.selectbox(
        "Delivery Area",
        list(delivery_charges.keys())
    )

    st.subheader("Select Items")

    quantities = {}

    for item, price in menu.items():
        quantities[item] = st.number_input(
            f"{item} - Rs. {price}",
            min_value=0,
            max_value=20,
            value=0,
            step=1
        )

    confirm = st.checkbox(
        "I confirm my selected items, total and delivery address."
    )

    submit = st.form_submit_button("Confirm Order")

    if submit:

        if not name or not email or not address:
            st.error("Please enter your name, email and address.")

        elif "@" not in email:
            st.error("Please enter a valid email address.")

        else:

            selected_items = []
            subtotal = 0
            total_quantity = 0

            for item, qty in quantities.items():
                if qty > 0:
                    selected_items.append(
                        f"{item} x {qty}"
                    )
                    subtotal += menu[item] * qty
                    total_quantity += qty

            if total_quantity == 0:
                st.error("Please select at least one item.")

            elif subtotal < 800:
                st.error(
                    "Minimum order is Rs. 800 "
                    "before delivery fee."
                )

            elif not confirm:
                st.error("Please confirm your order first.")

            else:
                delivery_fee = delivery_charges[area]
                total = subtotal + delivery_fee

                order_id = "ORD-" + uuid.uuid4().hex[:8].upper()

                order_data = {
                    "order_id": order_id,
                    "name": name,
                    "email": email,
                    "phone": phone,
                    "address": address,
                    "items": "; ".join(selected_items),
                    "quantity": total_quantity,
                    "total": total,
                    "status": "Confirmed",
                    "created_at": datetime.now().isoformat()
                }

                file_path = Path("data/orders.csv")

                with open(
                    file_path,
                    "a",
                    newline="",
                    encoding="utf-8"
                ) as file:

                    writer = csv.DictWriter(
                        file,
                        fieldnames=order_data.keys()
                    )

                    if file.tell() == 0:
                        writer.writeheader()

                    writer.writerow(order_data)

                st.success("Your order has been confirmed!")

                st.write("Order ID:", order_id)
                st.write("Subtotal: Rs.", subtotal)
                st.write("Delivery Fee: Rs.", delivery_fee)
                st.write("Total: Rs.", total)
                st.write("Status: Confirmed")







# ================= RESERVATION SYSTEM =================

reservation_file = Path("data/reservations.csv")

tables = {
    1: 2, 2: 2, 3: 2,
    4: 4, 5: 4, 6: 4, 7: 4,
    8: 6, 9: 6,
    10: 10
}

reservation_file.parent.mkdir(parents=True, exist_ok=True)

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

# Create CSV if it does not exist
if not reservation_file.exists():
    with open(reservation_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)

st.subheader("Book a Table")

name = st.text_input("Your Name", key="res_name")
email = st.text_input("Your Email", key="res_email")

booking_date = st.date_input(
    "Booking Date",
    min_value=datetime.today().date(),
    max_value=datetime.today().date() + timedelta(days=30),
    key="res_date"
)

# Friday opening time is 2 PM, other days 12 PM
if booking_date.weekday() == 4:
    opening_hour = 14
else:
    opening_hour = 12

booking_time = st.time_input(
    "Booking Time",
    value=datetime.strptime(f"{opening_hour}:00", "%H:%M").time(),
    key="res_time"
)

party_size = st.number_input(
    "Number of Guests",
    min_value=1,
    max_value=10,
    step=1,
    key="res_party"
)

if st.button("Confirm Reservation", key="confirm_reservation"):

    if not name.strip() or not email.strip():
        st.error("Please enter your name and email.")

    elif "@" not in email:
        st.error("Please enter a valid email address.")

    elif booking_time.hour < opening_hour:
        st.error("Restaurant is not open at this time.")

    elif booking_time.hour > 21 or (
        booking_time.hour == 21 and booking_time.minute > 30
    ):
        st.error("Reservations are allowed only until 9:30 PM.")

    else:
        start_minutes = booking_time.hour * 60 + booking_time.minute
        end_minutes = start_minutes + 90

        available_tables = [
            table_no
            for table_no, seats in tables.items()
            if seats >= party_size
        ]

        # Read and validate existing reservation records
        with open(reservation_file, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            if reader.fieldnames != headers:
                st.error(
                    "reservations.csv header is incorrect. "
                    "Please fix the CSV file before booking."
                )
                st.stop()

            existing_reservations = list(reader)

        chosen_table = None

        # Check smallest suitable tables first
        for table_no in sorted(available_tables, key=lambda t: tables[t]):

            conflict = False

            for reservation in existing_reservations:

                # Ignore cancelled bookings
                if reservation["status"].strip().lower() != "confirmed":
                    continue

                # Only check reservations on the selected date
                if reservation["date"].strip() != booking_date.strftime("%Y-%m-%d"):
                    continue

                # Only check the same table
                if reservation["table_no"].strip() != str(table_no):
                    continue

                # Read old reservation time
                old_start = datetime.strptime(
                    reservation["start_time"].strip(),
                    "%H:%M"
                )

                old_start_minutes = old_start.hour * 60 + old_start.minute
                old_end_minutes = old_start_minutes + 90

                # Check whether the two bookings overlap
                if (
                    start_minutes < old_end_minutes
                    and end_minutes > old_start_minutes
                ):
                    conflict = True
                    break

            if not conflict:
                chosen_table = table_no
                break

        # No suitable table available
        if chosen_table is None:
            st.error(
                "Sorry! No suitable table is available "
                "for this date and time."
            )

        else:
            reservation_id = "RES-" + uuid.uuid4().hex[:8].upper()

            reservation_data = [
                reservation_id,
                name.strip(),
                email.strip(),
                booking_date.strftime("%Y-%m-%d"),
                booking_time.strftime("%H:%M"),
                party_size,
                chosen_table,
                "confirmed"
            ]

            # Save reservation to CSV
            with open(
                reservation_file,
                "a",
                newline="",
                encoding="utf-8"
            ) as f:
                writer = csv.writer(f)
                writer.writerow(reservation_data)

            st.success("Reservation confirmed!")

            st.write("Reservation ID:", reservation_id)
            st.write("Table Number:", chosen_table)
            st.write("Guests:", party_size)
            st.write("Date:", booking_date)
            st.write("Time:", booking_time.strftime("%H:%M"))







# ================= COMPLAINT SYSTEM =================

st.divider()
st.header("📢 Submit a Complaint")

st.write(
    "If you have an issue with your order, "
    "please submit your complaint below."
)

complaint_file = Path("data/complaints.csv")
complaint_file.parent.mkdir(parents=True, exist_ok=True)

complaint_headers = [
    "complaint_id",
    "order_id",
    "customer_name",
    "email",
    "complaint",
    "status",
    "created_at"
]

if not complaint_file.exists():
    with open(
        complaint_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:
        writer = csv.writer(f)
        writer.writerow(complaint_headers)

with st.form("complaint_form"):

    complaint_order_id = st.text_input("Order ID")
    complaint_name = st.text_input("Your Name")
    complaint_email = st.text_input("Your Email")
    complaint_text = st.text_area("Describe Your Complaint")

    complaint_submit = st.form_submit_button("Submit Complaint")

    if complaint_submit:

        if not complaint_order_id.strip():
            st.error("Please enter your Order ID.")

        elif not complaint_name.strip():
            st.error("Please enter your name.")

        elif "@" not in complaint_email:
            st.error("Please enter a valid email address.")

        elif len(complaint_text.strip()) < 10:
            st.error("Please describe your complaint in more detail.")

        else:

            # Check whether the Order ID exists
            orders_file = Path("data/orders.csv")
            order_found = False

            if orders_file.exists():

                with open(
                    orders_file,
                    "r",
                    newline="",
                    encoding="utf-8"
                ) as f:

                    reader = csv.DictReader(f)

                    for order in reader:
                        if (
                            order.get("order_id", "").strip().upper()
                            == complaint_order_id.strip().upper()
                        ):
                            order_found = True
                            break

            if not order_found:
                st.error(
                    "Order ID not found. "
                    "Please enter a valid restaurant Order ID."
                )

            else:

                complaint_id = (
                    "CMP-" + uuid.uuid4().hex[:8].upper()
                )

                complaint_data = {
                    "complaint_id": complaint_id,
                    "order_id": complaint_order_id.strip().upper(),
                    "customer_name": complaint_name.strip(),
                    "email": complaint_email.strip(),
                    "complaint": complaint_text.strip(),
                    "status": "Pending Manager Review",
                    "created_at": datetime.now().isoformat()
                }

                with open(
                    complaint_file,
                    "a",
                    newline="",
                    encoding="utf-8"
                ) as f:

                    writer = csv.DictWriter(
                        f,
                        fieldnames=complaint_headers
                    )

                    writer.writerow(complaint_data)

                st.success("Your complaint has been submitted!")

                st.write("Complaint ID:", complaint_id)
                st.write("Status: Pending Manager Review")
                st.info(
                    "Our manager will review your complaint "
                    "within 2 working days."
                )