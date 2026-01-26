import os
from flask import Flask, render_template, request, jsonify
from lexer import run as run_lexer
from parser import Parser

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
    
    # 1. RUN LEXER
    tokens, lex_errors = run_lexer(filename, code)

    # Convert Lexer tokens for JSON
    token_list = [
        {'type': tok.type, 'value': str(tok.value) if tok.value is not None else None}
        for tok in tokens
    ]

    # Convert Lexer errors (if any)
    error_list = []
    if lex_errors:
        for err in lex_errors:
            error_list.append({
                'message': err.details,
                'line': err.pos_start.ln + 1,
                'col': err.pos_start.col + 1,
                'source': 'Lexer'
            })

    # 2. RUN PARSER (Only if tokens exist)
    if tokens: 
        parser = Parser(tokens)
        parser_errors = parser.parse()
        
        for p_err in parser_errors:
            p_err['source'] = 'Parser'
            error_list.append(p_err)

    return jsonify({
        'errors': error_list, 
        'tokens': token_list
    })

if __name__ == '__main__':
    app.run(debug=True)