import certifi
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]





def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 4000)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        ssl_ca=certifi.where(),
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )

#  HOME PAGE
@app.route('/')
def home():
    return render_template('index.html')


#  PATIENT PAGE
@app.route('/patient')
def patient():
    return render_template('patient.html')


#  APPOINTMENT PAGE 
@app.route('/appointment')
def appointment():
    db = get_db()
    cursor = db.cursor()

    # Fetch patients
    cursor.execute("SELECT p_id, p_name FROM patient_pro")
    patients = cursor.fetchall()

    # Fetch doctors
    cursor.execute("SELECT d_id, d_name FROM doctor_pro")
    doctors = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template('appointment.html', patients=patients, doctors=doctors)


#  BILLING PAGE
@app.route('/billing')
def billing():
    return render_template('billing.html')

#  TREATMENT PAGE
@app.route('/treatment')
def treatment():
    db = get_db()
    cursor = db.cursor()

    # fetch appointment IDs
    cursor.execute("SELECT a_id FROM appointment_pro")
    appointments = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template('treatment.html', appointments=appointments)


@app.route('/view_patients')
def view_patients():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM patient_pro")
    patients = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template('view_patients.html', patients=patients)

@app.route('/delete_patient/<int:id>')
def delete_patient(id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM patient_pro WHERE p_id=%s", (id,))
    db.commit()

    cursor.close()
    db.close()

    flash("Patient Deleted Successfully!")
    return redirect(url_for('view_patients'))


@app.route('/edit_patient/<int:id>')
def edit_patient(id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM patient_pro WHERE p_id=%s", (id,))
    patient = cursor.fetchone()

    cursor.close()
    db.close()

    return render_template('edit_patient.html', patient=patient)




@app.route('/add_patient', methods=['POST'])
def add_patient():
    db = get_db()
    cursor = db.cursor()

    name = request.form['name']
    age = request.form['age']
    gender = request.form['gender']
    phone = request.form['phone']

    query = "INSERT INTO patient_pro (p_name, p_age, p_gender, p_phone) VALUES (%s,%s,%s,%s)"
    cursor.execute(query, (name, age, gender, phone))
    db.commit()

    cursor.close()
    db.close()
    flash("✅ Patient Registered Successfully!")
    return redirect(url_for('patient'))



@app.route('/add_appointment', methods=['POST'])
def add_appointment():
    db = get_db()
    cursor = db.cursor()

    p_id = request.form['p_id']
    d_id = request.form['d_id']

    query = "INSERT INTO appointment_pro (p_id, d_id) VALUES (%s,%s)"
    cursor.execute(query, (p_id, d_id))
    db.commit()

    cursor.close()
    db.close()
    flash("✅ Appointment Booked Successfully!")
    return redirect(url_for('appointment'))



@app.route('/add_billing', methods=['POST'])
def add_billing():
    db = get_db()
    cursor = db.cursor()

    p_id = request.form['p_id']
    amt = request.form['amt']
    desc = request.form['description']

    query = "INSERT INTO billing_pro (p_id, amt, description) VALUES (%s,%s,%s)"
    cursor.execute(query, (p_id, amt, desc))
    db.commit()

    cursor.close()
    db.close()
    flash("✅ Billing generated Successfully!")
    return redirect(url_for('billing'))



@app.route('/add_treatment', methods=['POST'])
def add_treatment():
    db = get_db()
    cursor = db.cursor()

    a_id = request.form['a_id']
    disease = request.form['disease']
    treatment_gn = request.form['treatment_gn']

    query = "INSERT INTO treatment_pro (a_id, disease, treatment_gn) VALUES (%s,%s,%s)"
    cursor.execute(query, (a_id, disease, treatment_gn))
    db.commit()

    cursor.close()
    db.close()

    flash("✅ Treatment Added Successfully!")
    return redirect(url_for('treatment'))

@app.route('/update_patient/<int:id>', methods=['POST'])
def update_patient(id):
    db = get_db()
    cursor = db.cursor()

    name = request.form['name']
    age = request.form['age']
    gender = request.form['gender']
    phone = request.form['phone']

    query = """UPDATE patient_pro 
               SET p_name=%s, p_age=%s, p_gender=%s, p_phone=%s 
               WHERE p_id=%s"""

    cursor.execute(query, (name, age, gender, phone, id))
    db.commit()

    cursor.close()
    db.close()

    flash("✏️ Patient Updated Successfully!")
    return redirect(url_for('view_patients'))
    

if __name__ == '__main__':
    app.run(debug=True)