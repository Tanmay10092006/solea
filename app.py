from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'solea-luxury-secret-key-2024'
DB = os.path.join(os.path.dirname(__file__), 'solea.db')

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            image_url TEXT NOT NULL,
            sizes TEXT DEFAULT "6,7,8,9,10,11,12",
            featured INTEGER DEFAULT 0,
            stock INTEGER DEFAULT 50,
            tag TEXT DEFAULT ""
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            items TEXT NOT NULL,
            total REAL NOT NULL,
            address TEXT NOT NULL,
            status TEXT DEFAULT "confirmed",
            created_at TEXT
        );
    ''')
    conn.commit()
    seed_data(conn)
    conn.close()

def seed_data(conn):
    c = conn.cursor()
    if c.execute('SELECT COUNT(*) FROM products').fetchone()[0] == 0:
        products = [
            ('The Obsidian Runner', 32900, 'Engineered for the relentless. The Obsidian Runner features our proprietary CarbonFlex sole with reactive cushioning technology. Hand-stitched premium suede upper with aerospace-grade lace eyelets. Every detail serves a purpose.', 'Running', 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=800&q=80', '7,8,9,10,11', 1, 30, 'Bestseller'),
            ('Blanc Edition', 28500, 'Silence in design. The Blanc Edition is our purest expression of minimalism — a full-grain leather upper, cloud-molded insole, and a sole so clean it whispers luxury. Wear it everywhere. Apologize to no one.', 'Lifestyle', 'https://images.unsplash.com/photo-1515955656352-a1fa3ffcd111?w=800&q=80', '6,7,8,9,10,11,12', 1, 45, 'New'),
            ('Apex Noir', 41200, 'Performance without compromise. The Apex Noir is built for those who demand more. Its dual-density midsole absorbs impact while the knit upper breathes intelligently with your stride.', 'Training', 'https://images.unsplash.com/photo-1600269452121-4f2416e55c28?w=800&q=80', '7,8,9,10,11,12', 1, 15, 'Limited'),
            ('Velours Classic', 19900, 'A reinterpretation of the classic court silhouette. Premium microsuede with contrast stitching, a clean profile, and a cushioned sockliner designed for all-day wear. Effortless elegance.', 'Lifestyle', 'https://images.unsplash.com/photo-1491553895911-0055eca6402d?w=800&q=80', '6,7,8,9,10,11', 1, 60, ''),
            ('Terra Drift', 24700, 'Where the trail meets the street. The Terra Drift blends technical outdoor performance with clean urban aesthetics. Vibram-inspired outsole, waterproof membrane, premium leather collar.', 'Outdoor', 'https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?w=800&q=80', '7,8,9,10,11,12', 1, 25, ''),
            ('Lumina Low', 22400, 'Light as air, fast as intention. The Lumina Low strips away excess — a responsive foam plate, breathable mesh upper, and an aesthetic that turns heads on the track.', 'Running', 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=800&q=80', '6,7,8,9,10,11', 0, 40, ''),
            ('Creme Heritage', 35600, 'Some designs transcend time. The Creme Heritage draws from our archive, reimagined with modern materials. Italian leather upper, Goodyear welt construction, and a profile that needs no introduction.', 'Lifestyle', 'https://images.unsplash.com/photo-1460353581641-37baddab0fa2?w=800&q=80', '6,7,8,9,10,11,12', 0, 20, 'Archive'),
            ('Shadow GTX', 38100, 'Engineered in the dark. The Shadow GTX is our most technical training shoe, featuring a 3D-knit upper, Gore-Tex membrane, and a multi-zone carbon fiber plate for explosive energy return.', 'Training', 'https://images.unsplash.com/photo-1539185441755-769473a23570?w=800&q=80', '7,8,9,10,11', 0, 18, 'Pro'),
        ]
        c.executemany('INSERT INTO products (name,price,description,category,image_url,sizes,featured,stock,tag) VALUES (?,?,?,?,?,?,?,?,?)', products)
    if c.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 0:
        pw = generate_password_hash('admin123')
        c.execute("INSERT INTO users (name,email,password,is_admin) VALUES ('Admin','admin@solea.com',?,1)", (pw,))
    conn.commit()

def get_cart():
    return session.get('cart', {})

def cart_count():
    return sum(item['quantity'] for item in get_cart().values())

def cart_total():
    return sum(item['price'] * item['quantity'] for item in get_cart().values())

@app.context_processor
def inject_cart():
    return dict(cart_count=cart_count(), cart_total=cart_total())

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue.')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('is_admin'):
            flash('Access denied.')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated

@app.route('/')
def index():
    conn = get_db()
    featured = conn.execute('SELECT * FROM products WHERE featured=1 LIMIT 6').fetchall()
    categories = [r[0] for r in conn.execute('SELECT DISTINCT category FROM products').fetchall()]
    conn.close()
    return render_template('index.html', featured=featured, categories=categories)

@app.route('/products')
def products():
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    conn = get_db()
    if category and search:
        rows = conn.execute("SELECT * FROM products WHERE category=? AND name LIKE ?", (category, f'%{search}%')).fetchall()
    elif category:
        rows = conn.execute("SELECT * FROM products WHERE category=?", (category,)).fetchall()
    elif search:
        rows = conn.execute("SELECT * FROM products WHERE name LIKE ?", (f'%{search}%',)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM products").fetchall()
    categories = [r[0] for r in conn.execute('SELECT DISTINCT category FROM products').fetchall()]
    conn.close()
    return render_template('products.html', products=rows, categories=categories,
                           selected_category=category, search=search)

@app.route('/product/<int:pid>')
def product_detail(pid):
    conn = get_db()
    product = conn.execute('SELECT * FROM products WHERE id=?', (pid,)).fetchone()
    if not product:
        conn.close()
        return "Not found", 404
    sizes = product['sizes'].split(',')
    related = conn.execute('SELECT * FROM products WHERE category=? AND id!=? LIMIT 3', (product['category'], pid)).fetchall()
    conn.close()
    return render_template('product_detail.html', product=product, sizes=sizes, related=related)

@app.route('/cart')
def cart():
    return render_template('cart.html', items=list(get_cart().values()), total=cart_total())

@app.route('/cart/add', methods=['POST'])
def add_to_cart():
    pid = request.form.get('product_id')
    size = request.form.get('size')
    qty = int(request.form.get('quantity', 1))
    conn = get_db()
    product = conn.execute('SELECT * FROM products WHERE id=?', (pid,)).fetchone()
    conn.close()
    if not product:
        return jsonify({'error': 'Not found'}), 404
    cart = get_cart()
    key = f"{pid}_{size}"
    if key in cart:
        cart[key]['quantity'] += qty
    else:
        cart[key] = {'product_id': int(pid), 'name': product['name'], 'price': product['price'],
                     'size': size, 'quantity': qty, 'image': product['image_url'], 'key': key}
    session['cart'] = cart
    session.modified = True
    return jsonify({'success': True, 'count': cart_count()})

@app.route('/cart/remove', methods=['POST'])
def remove_from_cart():
    key = request.form.get('key')
    cart = get_cart()
    cart.pop(key, None)
    session['cart'] = cart
    session.modified = True
    return jsonify({'success': True, 'count': cart_count(), 'total': cart_total()})

@app.route('/cart/update', methods=['POST'])
def update_cart():
    key = request.form.get('key')
    qty = int(request.form.get('quantity', 1))
    cart = get_cart()
    if key in cart:
        if qty <= 0:
            del cart[key]
        else:
            cart[key]['quantity'] = qty
    session['cart'] = cart
    session.modified = True
    item_total = cart[key]['price'] * qty if key in cart else 0
    return jsonify({'success': True, 'count': cart_count(), 'total': cart_total(), 'item_total': item_total})

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE email=?', (request.form.get('email'),)).fetchone()
        conn.close()
        if user and check_password_hash(user['password'], request.form.get('password')):
            session.update({'user_id': user['id'], 'user_name': user['name'], 'is_admin': bool(user['is_admin'])})
            flash('Welcome back.')
            return redirect(url_for('index'))
        flash('Invalid credentials.')
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if 'user_id' in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        name, email, password = request.form.get('name'), request.form.get('email'), request.form.get('password')
        conn = get_db()
        if conn.execute('SELECT id FROM users WHERE email=?', (email,)).fetchone():
            conn.close()
            flash('Email already registered.')
            return render_template('signup.html')
        conn.execute('INSERT INTO users (name,email,password) VALUES (?,?,?)', (name, email, generate_password_hash(password)))
        conn.commit()
        user = conn.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
        conn.close()
        session.update({'user_id': user['id'], 'user_name': user['name'], 'is_admin': False})
        flash('Welcome to SOLEA.')
        return redirect(url_for('index'))
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart = get_cart()
    if not cart:
        return redirect(url_for('cart'))
    if request.method == 'POST':
        address = f"{request.form.get('address')}, {request.form.get('city')}, {request.form.get('state')} - {request.form.get('pincode')}"
        conn = get_db()
        conn.execute('INSERT INTO orders (user_id,items,total,address,status,created_at) VALUES (?,?,?,?,?,?)',
                     (session['user_id'], json.dumps(list(cart.values())), cart_total(), address, 'confirmed', datetime.now().strftime('%B %d, %Y')))
        conn.commit()
        oid = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
        conn.close()
        session['cart'] = {}
        session.modified = True
        return redirect(url_for('order_success', order_id=oid))
    return render_template('checkout.html', cart=cart, total=cart_total())

@app.route('/order/success/<int:order_id>')
@login_required
def order_success(order_id):
    conn = get_db()
    order = conn.execute('SELECT * FROM orders WHERE id=?', (order_id,)).fetchone()
    conn.close()
    if not order:
        return redirect(url_for('index'))
    return render_template('order_success.html', order=order, items=json.loads(order['items']))

@app.route('/admin')
@admin_required
def admin():
    conn = get_db()
    products = conn.execute('SELECT * FROM products').fetchall()
    orders = conn.execute('SELECT * FROM orders ORDER BY id DESC LIMIT 20').fetchall()
    users_count = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    conn.close()
    return render_template('admin.html', products=products, orders=orders, users_count=users_count)

@app.route('/admin/product/add', methods=['GET', 'POST'])
@admin_required
def admin_add_product():
    if request.method == 'POST':
        conn = get_db()
        conn.execute('INSERT INTO products (name,price,description,category,image_url,sizes,featured,stock,tag) VALUES (?,?,?,?,?,?,?,?,?)',
                     (request.form.get('name'), float(request.form.get('price')), request.form.get('description'),
                      request.form.get('category'), request.form.get('image_url'),
                      request.form.get('sizes', '6,7,8,9,10,11,12'),
                      1 if request.form.get('featured') else 0,
                      int(request.form.get('stock', 50)), request.form.get('tag', '')))
        conn.commit()
        conn.close()
        flash('Product added.')
        return redirect(url_for('admin'))
    return render_template('admin_product_form.html', product=None)

@app.route('/admin/product/edit/<int:pid>', methods=['GET', 'POST'])
@admin_required
def admin_edit_product(pid):
    conn = get_db()
    product = conn.execute('SELECT * FROM products WHERE id=?', (pid,)).fetchone()
    if request.method == 'POST':
        conn.execute('UPDATE products SET name=?,price=?,description=?,category=?,image_url=?,sizes=?,featured=?,stock=?,tag=? WHERE id=?',
                     (request.form.get('name'), float(request.form.get('price')), request.form.get('description'),
                      request.form.get('category'), request.form.get('image_url'), request.form.get('sizes'),
                      1 if request.form.get('featured') else 0,
                      int(request.form.get('stock', 50)), request.form.get('tag', ''), pid))
        conn.commit()
        conn.close()
        flash('Product updated.')
        return redirect(url_for('admin'))
    conn.close()
    return render_template('admin_product_form.html', product=product)

@app.route('/admin/product/delete/<int:pid>', methods=['POST'])
@admin_required
def admin_delete_product(pid):
    conn = get_db()
    conn.execute('DELETE FROM products WHERE id=?', (pid,))
    conn.commit()
    conn.close()
    flash('Product deleted.')
    return redirect(url_for('admin'))

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=10000)
