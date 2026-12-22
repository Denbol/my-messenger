from flask import Flask, render_template
from flask_socketio import SocketIO, send

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key_for_friends'
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/')
def index():
    return render_template('index.html')
@socketio.on('message')
def handle_message(msg):
    # msg теперь приходит как словарь {'user': ..., 'text': ...}
    print(f"Сообщение от {msg['user']}: {msg['text']}")
    # Отправляем всем, сохраняя структуру
    send(msg, broadcast=True)

import os

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    socketio.run(app, host='0.0.0.0', port=port, debug=False, allow_unsafe_werkzeug=True)