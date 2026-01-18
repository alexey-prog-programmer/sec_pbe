from sqlalchemy import create_engine, Column, String, Integer
from sqlalchemy.orm import declarative_base, sessionmaker
from flask import Flask, render_template, request, redirect, send_file
from datetime import datetime
import os
import logging
import bcrypt
from passlib.context import CryptContext

app = Flask(__name__)

Base = declarative_base()
engine = create_engine('sqlite:///phs5.db')
Session = sessionmaker(bind=engine)
session = Session()

class User(Base):
    __tablename__ = 'info'
    id = Column(Integer, primary_key=True)
    username = Column(String, nullable=False)
    password = Column(String, nullable=False)
    hash = Column(String, nullable=False)

Base.metadata.create_all(bind=engine)

# настройка логирования
log_file = 'new_access.log'
if not os.path.exists(log_file):
    open(log_file, 'w').close()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('access_logger')

@app.route('/')
def index():
    return render_template('phs.html')

@app.route('/login', methods=['POST', 'GET'])
def login():
    username = request.form.get('username', '')
    password = request.form.get('password', '')
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    hashed_username = pwd_context.hash(username)
    hashed_password = pwd_context.hash(password)
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        new_user = User(username=username, password=password, hash=hashed_password)
        session.add(new_user)
        session.commit()
        return redirect('/login')
    # username = request.form.get('username', '')
    # password = request.form.get('password', '')

    ip_address = request.remote_addr
    user_agent = request.headers.get('User-Agent', 'Unknown')
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    # hashed_username = pwd_context.hash(username)
    # hashed_password = pwd_context.hash(password)
    # print(username)
    # print(password)
    # print(hashed_username)
    # print(hashed_password)

    log_message = (
        f"LOGIN ATTEMPT - "
        f"IP: {ip_address}, "
        f"Username: {username}, "
        f"Password: {password}, "
        f"User-Agent: {user_agent[:50]}..., "
        f"Time: {timestamp}"
    )

    logger.info(log_message)
    # бесконченый редайрект
    return redirect('/')

@app.route('/logs', methods=['GET'])
def view_logs():
    """Страница для просмотра логов (только для отладки)"""
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            logs = f.read()
        return f"<pre>{logs}</pre>"
    except FileNotFoundError:
        return "Файл логов не найден"

@app.route('/download-db')
def download_db():
    return send_file('phs5.db', as_attachment=True)


if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)



"""УДАЛЕНИЕ ТАБЛИЦЫ"""
# session.query(User).delete()
# session.commit()