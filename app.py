from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, send, emit, join_room
import json
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key_for_friends'
socketio = SocketIO(app, cors_allowed_origins="*")

MESSAGES_FILE = 'messages.json'

# Загружаем историю сообщений при старте
if os.path.exists(MESSAGES_FILE):
    with open(MESSAGES_FILE, 'r', encoding='utf-8') as f:
        messages_db = json.load(f)
else:
    messages_db = {}

def save_messages():
    with open(MESSAGES_FILE, 'w', encoding='utf-8') as f:
        json.dump(messages_db, f, ensure_ascii=False, indent=2)

def get_room(user1, user2):
    return '_'.join(sorted([user1.lower(), user2.lower()]))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/history/<user1>/<user2>')
def get_history(user1, user2):
    room = get_room(user1, user2)
    return jsonify(messages_db.get(room, []))

@socketio.on('send_message')
def handle_message(data):
    # data = {'from': ..., 'to': ..., 'text': ...}
    room = get_room(data['from'], data['to'])
    if room not in messages_db:
        messages_db[room] = []
    messages_db[room].append({'from': data['from'], 'text': data['text']})
    save_messages()

    # Отправляем обоим участникам в их личные комнаты
    payload = {'from': data['from'], 'to': data['to'], 'text': data['text']}
    emit('new_message', payload, room=data['from'].lower())
    emit('new_message', payload, room=data['to'].lower())
@socketio.on('join')
def on_join(data):
    # data = {'user': ...}
    username = data['user']
    join_room(username.lower())
    # Уведомляем всех, что пользователь онлайн (опционально)
    emit('user_joined', {'user': username}, broadcast=True)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    socketio.run(app, host='0.0.0.0', port=port, debug=False, allow_unsafe_werkzeug=True)