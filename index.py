from flask import Flask, render_template, redirect, url_for, request, session, make_response
import mysql.connector
import bcrypt
import string
import random
def connect_to_mysql():
    connection = mysql.connector.connect(
        host='localhost',
        database='safenest_db',
        user='root',
        password=''
    )
    cursor = connection.cursor()
    return cursor, connection

def generatestr(length):
    characters = string.ascii_letters + string.digits  
    random_string = ''.join(random.choice(characters) for _ in range(length))
    return random_string

app = Flask(__name__)
app.secret_key = 'super_secret_key'
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/stlogin', methods = ['GET', 'POST'])
def stlogin():
    error = ''
    if request.method == 'POST':
        stid = request.form['enrol']
        stpass = request.form['pass']
        cursor, connection = connect_to_mysql()
        cursor.execute("SELECT st_pass FROM st_info WHERE enrol_no = %s", (stid,))
        result = cursor.fetchone()
        print('working')

        if result and bcrypt.checkpw(stpass.encode('utf-8'), result[0].encode('utf-8')):
            session['user'] = stid
            return redirect(url_for('stdashboard'))
        else:
            error = 'invalid credentials'
        cursor.close(); connection.close()
    return render_template('stlogin.html', error = error)

@app.route('/tclogin', methods = ['GET', 'POST'])
def tclogin():
    error = ''
    if request.method == 'POST':
        tcid = request.form['tcid']
        tcpass = request.form['pass']
        cursor, connection = connect_to_mysql()
        cursor.execute("SELECT tc_pass FROM tc_info WHERE tc_id = %s", (tcid,))
        result = cursor.fetchone()
        print('working')

        if result and bcrypt.checkpw(tcpass.encode('utf-8'), result[0].encode('utf-8')):
            session['user'] = tcid
            return redirect(url_for('tcdashboard'))
        else:
            error = 'invalid credentials'
        cursor.close(); connection.close()
    return render_template('tclogin.html', error = error)

@app.route('/adlogin', methods = ['GET', 'POST'])
def adlogin():
    error = ''
    if request.method == 'POST':
        adid = request.form['adid']
        adpass = request.form['pass']
        cursor, connection = connect_to_mysql()
        cursor.execute("SELECT ad_pass FROM ad_info WHERE ad_id = %s", (adid,))
        result = cursor.fetchone()
        print('working')

        if result and bcrypt.checkpw(adpass.encode('utf-8'), result[0].encode('utf-8')):
            session['user'] = adid
            return redirect(url_for('addashboard'))
        else:
            error = 'invalid credentials'
        cursor.close(); connection.close()
    return render_template('adlogin.html', error = error)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))



@app.route('/stdashboard', methods=['GET', 'POST'])
def stdashboard():
    if 'user' not in session:
        return redirect(url_for('stlogin'))
    cursor, connection = connect_to_mysql()
    cursor.execute('SELECT st_name FROM st_info WHERE enrol_no = %s', (session['user'],))
    st_name = cursor.fetchone()[0]
    print('st_name')
    if request.method == 'POST':
        complaint_type = request.form.get('complaintType')
        complaint_text = request.form.get('complaintText')
        recipient = request.form['recipient']
        print(recipient)
        if recipient != '':
            randomid = generatestr(6)
            st_name = "User_" + randomid
        
        cursor.execute('INSERT INTO complaints (com_type, com_recipient, com_sender, com_content) VALUES ( %s, %s, %s, %s)',(complaint_type, recipient,st_name,complaint_text ))
        connection.commit()
    
    cursor.close(); connection.close()
    return render_template('stdashboard.html', st_name = st_name)

    
@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

@app.route('/tcdashboard', methods=['GET'])
def tcdashboard():
    if 'user' not in session:
        return redirect(url_for('index'))

    cursor, conn = connect_to_mysql()
    cursor = conn.cursor(buffered=True, dictionary=True)

    cursor.execute('SELECT tc_name FROM tc_info WHERE tc_id = %s', (session['user'],))
    row = cursor.fetchone()
    tc_name = row['tc_name']

    cursor.execute(
      '''
      SELECT
        com_id,
        com_type,
        com_sender,
        com_content
      FROM complaints
      '''
    )
    complaints = cursor.fetchall()  # List of tuples
    return render_template('tcdashboard.html', complaints=complaints, tc_name=tc_name)


@app.route('/addashboard')
def addashboard():
    if 'user' not in session:
        return redirect(url_for('index'))
    
    cursor, conn = connect_to_mysql()
    cursor = conn.cursor(buffered=True, dictionary=True)

    cursor.execute('SELECT ad_name FROM ad_info WHERE ad_id = %s', (session['user'],))
    row = cursor.fetchone()
    ad_name = row['ad_name']

    cursor.execute(
      '''
      SELECT
        com_id,
        com_type,
        com_sender,
        com_content
      FROM complaints
      '''
    )
    complaints = cursor.fetchall()  # List of tuples
    return render_template('addashboard.html', complaints = complaints, ad_name = ad_name)

@app.route('/resolve', methods=['POST'])
def resolve():
    complaint_id = request.args.get('complaint_id')
    if complaint_id is None:
        # Handle error or redirect
        return redirect(url_for('addashboard'))

    cursor, conn = connect_to_mysql()
    cursor.execute('DELETE FROM complaints WHERE com_id = %s', (complaint_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('addashboard'))


if __name__ == '__main__':
    app.run(debug=True)