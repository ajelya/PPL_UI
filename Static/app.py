import os
from flask import Flask, render_template, request, jsonify
from lexer import run  # Import your run function from lexer.py

# Ensure Flask looks for templates in the project's `templates` folder (one level up)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')

app = Flask(__name__, template_folder=TEMPLATE_DIR)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/lexical', methods=['POST'])
def lexical_analysis():
    data = request.get_json()
    code = data.get('code', '')
    tokens, error = run('<input>', code)

    if error:
        return jsonify({'error': error.as_string(), 'tokens': []})

    token_list = [{'type': tok.type, 'value': str(tok.value) if tok.value else None} for tok in tokens]

    return jsonify({'error': None, 'tokens': token_list})

if __name__ == '__main__':
    # from pyngrok import ngrok
    # ngrok.set_auth_token('36t03dhxfhm9xxyzmW2cdoVr3m0_7mHxobVtnJBqPckXLyYYV')
    # ngrok_config = ngrok.conf.PyngrokConfig(ngrok_path='./ngrok.exe')
    # ngrok_tunnel = ngrok.connect(5000, pyngrok_config=ngrok_config)
    # print('Public URL:', ngrok_tunnel.public_url)
    app.run(debug=True)