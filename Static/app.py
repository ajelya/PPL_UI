import os
from flask import Flask, render_template, request, jsonify
from lexer import run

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
    # FIX: Changed default from '<input>' to 'Manual Input' to prevent HTML rendering issues
    filename = data.get('filename', 'Manual Input')
    
    tokens, error = run(filename, code)

    if error:
        return jsonify({'error': error.as_string(), 'tokens': []})

    token_list = [
        {'type': tok.type, 'value': str(tok.value) if tok.value is not None else None} 
        for tok in tokens
    ]

    return jsonify({'error': None, 'tokens': token_list})

if __name__ == '__main__':
    app.run(debug=True)