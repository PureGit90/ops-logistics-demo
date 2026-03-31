import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

st.set_page_config(page_title="HotTub Ops - Delivery & Inventory System", page_icon="♨️", layout="wide")

# --- MOCK DATA ---
random.seed(42)

MODELS = ["Classic 4-Person", "Deluxe 6-Person", "Premium 8-Person", "Compact 2-Person", "Luxury 10-Person"]
STATUSES = ["Pending", "Scheduled", "In Transit", "Delivered", "Cancelled"]
WAREHOUSES = ["Calgary Main", "Edmonton South", "Chestermere Local"]
CUSTOMERS = [
    "Sarah Mitchell", "James Chen", "Emily Rodriguez", "Michael Thompson", "Lisa Park",
    "David Kim", "Jennifer Walsh", "Robert Singh", "Amanda Foster", "Chris Nguyen",
    "Karen Liu", "Brian O'Brien", "Stephanie Cole", "Andrew Patel", "Nicole Martinez",
    "Tyler Brooks", "Megan Scott", "Daniel Lee", "Rachel Adams", "Kevin Wright"
]

def generate_deliveries(n=40):
    rows = []
    base = datetime(2026, 3, 1)
    for i in range(n):
        order_date = base + timedelta(days=random.randint(0, 30))
        status = random.choices(STATUSES, weights=[15, 25, 20, 35, 5])[0]
        delivery_date = order_date + timedelta(days=random.randint(3, 14))
        rows.append({
            "Order ID": f"HT-2026-{1000+i}",
            "Customer": random.choice(CUSTOMERS),
            "Model": random.choice(MODELS),
            "Status": status,
            "Order Date": order_date.strftime("%Y-%m-%d"),
            "Scheduled Delivery": delivery_date.strftime("%Y-%m-%d"),
            "Warehouse": random.choice(WAREHOUSES),
            "Install Required": random.choice([True, False]),
            "Notes": random.choice(["", "", "", "Crane access needed", "Backyard gate narrow", "Customer requested AM delivery", "Second floor deck install"])
        })
    return pd.DataFrame(rows)

def generate_inventory():
    rows = []
    for model in MODELS:
        rows.append({
            "Model": model,
            "In Stock": random.randint(2, 18),
            "On Order": random.randint(0, 10),
            "Reserved": random.randint(0, 5),
            "Warehouse": random.choice(WAREHOUSES),
            "Reorder Point": random.randint(3, 8),
            "Unit Cost": random.randint(2500, 8500),
            "Retail Price": random.randint(4000, 15000),
        })
    return pd.DataFrame(rows)

deliveries = generate_deliveries()
inventory = generate_inventory()
inventory["Available"] = inventory["In Stock"] - inventory["Reserved"]

# --- SIDEBAR ---
st.sidebar.image("https://img.icons8.com/fluency/96/hot-tub.png", width=60)
st.sidebar.title("HotTub Ops")
st.sidebar.caption("Delivery & Inventory Management System")
st.sidebar.divider()
page = st.sidebar.radio("Navigation", ["Dashboard", "Delivery Board", "Inventory", "Customer Comms", "Workflow Automation"], label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.metric("Total Units YTD", "187", "+23 vs last year")
st.sidebar.metric("On-Time Delivery", "94.2%", "+2.1%")
st.sidebar.metric("Open Orders", deliveries[deliveries["Status"].isin(["Pending", "Scheduled", "In Transit"])].shape[0])

# --- DASHBOARD ---
if page == "Dashboard":
    st.title("Operations Dashboard")
    st.caption("Real-time overview of delivery operations and inventory health")

    c1, c2, c3, c4 = st.columns(4)
    delivered = deliveries[deliveries["Status"] == "Delivered"].shape[0]
    in_transit = deliveries[deliveries["Status"] == "In Transit"].shape[0]
    pending = deliveries[deliveries["Status"] == "Pending"].shape[0]
    scheduled = deliveries[deliveries["Status"] == "Scheduled"].shape[0]

    c1.metric("Delivered", delivered, help="Completed deliveries this month")
    c2.metric("In Transit", in_transit, help="Currently being delivered")
    c3.metric("Scheduled", scheduled, help="Delivery date confirmed")
    c4.metric("Pending", pending, help="Awaiting scheduling")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Deliveries by Status")
        status_counts = deliveries["Status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        colors = {"Delivered": "#4da6ff", "In Transit": "#ffa64d", "Scheduled": "#66cc66", "Pending": "#ff6666", "Cancelled": "#999999"}
        fig = px.pie(status_counts, values="Count", names="Status", color="Status",
                     color_discrete_map=colors, hole=0.4)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                         font_color="#fafafa", showlegend=True, height=350, margin=dict(t=20, b=20))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Deliveries by Model")
        model_counts = deliveries[deliveries["Status"] == "Delivered"]["Model"].value_counts().reset_index()
        model_counts.columns = ["Model", "Delivered"]
        fig2 = px.bar(model_counts, x="Model", y="Delivered", color="Delivered",
                      color_continuous_scale="Blues")
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#fafafa", showlegend=False, height=350, margin=dict(t=20, b=20))
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Inventory Health")
        inv_display = inventory[["Model", "In Stock", "On Order", "Reserved", "Available", "Reorder Point"]].copy()
        def highlight_low(row):
            if row["Available"] <= row["Reorder Point"]:
                return ["background-color: rgba(255,100,100,0.2)"] * len(row)
            return [""] * len(row)
        st.dataframe(inv_display.style.apply(highlight_low, axis=1), use_container_width=True, hide_index=True)

    with col4:
        st.subheader("Weekly Delivery Trend")
        deliveries["Week"] = pd.to_datetime(deliveries["Order Date"]).dt.isocalendar().week
        weekly = deliveries[deliveries["Status"] == "Delivered"].groupby("Week").size().reset_index(name="Deliveries")
        fig3 = px.line(weekly, x="Week", y="Deliveries", markers=True)
        fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#fafafa", height=300, margin=dict(t=20, b=20))
        st.plotly_chart(fig3, use_container_width=True)

# --- DELIVERY BOARD ---
elif page == "Delivery Board":
    st.title("Delivery Scheduling Board")
    st.caption("Track and manage all hot tub deliveries")

    filter_col1, filter_col2, filter_col3 = st.columns(3)
    with filter_col1:
        status_filter = st.multiselect("Filter by Status", STATUSES, default=["Pending", "Scheduled", "In Transit"])
    with filter_col2:
        model_filter = st.multiselect("Filter by Model", MODELS, default=MODELS)
    with filter_col3:
        warehouse_filter = st.multiselect("Filter by Warehouse", WAREHOUSES, default=WAREHOUSES)

    filtered = deliveries[
        (deliveries["Status"].isin(status_filter)) &
        (deliveries["Model"].isin(model_filter)) &
        (deliveries["Warehouse"].isin(warehouse_filter))
    ]

    # Kanban-style display
    st.divider()
    kanban_cols = st.columns(len(status_filter) if status_filter else 1)
    for i, status in enumerate(status_filter):
        with kanban_cols[i]:
            status_df = filtered[filtered["Status"] == status]
            color_map = {"Pending": "🔴", "Scheduled": "🟢", "In Transit": "🟠", "Delivered": "🔵", "Cancelled": "⚪"}
            st.markdown(f"### {color_map.get(status, '')} {status} ({len(status_df)})")
            for _, row in status_df.iterrows():
                with st.container(border=True):
                    st.markdown(f"**{row['Order ID']}**")
                    st.caption(f"{row['Customer']} | {row['Model']}")
                    st.caption(f"Delivery: {row['Scheduled Delivery']}")
                    if row["Notes"]:
                        st.warning(row["Notes"], icon="⚠️")

    st.divider()
    st.subheader("Full Order Table")
    st.dataframe(filtered, use_container_width=True, hide_index=True)

# --- INVENTORY ---
elif page == "Inventory":
    st.title("Inventory Management")
    st.caption("Track stock levels, reorder points, and warehouse allocation")

    c1, c2, c3 = st.columns(3)
    c1.metric("Total In Stock", inventory["In Stock"].sum())
    c2.metric("Total On Order", inventory["On Order"].sum())
    c3.metric("Items Below Reorder Point", (inventory["Available"] <= inventory["Reorder Point"]).sum(),
              help="Models that need restocking")

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Stock Levels by Model")
        fig = go.Figure()
        fig.add_trace(go.Bar(name="In Stock", x=inventory["Model"], y=inventory["In Stock"], marker_color="#4da6ff"))
        fig.add_trace(go.Bar(name="Reserved", x=inventory["Model"], y=inventory["Reserved"], marker_color="#ffa64d"))
        fig.add_trace(go.Bar(name="On Order", x=inventory["Model"], y=inventory["On Order"], marker_color="#66cc66"))
        fig.update_layout(barmode="group", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                         font_color="#fafafa", height=400, margin=dict(t=20, b=20))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Revenue by Model")
        inventory["Revenue Potential"] = inventory["Available"] * inventory["Retail Price"]
        fig2 = px.bar(inventory, x="Model", y="Revenue Potential", color="Revenue Potential",
                      color_continuous_scale="Blues", labels={"Revenue Potential": "Potential Revenue ($)"})
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#fafafa", height=400, margin=dict(t=20, b=20), showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    st.subheader("Inventory Detail")

    alerts = inventory[inventory["Available"] <= inventory["Reorder Point"]]
    if not alerts.empty:
        st.error(f"Low stock alert: {', '.join(alerts['Model'].tolist())} -- below reorder point!")

    st.dataframe(inventory[["Model", "In Stock", "On Order", "Reserved", "Available", "Reorder Point", "Warehouse", "Unit Cost", "Retail Price"]],
                 use_container_width=True, hide_index=True)

# --- CUSTOMER COMMS ---
elif page == "Customer Comms":
    st.title("Customer Communication Templates")
    st.caption("Auto-generated messages for every stage of the delivery process")

    template_type = st.selectbox("Select Template", [
        "Order Confirmation", "Delivery Scheduling", "Day-Before Reminder",
        "Delivery Complete Follow-Up", "Delay Notification", "Installation Scheduling"
    ])

    sample_customer = st.selectbox("Preview for Customer", CUSTOMERS[:5])
    sample_model = st.selectbox("Hot Tub Model", MODELS)
    sample_date = st.date_input("Delivery Date", datetime(2026, 4, 5))

    st.divider()

    templates = {
        "Order Confirmation": f"""Hi {sample_customer},

Thank you for your order! We're excited to get your new {sample_model} hot tub to you.

Here's what happens next:
1. Our team will confirm stock availability within 24 hours
2. We'll contact you to schedule your preferred delivery date
3. You'll receive a confirmation with your delivery window

Order details are attached. If you have any questions, reply to this message or call us at (403) 555-0187.

Looking forward to getting you soaking soon!

Best,
The HotTub Team""",

        "Delivery Scheduling": f"""Hi {sample_customer},

Great news -- your {sample_model} is ready for delivery!

We'd like to schedule your delivery for {sample_date.strftime('%A, %B %d, %Y')}. Our delivery window would be between 9:00 AM - 1:00 PM.

Before delivery day, please ensure:
- Clear access path to the installation spot (min 36" wide)
- Electrical hookup is ready (240V, 50-amp dedicated circuit)
- The pad/surface is prepared and level

Please confirm this date works, or let us know your preferred alternative.

Best,
The HotTub Team""",

        "Day-Before Reminder": f"""Hi {sample_customer},

Just a reminder -- your {sample_model} hot tub delivery is scheduled for tomorrow, {sample_date.strftime('%B %d')}, between 9:00 AM - 1:00 PM.

Our delivery crew will call you 30 minutes before arrival. Please make sure the access path is clear.

See you tomorrow!

The HotTub Team""",

        "Delivery Complete Follow-Up": f"""Hi {sample_customer},

We hope you're enjoying your new {sample_model}! Now that your hot tub has been delivered, here are a few tips:

- Wait 24 hours before your first soak to let the water reach temperature
- Check the chemical balance using the test strips included
- Download the owner's manual: [link]

Your 2-year warranty is now active. If you need anything, we're here to help.

Would you mind leaving us a quick Google review? It helps us a lot: [link]

Enjoy!
The HotTub Team""",

        "Delay Notification": f"""Hi {sample_customer},

We wanted to let you know that your {sample_model} delivery originally scheduled for {sample_date.strftime('%B %d')} needs to be rescheduled.

The reason: [supply chain delay / weather / scheduling conflict]

We sincerely apologize for the inconvenience. Our team will reach out within 24 hours to arrange a new delivery date at your convenience.

As a thank you for your patience, we'll include a complimentary chemical starter kit with your delivery.

Best,
The HotTub Team""",

        "Installation Scheduling": f"""Hi {sample_customer},

Your {sample_model} has been delivered! Let's get your installation scheduled.

Our certified installer is available on the following dates:
- {(sample_date + timedelta(days=2)).strftime('%A, %B %d')} (AM or PM)
- {(sample_date + timedelta(days=4)).strftime('%A, %B %d')} (AM or PM)
- {(sample_date + timedelta(days=7)).strftime('%A, %B %d')} (AM only)

Installation typically takes 2-3 hours and includes electrical hookup, initial fill, chemical balancing, and a walkthrough of all controls.

Which date and time works best for you?

Best,
The HotTub Team"""
    }

    st.subheader(f"Preview: {template_type}")
    with st.container(border=True):
        st.text(templates[template_type])

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Copy to Clipboard", use_container_width=True):
            st.success("Template copied!")
    with col2:
        if st.button("Send via Email", use_container_width=True):
            st.info("Email integration ready -- connect Gmail/Outlook API")

# --- WORKFLOW AUTOMATION ---
elif page == "Workflow Automation":
    st.title("Workflow Automation Engine")
    st.caption("How automated triggers keep operations running without manual intervention")

    st.subheader("Automation Pipeline")

    flows = [
        {
            "trigger": "New Order Placed",
            "steps": ["Check inventory availability", "Reserve unit", "Send order confirmation email", "Create delivery task", "Notify warehouse team"],
            "status": "Active",
            "runs_today": 8
        },
        {
            "trigger": "Delivery Scheduled",
            "steps": ["Update order status", "Send scheduling confirmation", "Add to delivery calendar", "Assign delivery crew", "Generate route plan"],
            "status": "Active",
            "runs_today": 12
        },
        {
            "trigger": "Day Before Delivery",
            "steps": ["Send customer reminder", "Confirm crew availability", "Check weather forecast", "Prepare delivery checklist"],
            "status": "Active",
            "runs_today": 4
        },
        {
            "trigger": "Delivery Completed",
            "steps": ["Update status to Delivered", "Send follow-up email", "Schedule installation", "Update inventory counts", "Request Google review (7 day delay)"],
            "status": "Active",
            "runs_today": 6
        },
        {
            "trigger": "Stock Below Reorder Point",
            "steps": ["Alert operations manager", "Generate purchase order draft", "Check supplier lead times", "Update expected restock date"],
            "status": "Active",
            "runs_today": 1
        }
    ]

    for flow in flows:
        with st.expander(f"{'🟢' if flow['status'] == 'Active' else '🔴'} **{flow['trigger']}** -- {flow['runs_today']} runs today", expanded=False):
            for j, step in enumerate(flow["steps"], 1):
                st.markdown(f"  {j}. {step}")
            st.caption(f"Status: {flow['status']} | Avg execution: {random.uniform(0.5, 3.2):.1f}s")

    st.divider()

    st.subheader("Automation Stats")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Active Workflows", len(flows))
    c2.metric("Total Runs Today", sum(f["runs_today"] for f in flows))
    c3.metric("Success Rate", "99.2%")
    c4.metric("Time Saved/Week", "~18 hrs")

    st.divider()
    st.subheader("Integration Status")

    integrations = [
        {"name": "Airtable / Notion", "status": "Connected", "icon": "🟢", "desc": "Central operations database"},
        {"name": "Gmail API", "status": "Connected", "icon": "🟢", "desc": "Automated customer emails"},
        {"name": "Google Calendar", "status": "Connected", "icon": "🟢", "desc": "Delivery scheduling"},
        {"name": "Twilio SMS", "status": "Ready to Connect", "icon": "🟡", "desc": "SMS delivery reminders"},
        {"name": "QuickBooks", "status": "Ready to Connect", "icon": "🟡", "desc": "Invoice sync"},
        {"name": "Google Maps API", "status": "Connected", "icon": "🟢", "desc": "Route optimization"},
    ]

    cols = st.columns(3)
    for i, intg in enumerate(integrations):
        with cols[i % 3]:
            with st.container(border=True):
                st.markdown(f"{intg['icon']} **{intg['name']}**")
                st.caption(f"{intg['status']} -- {intg['desc']}")

# --- FOOTER ---
st.sidebar.divider()
st.sidebar.caption("Built by Marco Z. | AI Ops & Integration")
st.sidebar.caption("Demo for Operations & Logistics System Build")
