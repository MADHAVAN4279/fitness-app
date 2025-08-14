
import streamlit as st
import sqlite3
import pandas as pd

# Database connection
conn = sqlite3.connect('workout_db.db')
cursor = conn.cursor()

# Create tables if they don't exist
cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    password TEXT NOT NULL
                )''')

cursor.execute('''CREATE TABLE IF NOT EXISTS workouts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    type TEXT,
                    duration INTEGER,
                    calories_burned INTEGER,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )''')
conn.commit()

# Helper functions to interact with the database
def check_user_exists(username):
    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    return cursor.fetchone()

def register_user(username, password):
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()

def login_user(username, password):
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    return cursor.fetchone()

def log_workout(user_id, workout_type, duration, calories_burned):
    cursor.execute("INSERT INTO workouts (user_id, type, duration, calories_burned) VALUES (?, ?, ?, ?)",
                   (user_id, workout_type, duration, calories_burned))
    conn.commit()

def get_workouts(user_id):
    cursor.execute("SELECT * FROM workouts WHERE user_id=?", (user_id,))
    return cursor.fetchall()

# Streamlit App Layout
def main():
    st.title("Fitness Tracking App")

    menu = ["Home", "Login", "Register", "Dashboard"]
    choice = st.sidebar.selectbox("Select Activity", menu)

    if choice == "Home":
        st.subheader("Welcome to the Fitness Tracker App!")
        st.write("Track your fitness progress here. You can log workouts, see stats, and much more.")

    elif choice == "Login":
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user = login_user(username, password)
            if user:
                st.success(f"Welcome {username}!")
                st.session_state.user_id = user[0]
                st.session_state.username = username
                st.session_state.logged_in = True
                st.experimental_rerun()
            else:
                st.error("Invalid credentials. Please try again.")

    elif choice == "Register":
        st.subheader("Register")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Register"):
            if check_user_exists(username):
                st.error("Username already exists.")
            else:
                register_user(username, password)
                st.success("Registration successful! Please log in.")

    elif choice == "Dashboard":
        if "logged_in" in st.session_state and st.session_state.logged_in:
            st.subheader("Your Dashboard")
            st.write(f"Welcome {st.session_state.username}!")

            # Log a new workout
            st.subheader("Log Workout")
            workout_type = st.text_input("Workout Type")
            duration = st.number_input("Duration (minutes)", min_value=1)
            calories_burned = st.number_input("Calories Burned", min_value=1)

            if st.button("Log Workout"):
                log_workout(st.session_state.user_id, workout_type, duration, calories_burned)
                st.success("Workout logged successfully!")

            # Display workouts
            st.subheader("Your Workouts")
            workouts = get_workouts(st.session_state.user_id)
            if workouts:
                df = pd.DataFrame(workouts, columns=["ID", "User ID", "Type", "Duration", "Calories Burned"])
                st.dataframe(df)
            else:
                st.write("No workouts logged yet.")
        else:
            st.error("You need to log in first.")

if __name__ == "__main__":
    main()
