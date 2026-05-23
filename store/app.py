# app.py
"""
Hybrid Store Management - simplified Flask app with CRUD for:
customers, products, orders(+order_items), inventory, users

How it is organized:
- Each entity has three pages: list (read), add (create), edit (update)
- Delete is handled via POST forms for safety
- No authentication (you said drop it) — simple demo app
"""

from flask import Flask, render_template, request, redirect, url_for, flash
from db_connect import get_db_connection

app = Flask(__name__)
app.secret_key = "demo_secret_key"  # only for flash messages in local demo

# ---------- Home & Dashboard ----------
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


# ---------- CUSTOMERS CRUD ----------
@app.route('/customers')
def customers_list():
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM customers")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('customers/list.html', customers=rows)

@app.route('/customers/add', methods=('GET','POST'))
def customers_add():
    if request.method == 'POST':
        
        # Customer form data
        name = request.form['name']
        address = request.form.get('address', '')
        vip = 1 if request.form.get('vip') == 'on' else 0

        # Auto-create user for the customer
        username = name.lower().replace(" ", "")      # simple username
        password = "1234"                             # default password
        email = ""
        phone = ""
        role = "Customer"

        conn = get_db_connection()
        cur = conn.cursor()

        # 1️⃣ Insert into users table
        cur.execute("""
            INSERT INTO users (username, password, role, email, phone)
            VALUES (%s, %s, %s, %s, %s)
        """, (username, password, role, email, phone))

        user_id = cur.lastrowid  # Get the auto-generated user ID

        # 2️⃣ Insert into customers table linked with user_id
        cur.execute("""
            INSERT INTO customers (name, address, vip_status, user_id)
            VALUES (%s, %s, %s, %s)
        """, (name, address, vip, user_id))

        conn.commit()
        cur.close()
        conn.close()

        flash("Customer + linked User created successfully!", "success")
        return redirect(url_for('customers_list'))

    return render_template('customers/add.html')



@app.route('/customers/edit/<int:cid>', methods=('GET','POST'))
def customers_edit(cid):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    if request.method == 'POST':
        name = request.form['name']
        address = request.form.get('address','')
        vip = 1 if request.form.get('vip') == 'on' else 0
        user_id = request.form.get('user_id') or None
        cur.execute("UPDATE customers SET name=%s,address=%s,vip_status=%s,user_id=%s WHERE customer_id=%s",
                    (name, address, vip, user_id, cid))
        conn.commit()
        cur.close()
        conn.close()
        flash('Customer updated', 'success')
        return redirect(url_for('customers_list'))

    # GET -> fetch record and show edit form
    cur.execute("SELECT * FROM customers WHERE customer_id=%s", (cid,))
    customer = cur.fetchone()
    cur.close()
    conn.close()
    if not customer:
        flash('Customer not found', 'danger')
        return redirect(url_for('customers_list'))
    return render_template('customers/edit.html', customer=customer)
@app.route('/customers/delete/<int:cid>', methods=('POST',))
def customers_delete(cid):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    # Get the linked user ID
    cur.execute("SELECT user_id FROM customers WHERE customer_id=%s", (cid,))
    row = cur.fetchone()

    if row:
        user_id = row['user_id']
    else:
        user_id = None

    # Delete customer
    cur.execute("DELETE FROM customers WHERE customer_id=%s", (cid,))

    # Delete linked user
    if user_id:
        cur.execute("DELETE FROM users WHERE user_id=%s", (user_id,))

    conn.commit()
    cur.close()
    conn.close()

    flash("Customer and linked User deleted!", "warning")
    return redirect(url_for('customers_list'))

# -----------------------
# PRODUCTS CRUD
# -----------------------
@app.route('/products')
def products_list():
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM products")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('products/list.html', products=rows)

@app.route('/products/add', methods=('GET','POST'))
def products_add():
    if request.method == 'POST':
        pname = request.form['product_name']
        category = request.form.get('category','')
        price = request.form.get('price') or 0
        expiry_date = request.form.get('expiry_date') or None
        description = request.form.get('description','')
        is_available = 1 if request.form.get('is_available') == 'on' else 0

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""INSERT INTO products (product_name, category, price, expiry_date, description, is_available)
                       VALUES (%s,%s,%s,%s,%s,%s)""",
                    (pname, category, price, expiry_date, description, is_available))
        conn.commit()
        cur.close()
        conn.close()
        flash('Product added', 'success')
        return redirect(url_for('products_list'))

    return render_template('products/add.html')

@app.route('/products/edit/<int:pid>', methods=('GET','POST'))
def products_edit(pid):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    if request.method == 'POST':
        pname = request.form['product_name']
        category = request.form.get('category','')
        price = request.form.get('price') or 0
        expiry_date = request.form.get('expiry_date') or None
        description = request.form.get('description','')
        is_available = 1 if request.form.get('is_available') == 'on' else 0

        cur.execute("""UPDATE products SET product_name=%s, category=%s, price=%s, expiry_date=%s, description=%s, is_available=%s
                       WHERE product_id=%s""",
                    (pname, category, price, expiry_date, description, is_available, pid))
        conn.commit()
        cur.close()
        conn.close()
        flash('Product updated', 'success')
        return redirect(url_for('products_list'))

    # GET -> fetch product to edit
    cur.execute("SELECT * FROM products WHERE product_id=%s", (pid,))
    product = cur.fetchone()
    cur.close()
    conn.close()
    if not product:
        flash('Product not found', 'danger')
        return redirect(url_for('products_list'))
    return render_template('products/edit.html', product=product)

@app.route('/products/delete/<int:pid>', methods=('POST',))
def products_delete(pid):
    conn = get_db_connection()
    cur = conn.cursor()
    # Optionally: check / cascade order_items or inventory first if referential constraints exist
    cur.execute("DELETE FROM products WHERE product_id=%s", (pid,))
    conn.commit()
    cur.close()
    conn.close()
    flash('Product deleted', 'warning')
    return redirect(url_for('products_list'))


# -----------------------
# USERS CRUD
# -----------------------
@app.route('/users')
def users_list():
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users")
    users = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('users/list.html', users=users)


@app.route('/users/add', methods=('GET','POST'))
def users_add():
    if request.method == 'POST':
        
        username = request.form['username']
        password = request.form['password']
        role = request.form.get('role', 'Customer')
        email = request.form.get('email', '')
        phone = request.form.get('phone', '')

        conn = get_db_connection()
        cur = conn.cursor()

        # 1️⃣ Insert into users table
        cur.execute("""
            INSERT INTO users (username, password, role, email, phone)
            VALUES (%s, %s, %s, %s, %s)
        """, (username, password, role, email, phone))

        user_id = cur.lastrowid

        # 2️⃣ Only create customer record if role = 'Customer'
        if role == 'Customer':
            cur.execute("""
                INSERT INTO customers (name, address, vip_status, user_id)
                VALUES (%s, '', 0, %s)
            """, (username, user_id))

        conn.commit()
        cur.close()
        conn.close()

        flash("User added (Customer auto-created if applicable)", "success")
        return redirect(url_for('users_list'))

    return render_template('users/add.html')



@app.route('/users/edit/<int:uid>', methods=('GET','POST'))
def users_edit(uid):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form.get('role', 'Customer')
        email = request.form.get('email', '')
        phone = request.form.get('phone', '')

        cur.execute("""
            UPDATE users SET username=%s, password=%s, role=%s, email=%s, phone=%s
            WHERE user_id=%s
        """, (username, password, role, email, phone, uid))

        conn.commit()
        cur.close()
        conn.close()

        flash("User updated!", "info")
        return redirect(url_for('users_list'))

    # GET — load existing user
    cur.execute("SELECT * FROM users WHERE user_id=%s", (uid,))
    user = cur.fetchone()
    cur.close()
    conn.close()

    if not user:
        flash("User not found", "danger")
        return redirect(url_for('users_list'))

    return render_template('users/edit.html', user=user)
@app.route('/users/delete/<int:uid>', methods=('POST',))
def users_delete(uid):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM users WHERE user_id=%s", (uid,))

    conn.commit()
    cur.close()
    conn.close()

    flash("User deleted!", "warning")
    return redirect(url_for('users_list'))



# -----------------------
# ORDERS CRUD
# -----------------------

@app.route('/orders')
def orders_list():
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    # JOIN customers for readable name
    cur.execute("""
        SELECT o.order_id, o.order_date, o.subtotal, o.discount, 
               o.tax_rate, o.total_amount, o.payment_mode, 
               o.delivery_status, c.name AS customer_name
        FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        ORDER BY o.order_id DESC
    """)
    orders = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('orders/list.html', orders=orders)


@app.route('/orders/add', methods=('GET', 'POST'))
def orders_add():
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)

    if request.method == 'POST':
        customer_id = request.form['customer_id']
        product_id = request.form['product_id']
        quantity = int(request.form['quantity'])

        # Get product price
        cur.execute("SELECT price FROM products WHERE product_id=%s", (product_id,))
        price = float(cur.fetchone()['price'])

        subtotal = price * quantity
        discount = float(request.form.get('discount') or 0)
        tax_rate = float(request.form.get('tax_rate') or 0)

        total = subtotal - discount + (subtotal * tax_rate / 100)

        # Insert into orders table
        cur.execute("""
            INSERT INTO orders (customer_id, subtotal, discount, tax_rate, 
                                total_amount, payment_mode, delivery_status)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (customer_id, subtotal, discount, tax_rate, total,
              request.form.get('payment_mode'), 'Pending'))

        order_id = cur.lastrowid

        # Insert into order_items table
        cur.execute("""
            INSERT INTO order_items (order_id, product_id, quantity, price_per_item)
            VALUES (%s,%s,%s,%s)
        """, (order_id, product_id, quantity, price))

        # Reduce stock in inventory
        cur.execute("""
            UPDATE inventory 
            SET stock_quantity = stock_quantity - %s 
            WHERE product_id=%s
        """, (quantity, product_id))

        conn.commit()
        cur.close()
        conn.close()

        flash("Order created successfully!", "success")
        return redirect(url_for('orders_list'))

    # GET → load dropdown filters
    cur.execute("SELECT customer_id, name FROM customers")
    customers = cur.fetchall()

    cur.execute("SELECT product_id, product_name, price FROM products WHERE is_available=1")
    products = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('orders/add.html', customers=customers, products=products)


@app.route('/orders/delete/<int:oid>', methods=('POST',))
def orders_delete(oid):
    conn = get_db_connection()
    cur = conn.cursor()

    # Delete dependent order items first
    cur.execute("DELETE FROM order_items WHERE order_id=%s", (oid,))
    cur.execute("DELETE FROM orders WHERE order_id=%s", (oid,))

    conn.commit()
    cur.close()
    conn.close()

    flash("Order deleted!", "warning")
    return redirect(url_for('orders_list'))


if __name__ == '__main__':
    # debug True is fine for local demo; disable in production
    app.run(debug=True, port=5000)
