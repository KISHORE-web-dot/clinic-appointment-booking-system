import os
import mysql.connector
from datetime import date, datetime

# ================= STORAGE MODE =================
print("Choose Storage Mode")
print("1. File Handling")
print("2. MySQL Database")
MODE = input("Enter choice (1/2): ").strip()

if MODE not in ("1", "2"):
    print("Invalid Mode")
    exit()

# ================= FILE CONFIG =================
PATIENT_FILE = "patients.txt"
DOCTOR_FILE = "doctors.txt"
APPOINT_FILE = "appointments.txt"

# ================= MYSQL CONFIG =================
def db_connect():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="root@1234",
        database="clinic_db"
    )

# ================= COMMON UTIL =================
def generate_id(filename):
    if not os.path.exists(filename):
        return 1
    with open(filename, "r") as f:
        return len(f.readlines()) + 1

# ================= PATIENT =================
def add_patient():
    name = input("Name: ")
    age = int(input("Age: "))
    gender = input("Gender: ")
    phone = input("Phone: ")
    address = input("Address: ")

    if MODE == "1":
        pid = generate_id(PATIENT_FILE)
        with open(PATIENT_FILE, "a") as f:
            f.write(f"{pid}|{name}|{age}|{gender}|{phone}|{address}\n")
    else:
        db = db_connect()
        cur = db.cursor()
        cur.execute(
            "INSERT INTO patients (name, age, gender, phone, address) VALUES (%s,%s,%s,%s,%s)",
            (name, age, gender, phone, address)
        )
        db.commit()
        cur.close()
        db.close()

    print("✅ Patient Added")

def view_patients():
    if MODE == "1":
        if not os.path.exists(PATIENT_FILE):
            print("No patient records")
            return
        with open(PATIENT_FILE) as f:
            for line in f:
                print(line.replace("|", " | "))
    else:
        db = db_connect()
        cur = db.cursor()
        cur.execute("SELECT * FROM patients")
        for row in cur.fetchall():
            print(row)
        cur.close()
        db.close()

# ================= DOCTOR =================
def add_doctor():
    name = input("Doctor Name: ")
    spec = input("Specialization: ")
    time = input("Available Time Slot: ")

    if MODE == "1":
        did = generate_id(DOCTOR_FILE)
        with open(DOCTOR_FILE, "a") as f:
            f.write(f"{did}|{name}|{spec}|{time}\n")
    else:
        db = db_connect()
        cur = db.cursor()
        cur.execute(
            "INSERT INTO doctors (doctor_name, specialization, available_time_slot) VALUES (%s,%s,%s)",
            (name, spec, time)
        )
        db.commit()
        cur.close()
        db.close()

    print("✅ Doctor Added")

def view_doctors():
    if MODE == "1":
        if not os.path.exists(DOCTOR_FILE):
            print("No doctor records")
            return
        with open(DOCTOR_FILE) as f:
            for line in f:
                print(line.replace("|", " | "))
    else:
        db = db_connect()
        cur = db.cursor()
        cur.execute("SELECT * FROM doctors")
        for row in cur.fetchall():
            print(row)
        cur.close()
        db.close()

# ================= APPOINTMENT =================
def book_appointment():
    pid = int(input("Patient ID: "))
    did = int(input("Doctor ID: "))
    adate_str = input("Appointment Date (YYYY-MM-DD): ")
    atime = input("Appointment Time (HH:MM): ")

    # ---- DATE VALIDATION ----
    try:
        adate = datetime.strptime(adate_str, "%Y-%m-%d").date()
    except ValueError:
        print("❌ Invalid date format")
        return

    if MODE == "1":
        if os.path.exists(APPOINT_FILE):
            with open(APPOINT_FILE, "r") as f:
                for line in f:
                    d = line.strip().split("|")
                    if d[2] == str(did) and d[3] == adate_str and d[4] == atime and d[5] == "Booked":
                        print("❌ Slot already booked")
                        return

        aid = generate_id(APPOINT_FILE)
        with open(APPOINT_FILE, "a") as f:
            f.write(f"{aid}|{pid}|{did}|{adate_str}|{atime}|Booked\n")

    else:
        db = db_connect()
        cur = db.cursor()

        cur.execute("""
            SELECT 1 FROM appointments
            WHERE doctor_id=%s AND appointment_date=%s
            AND appointment_time=%s AND status='Booked'
        """, (did, adate, atime))

        if cur.fetchone():
            print("❌ Slot already booked")
            cur.close()
            db.close()
            return

        cur.execute("""
            INSERT INTO appointments
            (patient_id, doctor_id, appointment_date, appointment_time, status)
            VALUES (%s,%s,%s,%s,'Booked')
        """, (pid, did, adate, atime))

        db.commit()
        cur.close()
        db.close()

    print("✅ Appointment Booked Successfully")

def cancel_appointment():
    aid = int(input("Appointment ID: "))

    if MODE == "1":
        if not os.path.exists(APPOINT_FILE):
            print("No appointments")
            return

        lines = open(APPOINT_FILE).readlines()
        with open(APPOINT_FILE, "w") as f:
            for line in lines:
                if line.startswith(str(aid) + "|"):
                    p = line.strip().split("|")
                    p[5] = "Cancelled"
                    f.write("|".join(p) + "\n")
                else:
                    f.write(line)
    else:
        db = db_connect()
        cur = db.cursor()
        cur.execute(
            "UPDATE appointments SET status='Cancelled' WHERE appointment_id=%s",
            (aid,)
        )
        db.commit()
        cur.close()
        db.close()

    print("✅ Appointment Cancelled")

def today_appointments():
    today = date.today()

    if MODE == "1":
        if not os.path.exists(APPOINT_FILE):
            print("No appointments")
            return
        with open(APPOINT_FILE) as f:
            for line in f:
                if str(today) in line and "Booked" in line:
                    print(line.replace("|", " | "))
    else:
        db = db_connect()
        cur = db.cursor()
        cur.execute("""
            SELECT appointment_id, patient_id, doctor_id, appointment_time
            FROM appointments
            WHERE appointment_date=%s AND status='Booked'
        """, (today,))
        for row in cur.fetchall():
            print(row)
        cur.close()
        db.close()

# ================= MAIN MENU =================
def main_menu():
    while True:
        print("\n--- Clinic Appointment System ---")
        print("1. Add Patient")
        print("2. View Patients")
        print("3. Add Doctor")
        print("4. View Doctors")
        print("5. Book Appointment")
        print("6. Cancel Appointment")
        print("7. Today's Appointments")
        print("0. Exit")

        ch = input("Enter choice: ")

        if ch == '1': add_patient()
        elif ch == '2': view_patients()
        elif ch == '3': add_doctor()
        elif ch == '4': view_doctors()
        elif ch == '5': book_appointment()
        elif ch == '6': cancel_appointment()
        elif ch == '7': today_appointments()
        elif ch == '0':
            print("Thank You")
            break
        else:
            print("Invalid Choice")

main_menu()
