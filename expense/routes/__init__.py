from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt
from models import db
from models.user import User
from models.expense import Expense
from models.income import Income
from datetime import datetime

routes_bp = Blueprint('routes', __name__)
bcrypt = Bcrypt()

def register_routes(app):
    app.register_blueprint(routes_bp)
    bcrypt.init_app(app)

@routes_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('routes.dashboard'))
    return redirect(url_for('routes.login'))

@routes_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('routes.dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email already registered', 'danger')
            return redirect(url_for('routes.register'))
        
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(username=username, email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Account created successfully! You can now log in.', 'success')
        return redirect(url_for('routes.login'))
        
    return render_template('register.html')

@routes_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('routes.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('routes.dashboard'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
            
    return render_template('login.html')

@routes_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('routes.login'))

@routes_bp.route('/dashboard')
@login_required
def dashboard():
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    incomes = Income.query.filter_by(user_id=current_user.id).order_by(Income.date.desc()).all()
    
    total_expense = sum(exp.amount for exp in expenses)
    total_income = sum(inc.amount for inc in incomes)
    balance = total_income - total_expense
    
    # recent transactions (combine and sort)
    transactions = []
    for exp in expenses:
        transactions.append({'type': 'expense', 'amount': exp.amount, 'category': exp.category, 'date': exp.date, 'description': exp.description})
    for inc in incomes:
        transactions.append({'type': 'income', 'amount': inc.amount, 'source': inc.source, 'date': inc.date, 'description': ''})
    
    transactions.sort(key=lambda x: x['date'], reverse=True)
    recent_transactions = transactions[:5]
    
    # For charts
    expense_categories = {}
    for exp in expenses:
        expense_categories[exp.category] = expense_categories.get(exp.category, 0) + exp.amount
        
    return render_template('dashboard.html', 
                           total_expense=total_expense, 
                           total_income=total_income, 
                           balance=balance, 
                           recent_transactions=recent_transactions,
                           expense_categories=expense_categories)

@routes_bp.route('/expenses', methods=['GET', 'POST'])
@login_required
def manage_expenses():
    if request.method == 'POST':
        amount = float(request.form.get('amount'))
        category = request.form.get('category')
        description = request.form.get('description')
        date_str = request.form.get('date')
        
        date_obj = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else datetime.utcnow().date()
        
        new_expense = Expense(user_id=current_user.id, amount=amount, category=category, description=description, date=date_obj)
        db.session.add(new_expense)
        db.session.commit()
        flash('Expense added successfully!', 'success')
        return redirect(url_for('routes.manage_expenses'))
        
    search_query = request.args.get('search', '')
    category_filter = request.args.get('category', '')
    
    query = Expense.query.filter_by(user_id=current_user.id)
    
    if search_query:
        query = query.filter(Expense.description.ilike(f'%{search_query}%'))
    if category_filter:
        query = query.filter(Expense.category == category_filter)
        
    expenses = query.order_by(Expense.date.desc()).all()
    categories = ['Food', 'Travel', 'Shopping', 'Bills', 'Entertainment', 'Health', 'Education', 'Other']
    return render_template('expenses.html', expenses=expenses, categories=categories, search_query=search_query, category_filter=category_filter)

@routes_bp.route('/expenses/edit/<int:id>', methods=['POST'])
@login_required
def edit_expense(id):
    expense = Expense.query.get_or_404(id)
    if expense.user_id != current_user.id:
        flash('Unauthorized', 'danger')
        return redirect(url_for('routes.manage_expenses'))
        
    expense.amount = float(request.form.get('amount'))
    expense.category = request.form.get('category')
    expense.description = request.form.get('description')
    date_str = request.form.get('date')
    if date_str:
        expense.date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
    db.session.commit()
    flash('Expense updated successfully!', 'success')
    return redirect(url_for('routes.manage_expenses'))

@routes_bp.route('/expenses/delete/<int:id>', methods=['POST'])
@login_required
def delete_expense(id):
    expense = Expense.query.get_or_404(id)
    if expense.user_id == current_user.id:
        db.session.delete(expense)
        db.session.commit()
        flash('Expense deleted!', 'success')
    return redirect(url_for('routes.manage_expenses'))

@routes_bp.route('/incomes', methods=['GET', 'POST'])
@login_required
def manage_incomes():
    if request.method == 'POST':
        amount = float(request.form.get('amount'))
        source = request.form.get('source')
        date_str = request.form.get('date')
        
        date_obj = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else datetime.utcnow().date()
        
        new_income = Income(user_id=current_user.id, amount=amount, source=source, date=date_obj)
        db.session.add(new_income)
        db.session.commit()
        flash('Income added successfully!', 'success')
        return redirect(url_for('routes.manage_incomes'))
        
    incomes = Income.query.filter_by(user_id=current_user.id).order_by(Income.date.desc()).all()
    return render_template('incomes.html', incomes=incomes)
