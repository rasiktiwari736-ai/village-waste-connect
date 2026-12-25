"""Sakodara Waste Connect — Village Waste Management & Panchayat Dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from data_store import (
    STATUS_STEPS,
    VILLAGE_LOCATIONS,
    WASTE_TYPES,
    add_report,
    add_request,
    load_reports,
    load_requests,
    update_request_status,
)

st.set_page_config(
    page_title="Sakodara Waste Connect | Village Waste Connect",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = [
    "🏠 Home",
    "🚛 Request Collection",
    "♻️ Segregation Guide",
    "📍 Track Request",
    "📅 Schedule & Report",
    "📊 Panchayat Dashboard",
]

if "page" not in st.session_state:
    st.session_state.page = "🏠 Home"
if "last_tracking_id" not in st.session_state:
    st.session_state.last_tracking_id = "SWC-120"


def go_to(page_name: str) -> None:
    st.session_state.page = page_name


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .hero-box {
            background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 60%, #43A047 100%);
            color: #FFFFFF;
            padding: 2rem 2.2rem;
            border-radius: 18px;
            margin-bottom: 1.4rem;
            box-shadow: 0 6px 20px rgba(27, 94, 32, 0.16);
        }
        .hero-title {
            font-size: 2.1rem;
            font-weight: 800;
            margin: 0;
            letter-spacing: -0.3px;
        }
        .hero-sub {
            font-size: 1.08rem;
            opacity: 0.94;
            margin-top: 0.35rem;
            margin-bottom: 0;
        }
        .eco-card {
            background: #FFFFFF;
            border: 1px solid #DCE8DC;
            border-radius: 14px;
            padding: 1.2rem 1.3rem;
            box-shadow: 0 2px 10px rgba(27, 94, 32, 0.05);
            height: 100%;
        }
        .bin-card-blue {
            background: #EEF6FF;
            border-left: 6px solid #1E88E5;
            border-radius: 14px;
            padding: 1.2rem 1.4rem;
            margin-bottom: 0.9rem;
        }
        .bin-card-green {
            background: #EDF8EE;
            border-left: 6px solid #2E7D32;
            border-radius: 14px;
            padding: 1.2rem 1.4rem;
            margin-bottom: 0.9rem;
        }
        .bin-card-brown {
            background: #FDF3E7;
            border-left: 6px solid #8D5524;
            border-radius: 14px;
            padding: 1.2rem 1.4rem;
            margin-bottom: 0.9rem;
        }
        .awareness-banner {
            background: #E8F5E9;
            border: 1px dashed #2E7D32;
            color: #1B5E20;
            border-radius: 12px;
            padding: 0.9rem 1.2rem;
            text-align: center;
            font-weight: 600;
            margin-top: 1rem;
        }
        .step-row {
            display: flex;
            align-items: center;
            gap: 0.9rem;
            padding: 0.85rem 1rem;
            border-radius: 12px;
            margin-bottom: 0.6rem;
            background: #FFFFFF;
            border: 1px solid #E0ECE0;
        }
        .step-done {
            border-left: 5px solid #2E7D32;
        }
        .step-pending {
            border-left: 5px solid #B0BEC5;
            opacity: 0.78;
        }
        /* Drawer-style sidebar */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #F3F9F4 0%, #FFFFFF 45%, #F7FAF5 100%);
            border-right: 1px solid #D7E7D9;
            box-shadow: 4px 0 18px rgba(27, 94, 32, 0.06);
        }
        section[data-testid="stSidebar"] > div:first-child {
            padding-top: 1.1rem;
            padding-left: 0.9rem;
            padding-right: 0.9rem;
        }
        .drawer-header {
            background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 100%);
            color: #FFFFFF;
            padding: 1rem 1.05rem;
            border-radius: 16px;
            margin-bottom: 1rem;
            box-shadow: 0 4px 14px rgba(27, 94, 32, 0.18);
        }
        .drawer-brand {
            font-size: 1.15rem;
            font-weight: 800;
            margin: 0;
            line-height: 1.25;
        }
        .drawer-tagline {
            font-size: 0.82rem;
            opacity: 0.9;
            margin: 0.25rem 0 0 0;
        }
        .drawer-section-label {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #5C7A62;
            margin: 0.4rem 0 0.5rem 0.35rem;
        }
        section[data-testid="stSidebar"] div.stButton > button {
            justify-content: flex-start;
            text-align: left;
            border-radius: 12px;
            padding: 0.62rem 0.9rem;
            font-weight: 600;
            font-size: 0.95rem;
            transition: all 0.15s ease;
            border: 1px solid transparent;
        }
        section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {
            background: transparent;
            color: #1B2E1E;
        }
        section[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {
            background: #E8F5E9;
            border-color: #C8E6C9;
            color: #1B5E20;
            transform: translateX(2px);
        }
        section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {
            background: #1B5E20;
            color: #FFFFFF;
            box-shadow: 0 3px 10px rgba(27, 94, 32, 0.22);
        }
        .drawer-footer-card {
            background: #EDF7EE;
            border: 1px solid #CFE6D2;
            border-radius: 14px;
            padding: 0.85rem 0.95rem;
            margin-top: 0.8rem;
            font-size: 0.82rem;
            color: #1B5E20;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_home(requests: list[dict]) -> None:
    st.markdown(
        """
        <div class="hero-box">
            <div class="hero-title">♻️ Sakodara Waste Connect</div>
            <p class="hero-sub">Clean Village. Green Future. — Community-powered waste collection, segregation & Panchayat tracking.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    total = len(requests)
    collected = sum(1 for r in requests if r["status"] == "Collected")
    pending = total - collected
    coverage = round((collected / total) * 100) if total else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Requests", total)
    m2.metric("Collected", collected)
    m3.metric("Pending Pickups", pending)
    m4.metric("Village Coverage", f"{coverage}%")

    st.subheader("Quick Actions")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            '<div class="eco-card"><h4>🚛 Request Collection</h4><p>Schedule a doorstep or ward waste pickup with photo proof.</p></div>',
            unsafe_allow_html=True,
        )
        st.button("Open Request Form", width="stretch", on_click=go_to, args=("🚛 Request Collection",), type="primary")
    with c2:
        st.markdown(
            '<div class="eco-card"><h4>♻️ Segregation Guide</h4><p>Learn which bin to use: Blue, Green, or Brown for agri-waste.</p></div>',
            unsafe_allow_html=True,
        )
        st.button("View Bin Guide", width="stretch", on_click=go_to, args=("♻️ Segregation Guide",))
    with c3:
        st.markdown(
            '<div class="eco-card"><h4>📅 Collection Schedule</h4><p>Check weekly pickup days and timings for your Sakodara ward.</p></div>',
            unsafe_allow_html=True,
        )
        st.button("View Schedule", width="stretch", on_click=go_to, args=("📅 Schedule & Report",))
    with c4:
        st.markdown(
            '<div class="eco-card"><h4>⚠️ Report Waste</h4><p>Flag uncollected garbage or illegal dumping hotspots near you.</p></div>',
            unsafe_allow_html=True,
        )
        st.button("Report Hotspot", width="stretch", on_click=go_to, args=("📅 Schedule & Report",))

    st.markdown("---")
    left, right = st.columns([1.3, 1])
    with left:
        st.subheader("🌾 Circular Economy Idea: Agricultural Waste")
        st.info(
            "Instead of burning crop stubble and dry stalks, Sakodara farmers can drop agricultural residue in **Brown Bins** "
            "or request a bulk pickup. Collected residue is converted into **organic compost & bio-briquettes** for local use."
        )
    with right:
        st.subheader("📍 Track Existing Request")
        st.write(f"Latest request ID: `{st.session_state.last_tracking_id}`")
        st.button("Track Pickup Status", width="stretch", on_click=go_to, args=("📍 Track Request",))

    st.markdown(
        '<div class="awareness-banner">🌱 Small steps. Big impact! Let\'s segregate for a cleaner Sakodara.</div>',
        unsafe_allow_html=True,
    )


def render_request_collection() -> None:
    st.title("🚛 Request Waste Collection")
    st.caption("Help us keep Sakodara clean! Submit a pickup request for your household or ward.")

    with st.form("collection_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            resident_name = st.text_input("Your Name / Household", placeholder="e.g., Ramesh Patel")
            location = st.selectbox("Village / Location", list(VILLAGE_LOCATIONS.keys()))
        with col2:
            waste_type = st.selectbox("Type of Waste", WASTE_TYPES)
            quantity = st.selectbox("Estimated Quantity", ["Small (<5 kg)", "Medium (5-15 kg)", "Large (15+ kg / Agri Bulk)"])

        notes = st.text_area("Landmark / Pickup Notes (Optional)", placeholder="Near primary school gate, separated in blue bin")
        uploaded_photo = st.file_uploader("Upload Photo (Optional)", type=["png", "jpg", "jpeg"])
        if uploaded_photo is not None:
            st.image(uploaded_photo, caption="Uploaded Waste Photo", width=260)

        submitted = st.form_submit_button("Submit Request", type="primary", width="stretch")

    if submitted:
        photo_name = uploaded_photo.name if uploaded_photo else ""
        created = add_request(resident_name, location, waste_type, quantity, notes, photo_name)
        st.session_state.last_tracking_id = created["id"]
        st.success(f"Request submitted! Your Tracking ID is **{created['id']}**.")
        st.button("📍 Track This Request Now", on_click=go_to, args=("📍 Track Request",))


def render_segregation_guide() -> None:
    st.title("♻️ Waste Segregation Guide")
    st.caption("Sort it right! Proper segregation makes recycling and composting faster for Sakodara.")

    st.markdown(
        """
        <div class="bin-card-blue">
            <h3>🔵 Plastic → Blue Bin</h3>
            <p><strong>Put in:</strong> Water bottles, milk packets, clean wrappers, polybags, plastic containers.</p>
            <p><strong>Tip:</strong> Rinse & dry plastics before placing them in the Blue Bin.</p>
        </div>
        <div class="bin-card-green">
            <h3>🟢 Organic Waste → Green Bin</h3>
            <p><strong>Put in:</strong> Kitchen scraps, vegetable & fruit peels, leftover food, garden leaves.</p>
            <p><strong>Tip:</strong> Sent directly to Sakodara's village compost pit to enrich local soil.</p>
        </div>
        <div class="bin-card-brown">
            <h3>🟤 Agricultural Residue → Brown Bin</h3>
            <p><strong>Put in:</strong> Crop stubble, dry stalks, husk, coconut shells, farm trimmings.</p>
            <p><strong>Tip:</strong> Turned into bio-briquettes & farm mulch — zero stubble burning!</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("🧠 Quick Bin Checker")
    item = st.selectbox(
        "Not sure where an item goes? Pick one to check:",
        [
            "Plastic Water Bottle",
            "Vegetable Peels & Tea Leaves",
            "Dry Wheat / Rice Stubble",
            "Chips Wrapper (Clean)",
            "Garden Leaves & Cow Dung",
        ],
    )
    bin_lookup = {
        "Plastic Water Bottle": "🔵 **Blue Bin (Plastic)** — Crush and keep dry for recycling.",
        "Vegetable Peels & Tea Leaves": "🟢 **Green Bin (Organic Waste)** — Great for village composting!",
        "Dry Wheat / Rice Stubble": "🟤 **Brown Bin (Agricultural Residue)** — Used for bio-briquettes & mulch.",
        "Chips Wrapper (Clean)": "🔵 **Blue Bin (Plastic)** — Keep dry so it doesn't contaminate compost.",
        "Garden Leaves & Cow Dung": "🟢 **Green Bin (Organic Waste)** — Converts into nutrient-rich manure.",
    }
    st.info(bin_lookup[item])
    st.markdown('<div class="awareness-banner">🌿 Small steps. Big impact!</div>', unsafe_allow_html=True)


def render_track_request(requests: list[dict]) -> None:
    st.title("📍 Track Your Request")
    st.caption("Enter your Request ID or pick a recent request to check live collection progress.")

    all_ids = [r["id"] for r in reversed(requests)]
    default_idx = all_ids.index(st.session_state.last_tracking_id) if st.session_state.last_tracking_id in all_ids else 0

    col1, col2 = st.columns([1, 2])
    with col1:
        selected_id = st.selectbox("Select Request ID", all_ids, index=default_idx)
    with col2:
        manual_id = st.text_input("Or search by ID (e.g., SWC-120)", value="").strip().upper()

    target_id = manual_id if manual_id in all_ids else selected_id
    req = next((r for r in requests if r["id"] == target_id), None)

    if req is None:
        st.warning("Request ID not found.")
        return

    st.subheader(f"Status for {req['id']} — {req['location']}")
    st.write(f"**Waste Type:** {req['waste_type']} | **Quantity:** {req['quantity']}")

    current_idx = STATUS_STEPS.index(req["status"]) if req["status"] in STATUS_STEPS else 0
    timestamps = [
        req.get("received_at") or "Pending",
        req.get("scheduled_at") or ("Pending" if current_idx < 1 else "Scheduled"),
        req.get("collected_at") or ("Updating..." if current_idx < 2 else "Completed"),
    ]

    for i, step in enumerate(STATUS_STEPS):
        done = i <= current_idx
        icon = "✅" if done else "⚪"
        css_cls = "step-done" if done else "step-pending"
        st.markdown(
            f'<div class="step-row {css_cls}">'
            f'<div style="font-size:1.35rem;">{icon}</div>'
            f'<div><strong>{step}</strong><br><span style="color:#546E7A;font-size:0.9rem;">{timestamps[i]}</span></div>'
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="awareness-banner">💚 Thank you for supporting a cleaner Sakodara!</div>',
        unsafe_allow_html=True,
    )


def render_schedule_and_report() -> None:
    st.title("📅 Collection Schedule & ⚠️ Report Waste")
    tab1, tab2 = st.tabs(["📅 Weekly Collection Schedule", "⚠️ Report Waste Hotspot"])

    with tab1:
        st.subheader("Sakodara Ward-wise Pickup Timetable")
        schedule_df = pd.DataFrame(
            [
                {"Area / Ward": "Sakodara - Main Road", "Green Bin (Organic)": "Daily, 7:30 AM", "Blue Bin (Plastic)": "Mon, Wed, Fri", "Brown Bin (Agri)": "Sat, 9:00 AM"},
                {"Area / Ward": "Sakodara - Pond Area", "Green Bin (Organic)": "Daily, 8:00 AM", "Blue Bin (Plastic)": "Mon, Wed, Fri", "Brown Bin (Agri)": "Sat, 10:00 AM"},
                {"Area / Ward": "Sakodara - Temple Street", "Green Bin (Organic)": "Daily, 8:30 AM", "Blue Bin (Plastic)": "Tue, Thu, Sat", "Brown Bin (Agri)": "Sun, 9:00 AM"},
                {"Area / Ward": "Sakodara - Market Chowk", "Green Bin (Organic)": "Daily, 7:00 AM & 6:00 PM", "Blue Bin (Plastic)": "Daily, 6:00 PM", "Brown Bin (Agri)": "Sun, 10:00 AM"},
                {"Area / Ward": "Sakodara - School Road", "Green Bin (Organic)": "Mon–Sat, 8:15 AM", "Blue Bin (Plastic)": "Tue, Fri", "Brown Bin (Agri)": "Sat, 11:00 AM"},
                {"Area / Ward": "Sakodara - Agri Fields East", "Green Bin (Organic)": "Wed, Sat", "Blue Bin (Plastic)": "Sat, 12:00 PM", "Brown Bin (Agri)": "Tue, Fri, Sun"},
            ]
        )
        st.dataframe(schedule_df, width="stretch", hide_index=True)

    with tab2:
        st.subheader("Report Uncollected Waste or Illegal Dumping")
        with st.form("report_waste_form", clear_on_submit=True):
            r_loc = st.selectbox("Hotspot Location", list(VILLAGE_LOCATIONS.keys()))
            r_severity = st.select_slider("Urgency / Severity", options=["Low", "Medium", "High"], value="Medium")
            r_issue = st.text_area("Describe the Issue", placeholder="e.g., Plastic pile near pond bank needs urgent cleanup")
            r_submit = st.form_submit_button("Submit Waste Report", type="primary")
        if r_submit:
            if not r_issue.strip():
                st.error("Please describe the waste issue before submitting.")
            else:
                rpt = add_report(r_loc, r_issue, r_severity)
                st.success(f"Thank you! Hotspot report **{rpt['id']}** logged for Panchayat review.")

        st.subheader("Recent Community Reports")
        reports_df = pd.DataFrame(load_reports())
        st.dataframe(reports_df, width="stretch", hide_index=True)


def render_dashboard(requests: list[dict]) -> None:
    st.title("📊 Panchayat / NGO Dashboard")
    st.caption("Live village waste monitoring, hotspot mapping, and pickup operations for Sakodara.")

    df = pd.DataFrame(requests)
    total = len(df)
    collected = int((df["status"] == "Collected").sum())
    pending = total - collected
    coverage = round((collected / total) * 100) if total else 0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Requests", total)
    k2.metric("Collected", collected)
    k3.metric("Pending", pending)
    k4.metric("Coverage", f"{coverage}%")

    col_map, col_pie = st.columns([1.2, 1])
    with col_map:
        st.subheader("🗺️ Collection Map (Sakodara)")
        map_df = (
            df.groupby(["location", "lat", "lon"], as_index=False)
            .agg(total_requests=("id", "count"), pending=("status", lambda s: int((s != "Collected").sum())))
        )
        fig_map = px.scatter_map(
            map_df,
            lat="lat",
            lon="lon",
            size="total_requests",
            color="pending",
            hover_name="location",
            hover_data={"total_requests": True, "pending": True, "lat": False, "lon": False},
            color_continuous_scale=["#2E7D32", "#F9A825", "#C62828"],
            zoom=14,
            height=350,
            map_style="open-street-map",
        )
        fig_map.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
        st.plotly_chart(fig_map, width="stretch")

    with col_pie:
        st.subheader("♻️ Top Waste Types")
        waste_counts = df["waste_type"].value_counts().reset_index()
        waste_counts.columns = ["Waste Type", "Count"]
        fig_pie = px.pie(
            waste_counts,
            names="Waste Type",
            values="Count",
            hole=0.52,
            color_discrete_sequence=["#1E88E5", "#2E7D32", "#8D5524", "#90A4AE"],
            height=350,
        )
        fig_pie.update_layout(margin={"r": 0, "t": 10, "l": 0, "b": 0})
        st.plotly_chart(fig_pie, width="stretch")

    st.subheader("📍 Top Affected Areas")
    area_counts = df["location"].value_counts().reset_index()
    area_counts.columns = ["Location", "Requests"]
    fig_bar = px.bar(
        area_counts,
        x="Location",
        y="Requests",
        color="Requests",
        color_continuous_scale=["#A5D6A7", "#1B5E20"],
        height=300,
    )
    fig_bar.update_layout(margin={"r": 0, "t": 10, "l": 0, "b": 0}, coloraxis_showscale=False)
    st.plotly_chart(fig_bar, width="stretch")

    st.markdown("---")
    st.subheader("🛠️ Manage Pickup Requests (Panchayat Staff)")
    f1, f2 = st.columns(2)
    with f1:
        status_filter = st.multiselect("Filter by Status", STATUS_STEPS, default=["Request Received", "Pickup Scheduled"])
    with f2:
        loc_filter = st.multiselect("Filter by Location", list(VILLAGE_LOCATIONS.keys()), default=[])

    filtered = df[df["status"].isin(status_filter)] if status_filter else df
    if loc_filter:
        filtered = filtered[filtered["location"].isin(loc_filter)]

    st.dataframe(
        filtered[["id", "resident_name", "location", "waste_type", "quantity", "status", "received_at"]].iloc[::-1],
        width="stretch",
        hide_index=True,
    )

    if not filtered.empty:
        u1, u2, u3 = st.columns([1.2, 1.2, 1])
        with u1:
            req_to_update = st.selectbox("Select Request to Update", filtered["id"].tolist()[::-1])
        with u2:
            new_status = st.selectbox("New Status", STATUS_STEPS, index=2)
        with u3:
            st.write("")
            st.write("")
            if st.button("Update Status", type="primary", width="stretch"):
                if update_request_status(req_to_update, new_status):
                    st.success(f"Updated {req_to_update} to '{new_status}'.")
                    st.rerun()


def main() -> None:
    inject_styles()
    requests = load_requests()

    with st.sidebar:
        st.markdown(
            """
            <div class="drawer-header">
                <div class="drawer-brand">🌿 Sakodara Waste Connect</div>
                <div class="drawer-tagline">Clean Village. Green Future.</div>
            </div>
            <div class="drawer-section-label">Navigation Menu</div>
            """,
            unsafe_allow_html=True,
        )

        for p in PAGES:
            is_active = st.session_state.page == p
            st.button(
                p,
                key=f"nav_{p}",
                type="primary" if is_active else "secondary",
                width="stretch",
                on_click=go_to,
                args=(p,),
            )

        collected_cnt = sum(1 for r in requests if r["status"] == "Collected")
        pending_cnt = len(requests) - collected_cnt
        st.markdown(
            f"""
            <div class="drawer-footer-card">
                <strong>📊 Live Village Pulse</strong><br>
                ✅ Collected: <b>{collected_cnt}</b> &nbsp;|&nbsp; ⏳ Pending: <b>{pending_cnt}</b>
                <hr style="margin:0.55rem 0;border:none;border-top:1px solid #CFE6D2;">
                <span style="opacity:0.85;">Sakodara Gram Panchayat &amp; Volunteers</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    page = st.session_state.page
    if page == "🏠 Home":
        render_home(requests)
    elif page == "🚛 Request Collection":
        render_request_collection()
    elif page == "♻️ Segregation Guide":
        render_segregation_guide()
    elif page == "📍 Track Request":
        render_track_request(requests)
    elif page == "📅 Schedule & Report":
        render_schedule_and_report()
    elif page == "📊 Panchayat Dashboard":
        render_dashboard(requests)


if __name__ == "__main__":
    main()
