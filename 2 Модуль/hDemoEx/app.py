from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'


def get_db_connection():
    conn = sqlite3.connect('demo.db')
    conn.row_factory = sqlite3.Row
    return conn


def determine_role(role_text):
    if not role_text:
        return 'client'
    
    role_text = role_text.lower()
    
    if 'администратор' in role_text:
        return 'admin'
    elif 'менеджер' in role_text:
        return 'manager'
    else:
        return 'client'


@app.route('/')
def login():
    return render_template('login.html')


@app.route('/auth', methods=['POST'])
def auth():
    login = request.form.get('login')
    password = request.form.get('password')
    
    conn = get_db_connection()
    user = conn.execute(
        'SELECT * FROM User WHERE Логин = ? AND Пароль = ?', 
        (login, password)
    ).fetchone()
    conn.close()
    
    if user:
        session['user_id'] = user[0]
        session['user_name'] = user[2]
        session['user_role'] = determine_role(user[1])
        return redirect(url_for('products'))
    else:
        return render_template('login.html', error='Неверный логин или пароль')


@app.route('/guest')
def guest_login():
    session['user_id'] = None
    session['user_name'] = 'Гость'
    session['user_role'] = 'guest'
    return redirect(url_for('products'))


@app.route('/products')
def products():
    if 'user_role' not in session:
        return redirect(url_for('login'))
    
    search = request.args.get('search', '')
    sort_by = request.args.get('sort_by', 'name')
    
    conn = get_db_connection()
    query = "SELECT * FROM Tovar"
    params = []
    
    if search and session['user_role'] in ['manager', 'admin']:
        query += " WHERE \"Наименование товара\" LIKE ? OR \"Категория товара\" LIKE ?"
        params = [f'%{search}%', f'%{search}%']
    
    if sort_by and session['user_role'] in ['manager', 'admin']:
        sort_columns = {
            'name': '"Наименование товара"',
            'price': '"Цена"', 
            'category': '"Категория товара"'
        }
        if sort_by in sort_columns:
            query += f" ORDER BY {sort_columns[sort_by]}"
    
    products_data = conn.execute(query, params).fetchall()
    conn.close()
    
    return render_template(
        'products.html', 
        products=products_data,
        user_name=session['user_name'],
        user_role=session['user_role'],
        search=search,
        sort_by=sort_by
    )


@app.route('/admin/add_product', methods=['GET', 'POST'])
def add_product():
    if session.get('user_role') != 'admin':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        articul = request.form.get('articul')
        name = request.form.get('name')
        unit = request.form.get('unit')
        price = request.form.get('price')
        supplier = request.form.get('supplier')
        manufacturer = request.form.get('manufacturer')
        category = request.form.get('category')
        discount = request.form.get('discount', 0)
        quantity = request.form.get('quantity', 0)
        description = request.form.get('description')
        
        conn = get_db_connection()
        try:
            conn.execute(
                'INSERT INTO Tovar ("Артикул", "Наименование товара", "Единица измерения", "Цена", "Поставщик", "Производитель", "Категория товара", "Действующая скидка", "Кол-во на складе", "Описание товара") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (articul, name, unit, price, supplier, manufacturer, category, discount, quantity, description)
            )
            conn.commit()
            return redirect(url_for('products'))
        except Exception as e:
            return f"Ошибка при добавлении товара: {str(e)}"
        finally:
            conn.close()
    
    return render_template('add_product.html')


@app.route('/admin/edit_product/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    if session.get('user_role') != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    if request.method == 'POST':
        articul = request.form.get('articul')
        name = request.form.get('name')
        unit = request.form.get('unit')
        price = request.form.get('price')
        supplier = request.form.get('supplier')
        manufacturer = request.form.get('manufacturer')
        category = request.form.get('category')
        discount = request.form.get('discount', 0)
        quantity = request.form.get('quantity', 0)
        description = request.form.get('description')
        
        try:
            conn.execute(
                'UPDATE Tovar SET "Артикул"=?, "Наименование товара"=?, "Единица измерения"=?, "Цена"=?, "Поставщик"=?, "Производитель"=?, "Категория товара"=?, "Действующая скидка"=?, "Кол-во на складе"=?, "Описание товара"=? WHERE rowid=?',
                (articul, name, unit, price, supplier, manufacturer, category, discount, quantity, description, product_id)
            )
            conn.commit()
            return redirect(url_for('products'))
        except Exception as e:
            return f"Ошибка при обновлении товара: {str(e)}"
        finally:
            conn.close()
    
    product = conn.execute('SELECT * FROM Tovar WHERE rowid = ?', (product_id,)).fetchone()
    conn.close()
    
    return render_template('edit_product.html', product=product)


@app.route('/admin/delete_product/<int:product_id>')
def delete_product(product_id):
    if session.get('user_role') != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM Tovar WHERE rowid = ?', (product_id,))
        conn.commit()
    except Exception as e:
        return f"Ошибка при удалении товара: {str(e)}"
    finally:
        conn.close()
    
    return redirect(url_for('products'))


@app.route('/admin/orders')
def manage_orders():
    if session.get('user_role') != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    orders = conn.execute('SELECT * FROM Zakaz').fetchall()
    conn.close()
    
    return render_template('manage_orders.html', orders=orders)


@app.route('/admin/users')
def manage_users():
    if session.get('user_role') != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    users = conn.execute('SELECT * FROM User').fetchall()
    conn.close()
    
    return render_template('manage_users.html', users=users)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)