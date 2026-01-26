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
    filename = data.get('filename', 'Manual Input')
    
    # Modified to receive list of errors
    tokens, errors = run(filename, code)

    # Convert errors to list of dicts
    error_list = []
    if errors:
        for err in errors:
            error_list.append({
                'message': err.details,
                'line': err.pos_start.ln + 1,  # 1-based
                'col': err.pos_start.col + 1
            })

    token_list = [
        {'type': tok.type, 'value': str(tok.value) if tok.value is not None else None}
        for tok in tokens
    ]

    # Returning both tokens and errors simultaneously
    return jsonify({
        'errors': error_list, 
        'tokens': token_list
    })

if __name__ == '__main__':
    app.run(debug=True)