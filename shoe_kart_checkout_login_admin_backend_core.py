# ShoeKart - Full Business Backend (Checkout + Login + Admin)
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'shoekart_secret'
DB = 'shoekart.db'

# ---------------- DB ----------------
def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- HOME ----------------
@app.route('/')
def home():
    con = db()
    products = con.execute('SELECT * FROM products').fetchall()
    con.close()
    return render_template('index.html', products=products)

# ---------------- CART ----------------
@app.route('/add_to_cart/<int:pid>')
def add_to_cart(pid):
    cart = session.get('cart', [])
    cart.append(pid)
    session['cart'] = cart
    return redirect('/cart')

@app.route('/cart')
def cart():
    cart = session.get('cart', [])
    if not cart:
        return render_template('cart.html', products=[])
    q = ','.join('?'*len(cart))
    con = db()
    products = con.execute(f'SELECT * FROM products WHERE id IN ({q})', cart).fetchall()
    con.close()
    return render_template('cart.html', products=products)

# ---------------- CHECKOUT ----------------
@app.route('/checkout', methods=['GET','POST'])
def checkout():
    if request.method == 'POST':
        name = request.form['name']
        address = request.form['address']
        payment = request.form['payment']
        con = db()
        con.execute('INSERT INTO orders (name,address,payment) VALUES (?,?,?)',
                    (name,address,payment))
        con.commit()
        con.close()
        session.pop('cart', None)
        return render_template('success.html')
    return render_template('checkout.html')

# ---------------- AUTH ----------------
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        con = db()
        con.execute('INSERT INTO users (username,password) VALUES (?,?)',(u,p))
        con.commit(); con.close()
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        con = db()
        user = con.execute('SELECT * FROM users WHERE username=? AND password=?',(u,p)).fetchone()
        con.close()
        if user:
            session['user']=u
            return redirect('/')
    return render_template('login.html')

# ---------------- ADMIN ----------------
@app.route('/admin')
def admin():
    con = db()
    orders = con.execute('SELECT * FROM orders').fetchall()
    con.close()
    return render_template('admin.html', orders=orders)

# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=10000)

"""
CREATE TABLE users(id INTEGER PRIMARY KEY, username TEXT, password TEXT);
CREATE TABLE orders(id INTEGER PRIMARY KEY, name TEXT, address TEXT, payment TEXT);
"""
