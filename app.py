"""College Management & Analytics Dashboard
Run with:  streamlit run app.py
Demo login: admin / 1234 oh nice
"""
import io
import os

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from PIL import Image

st.set_page_config(page_title="College Dashboard", page_icon="🎓", layout="wide")

USERNAME, PASSWORD = "admin", "1234"

# ---------- session state defaults ----------
for key, default in {
    "logged_in": False,
    "profile": None,
    "feedback": [],
    "images": {},  # filename -> bytes
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ---------- Module 1: Login ----------
def login_page():
    st.title("🎓 College Management & Analytics Dashboard")
    st.write("Welcome! Please sign in to open the dashboard.")
    st.caption("Demo login: admin / 1234")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if not username or not password:
            st.warning("Please enter both username and password.")
        elif username == USERNAME and password == PASSWORD:
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Invalid username or password.")


# ---------- Module 2: Sales Analysis ----------
def load_sales():
    uploaded = st.file_uploader("Upload a sales CSV (optional)", type=["csv"], key="sales_csv")
    if uploaded is not None:
        df = pd.read_csv(uploaded)
    elif os.path.exists("sales.csv"):
        df = pd.read_csv("sales.csv")
    else:
        st.warning("sales.csv not found. Please upload a CSV file.")
        return None
    needed = {"Product", "Category", "Region", "Units", "Price"}
    if not needed.issubset(df.columns):
        st.error("CSV must have the columns: " + ", ".join(sorted(needed)))
        return None
    df["Revenue"] = df["Units"] * df["Price"]
    return df


def sales_page():
    st.header("Sales Analysis Dashboard")
    df = load_sales()
    if df is None:
        return

    st.subheader("Filters")
    c1, c2, c3 = st.columns(3)
    products = c1.multiselect("Product", sorted(df["Product"].unique()))
    categories = c2.multiselect("Category", sorted(df["Category"].unique()))
    regions = c3.multiselect("Region", sorted(df["Region"].unique()))

    if products:
        df = df[df["Product"].isin(products)]
    if categories:
        df = df[df["Category"].isin(categories)]
    if regions:
        df = df[df["Region"].isin(regions)]

    if df.empty:
        st.warning("No records match the selected filters.")
        return

    m1, m2, m3 = st.columns(3)
    m1.metric("Total revenue", f"₹{df['Revenue'].sum():,.0f}")
    m2.metric("Units sold", f"{df['Units'].sum():,}")
    m3.metric("Average sale value", f"₹{df['Revenue'].mean():,.0f}")

    tab_table, tab_bar, tab_pie = st.tabs(["Records", "Product-wise sales", "Category-wise sales"])
    with tab_table:
        st.dataframe(df, use_container_width=True)
    with tab_bar:
        st.bar_chart(df.groupby("Product")["Revenue"].sum())
    with tab_pie:
        by_cat = df.groupby("Category")["Revenue"].sum()
        fig, ax = plt.subplots()
        ax.pie(by_cat, labels=by_cat.index, autopct="%1.0f%%", startangle=90)
        ax.axis("equal")
        st.pyplot(fig)


# ---------- Module 3: Student Profile ----------
def profile_page():
    st.header("Student Profile Dashboard")

    c1, c2 = st.columns(2)
    name = c1.text_input("Name")
    email = c2.text_input("Email")
    mobile = c1.text_input("Mobile number")
    dob = c2.date_input("Date of birth", min_value=pd.Timestamp(1990, 1, 1), value=pd.Timestamp(2005, 1, 1))
    department = c1.selectbox("Department", ["CSE", "ECE", "Mechanical", "Civil", "AI & DS"])
    semester = c2.selectbox("Semester", list(range(1, 9)))
    gender = st.radio("Gender", ["Male", "Female", "Other"], horizontal=True)
    skills = st.multiselect("Technical skills", ["Python", "Java", "SQL", "Web Development", "Machine Learning"])
    description = st.text_area("Description")

    if st.button("Save profile"):
        if not name or not email or not mobile:
            st.warning("Name, email and mobile number are required.")
        elif "@" not in email:
            st.error("Please enter a valid email address.")
        else:
            st.session_state.profile = {
                "Name": name, "Email": email, "Mobile": mobile, "Date of birth": str(dob),
                "Department": department, "Semester": semester, "Gender": gender,
                "Skills": ", ".join(skills) or "–", "Description": description or "–",
            }
            st.success("Profile saved successfully.")

    profile = st.session_state.profile
    if profile:
        st.subheader("Submitted profile")
        for label, value in profile.items():
            st.write(f"**{label}:** {value}")


# ---------- Module 4: Student Feedback ----------
def feedback_page():
    st.header("Student Feedback Dashboard")

    c1, c2 = st.columns(2)
    name = c1.text_input("Student name", key="fb_name")
    department = c2.selectbox("Department", ["CSE", "ECE", "Mechanical", "Civil"], key="fb_dept")
    subject = st.selectbox("Subject", ["Python", "Data Structures", "DBMS", "Mathematics"])

    teaching = st.slider("Teaching quality", 1, 5, 3)
    content = st.slider("Course content", 1, 5, 3)
    labs = st.slider("Laboratories", 1, 5, 3)
    suggestions = st.text_area("Suggestions")

    if st.button("Submit feedback"):
        if not name:
            st.warning("Please enter your name.")
        else:
            st.session_state.feedback.append({
                "Name": name, "Department": department, "Subject": subject,
                "Teaching": teaching, "Content": content, "Labs": labs,
                "Suggestions": suggestions or "–",
            })
            st.success("Thank you! Your feedback was submitted.")

    records = st.session_state.feedback
    if records:
        df = pd.DataFrame(records)
        st.subheader("Average ratings")
        a1, a2, a3 = st.columns(3)
        a1.metric("Teaching", f"{df['Teaching'].mean():.1f}")
        a2.metric("Content", f"{df['Content'].mean():.1f}")
        a3.metric("Labs", f"{df['Labs'].mean():.1f}")
        st.subheader("Submitted feedback")
        st.dataframe(df, use_container_width=True)
        st.line_chart(df[["Teaching", "Content", "Labs"]])


# ---------- Module 5: Image Upload ----------
def images_page():
    st.header("Image Upload Dashboard")

    files = st.file_uploader("Upload JPG, JPEG or PNG images", type=["jpg", "jpeg", "png"],
                             accept_multiple_files=True)
    for f in files or []:
        st.session_state.images[f.name] = f.getvalue()

    images = st.session_state.images
    if not images:
        st.write("No images uploaded yet.")
        return

    st.success(f"{len(images)} image(s) available.")
    details = []
    for name, data in images.items():
        width, height = Image.open(io.BytesIO(data)).size
        details.append({"Filename": name, "Dimensions": f"{width} × {height}",
                        "Size (KB)": round(len(data) / 1024, 1)})

    tab_gallery, tab_details = st.tabs(["Gallery", "Details"])
    with tab_gallery:
        cols = st.columns(3)
        for i, (name, data) in enumerate(images.items()):
            with cols[i % 3]:
                st.image(data, caption=name, use_container_width=True)
    with tab_details:
        st.dataframe(pd.DataFrame(details), use_container_width=True)

    if st.button("Clear all images"):
        st.session_state.images = {}
        st.rerun()


# ---------- App entry: login gate + sidebar menu ----------
if not st.session_state.logged_in:
    login_page()
    st.stop()

st.sidebar.title("🎓 College Dashboard")
menu = st.sidebar.radio("Go to", ["Sales Analysis", "Student Profile", "Student Feedback", "Image Upload"])
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

st.title("College Management & Analytics Dashboard")
st.success("Login successful. Welcome, admin!")

{"Sales Analysis": sales_page, "Student Profile": profile_page,
 "Student Feedback": feedback_page, "Image Upload": images_page}[menu]()