from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from ext import db
from models import User, Note


main_bp = Blueprint('main', __name__)

BOOKS = {
    "math": "https://www.scribd.com/document/670846669/%E1%83%9B%E1%83%90%E1%83%97%E1%83%94%E1%83%9B%E1%83%90%E1%83%A2%E1%83%98%E1%83%99%E1%83%90-10-%E1%83%99%E1%83%9A-%E1%83%9B%E1%83%9D%E1%83%A1%E1%83%AC%E1%83%90%E1%83%95%E1%83%9A%E1%83%98%E1%83%A1-%E1%83%AC%E1%83%98%E1%83%92%E1%83%9C%E1%83%98-1-%E1%83%A1%E1%83%94%E1%83%9B%E1%83%94%E1%83%A1%E1%83%A2%E1%83%A0%E1%83%98#google_vignette",
    "history": "https://www.scribd.com/document/330417465/%E1%83%9B%E1%83%A1%E1%83%9D%E1%83%A4%E1%83%9A%E1%83%98%E1%83%9D-%E1%83%98%E1%83%A1%E1%83%A2%E1%83%9D%E1%83%A0%E1%83%98%E1%83%90-I-%E1%83%AC%E1%83%98%E1%83%9C%E1%83%92%E1%83%98-pdf",
    "georgian": "https://fliphtml5.com/njlgv/fppe/%E1%83%A5%E1%83%90%E1%83%A0%E1%83%97%E1%83%A3%E1%83%9A%E1%83%98_11_-_%E1%83%9B%E1%83%9D%E1%83%A1%E1%83%AC%E1%83%90%E1%83%95%E1%83%9A%E1%83%98%E1%83%A1_%E1%83%AC%E1%83%98%E1%83%92%E1%83%9C%E1%83%98_%28%E1%83%9C%E1%83%90%E1%83%AC%E1%83%98%E1%83%9A%E1%83%98_1%29/204/",
    "physics": "https://sites.google.com/view/diogene-10/%E1%83%A4%E1%83%98%E1%83%96%E1%83%98%E1%83%99%E1%83%90",
    "english": "https://fliphtml5.com/njlgv/dvwy/%E1%83%98%E1%83%9C%E1%83%92%E1%83%9A%E1%83%98%E1%83%A1%E1%83%A3%E1%83%A0%E1%83%98_10_-_%E1%83%9B%E1%83%9D%E1%83%A1%E1%83%AC%E1%83%90%E1%83%95%E1%83%9A%E1%83%98%E1%83%A1_%E1%83%AC%E1%83%98%E1%83%92%E1%83%9C%E1%83%98/"
}

@main_bp.route('/')
def index():
    return render_template('index.html', books=BOOKS)

@main_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip()
        password = request.form['password']
        
        existing_username = User.query.filter_by(username=username).first()
        existing_email = User.query.filter_by(email=email).first()
        
        if existing_username:
            flash('ექაუნთი ამ მომხმარებლის სახელით უკვე შექმნილია!', 'danger')
            return redirect(url_for('main.register'))
            
        if existing_email:
            flash('ექაუნთი ამ ელ-ფოსტით უკვე შექმნილია!', 'danger')
            return redirect(url_for('main.register'))
        
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('რეგისტრაცია წარმატებით გაიარეთ! შეგიძლიათ შეხვიდეთ.', 'success')
        return redirect(url_for('main.login'))
        
    return render_template('register.html')

@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if not user:
            flash('მომხმარებელი ასეთი სახელით არ არსებობს!', 'danger')
        elif not check_password_hash(user.password, password):
            flash('პაროლი არასწორია!', 'danger')
        else:
            session['user_id'] = user.id
            session['username'] = user.username
            flash(f'მოგესალმებით, {user.username}!', 'success')
            return redirect(url_for('main.profile'))
            
    return render_template('login.html')

@main_bp.route('/logout')
def logout():
    session.clear()
    flash('თქვენ გამოხვედით სისტემიდან.', 'info')
    return redirect(url_for('main.index'))

@main_bp.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        flash('პროფილის სანახავად გაიარეთ ავტორიზაცია!', 'warning')
        return redirect(url_for('main.login'))
        
    user = User.query.get(session['user_id'])
    
    if request.method == 'POST':
        title = request.form['title'].strip()
        subject = request.form['subject']
        content = request.form['content'].strip()
        
        new_note = Note(title=title, subject=subject, content=content, user_id=user.id)
        db.session.add(new_note)
        db.session.commit()
        flash('კონსპექტი წარმატებით დაემატა!', 'success')
        return redirect(url_for('main.profile'))
        
    return render_template('profile.html', user=user)

@main_bp.route('/all-notes')
def all_notes():
    selected_subject = request.args.get('subject', 'ყველა')
    
    if selected_subject and selected_subject != 'ყველა':
        notes = Note.query.filter_by(subject=selected_subject).all()
    else:
        notes = Note.query.all()
        
    return render_template('all_notes.html', notes=notes, selected_subject=selected_subject)