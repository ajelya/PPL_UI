####################################
# CHARACTER SET
####################################

capital_letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
small_letters   = "abcdefghijklmnopqrstuvwxyz"
letters = capital_letters + small_letters
numbers = "0123456789"
special_characters = "!%^&*()-=+[],./:#@_\"'{}? |~`\\"

####################################
# ERRORS
####################################

class Error:
    def __init__(self, pos_start, pos_end, error_name, details):
        self.pos_start = pos_start
        self.pos_end = pos_end
        self.error_name = error_name
        self.details = details

    def as_string(self):
        result = f'{self.error_name}: {self.details}\n'
        result += f'File {self.pos_start.fn}, line {self.pos_start.ln + 1}'
        return result

class IllegalCharError(Error):
    def __init__(self, pos_start, pos_end, details):
        super().__init__(pos_start, pos_end, 'Illegal Character', details)

class ExpectedCharError(Error):
    def __init__(self, pos_start, pos_end, details):
        super().__init__(pos_start, pos_end, 'Expected Character', details)

####################################
# POSITION
####################################

class Position:
    def __init__(self, idx, ln, col, fn, ftxt):
        self.idx = idx
        self.ln = ln
        self.col = col
        self.fn = fn
        self.ftxt = ftxt

    def advance(self, current_char=None):
        self.idx += 1
        self.col += 1

        if current_char == '\n':
            self.ln += 1
            self.col = 0

        return self

    def copy(self):
        return Position(self.idx, self.ln, self.col, self.fn, self.ftxt)

####################################
# TOKEN TYPES
####################################

# Data Type Keywords
TT_TYPE_INT    = 'TYPE_INT'
TT_TYPE_FLOAT  = 'TYPE_FLOAT'
TT_TYPE_STR    = 'TYPE_STR'
TT_TYPE_BOOL   = 'TYPE_BOOL'
TT_TYPE_LIST   = 'TYPE_LIST'
TT_TYPE_TUPLE  = 'TYPE_TUPLE'
TT_TYPE_SET    = 'TYPE_SET'
TT_TYPE_DICT   = 'TYPE_DICT'

# Literals
TT_INT_LITERAL   = 'INT_LITERAL'
TT_FLOAT_LITERAL = 'FLOAT_LITERAL'
TT_STRING        = 'STRING_LITERAL'
TT_BOOL_LITERAL  = 'BOOL_LITERAL' 

# Arithmetic Operators
TT_ARITH_PLUS   = 'ARITH_PLUS'
TT_ARITH_MINUS  = 'ARITH_MINUS'
TT_ARITH_MUL    = 'ARITH_MUL'
TT_ARITH_DIV    = 'ARITH_DIV'
TT_ARITH_MOD    = 'ARITH_MOD'
TT_ARITH_FLOOR  = 'ARITH_FLOOR'
TT_ARITH_POW    = 'ARITH_POW'

# Assignment Operators
TT_ASSIGN        = 'ASSIGN'
TT_ASSIGN_ADD    = 'ASSIGN_ADD'
TT_ASSIGN_SUB    = 'ASSIGN_SUB'
TT_ASSIGN_MUL    = 'ASSIGN_MUL'
TT_ASSIGN_DIV    = 'ASSIGN_DIV'
TT_ASSIGN_FLOOR  = 'ASSIGN_FLOOR'
TT_ASSIGN_MOD    = 'ASSIGN_MOD'
TT_ASSIGN_POW    = 'ASSIGN_POW'

# Relational Operators
TT_REL_EQUAL     = 'REL_EQUAL'
TT_REL_NOT_EQ    = 'REL_NOT_EQ'
TT_REL_LT        = 'REL_LT'
TT_REL_GT        = 'REL_GT'
TT_REL_LTE       = 'REL_LTE'
TT_REL_GTE       = 'REL_GTE'

# Delimiters & Structures
TT_IDENTIFIER   = 'IDENTIFIER'
TT_KEYWORD      = 'KEYWORD'
TT_RESERVED     = 'RESERVED'

TT_DELIM_LPAREN   = 'DELIM_LPAREN'
TT_DELIM_RPAREN   = 'DELIM_RPAREN'
TT_DELIM_LBRACKET = 'DELIM_LBRACKET'
TT_DELIM_RBRACKET = 'DELIM_RBRACKET'
TT_DELIM_COMMA    = 'DELIM_COMMA'
TT_DELIM_COLON    = 'DELIM_COLON'
TT_DELIM_DOT      = 'DELIM_DOT'

TT_NEWLINE      = 'NEWLINE'
TT_COMMENT      = 'COMMENT'
TT_INDENT       = 'INDENT' 
TT_DEDENT       = 'DEDENT' 

class Token:
    def __init__(self, type_, value=None, pos_start=None, pos_end=None):
        self.type = type_
        self.value = value
        
        if pos_start:
            self.pos_start = pos_start.copy()
            self.pos_end = pos_start.copy()
            self.pos_end.advance()
        
        if pos_end:
            self.pos_end = pos_end.copy()

    def __repr__(self):
        if self.value is not None:
            return f'{self.type}: {self.value}'
        return f'{self.type}'

####################################
# KEYWORDS and RESERVED WORDS
####################################

TYPE_KEYWORDS = {
    'int': TT_TYPE_INT, 'float': TT_TYPE_FLOAT, 'str': TT_TYPE_STR, 'bool': TT_TYPE_BOOL,
    'list': TT_TYPE_LIST, 'tuple': TT_TYPE_TUPLE, 'set': TT_TYPE_SET, 'dict': TT_TYPE_DICT,
}

KEYWORDS = {
    'if','elif','else','for','while','break','continue','pass','return',
    'try','except','finally','raise',
    'def','import','from','as','print','in','match','func','asynch','await',
    'let','var','const','auto','type',
    'class','interface','extends','implements','public','private','protected','static','new','this',
    'linkedList','tree','graph','stack','queue','heap',
    'insert','append','remove','push','pop','peek',
    'addNode','addEdge','dfs','bfs','enqueue','dequeue',
    'inOrder','preOrder','postOrder',
    'True', 'False', 'true', 'false'
}

RESERVED_WORDS = {
    'flow','route','transaction','event','ref','move','borrow',
    'ensure'
}

OPERATOR_TOKENS = {
    '+': TT_ARITH_PLUS, '-': TT_ARITH_MINUS, '*': TT_ARITH_MUL, '/': TT_ARITH_DIV,
    '%': TT_ARITH_MOD, '**': TT_ARITH_POW, '//': TT_ARITH_FLOOR, '=': TT_ASSIGN,
    '==': TT_REL_EQUAL, '!=': TT_REL_NOT_EQ, '<': TT_REL_LT, '>': TT_REL_GT,
    '<=': TT_REL_LTE, '>=': TT_REL_GTE, '+=': TT_ASSIGN_ADD, '-=': TT_ASSIGN_SUB,
    '*=': TT_ASSIGN_MUL, '/=': TT_ASSIGN_DIV, '%=': TT_ASSIGN_MOD, '**=': TT_ASSIGN_POW,
    '//=': TT_ASSIGN_FLOOR,
}
VALID_OPERATORS = set(OPERATOR_TOKENS.keys())

####################################
# LEXER
####################################

class Lexer:
    def __init__(self, fn, text):
        self.fn = fn
        self.text = text
        self.pos = Position(-1, 0, -1, fn, text)
        self.current_char = None
        self.indent_stack = [0] 
        self.advance()

    def advance(self):
        self.pos.advance(self.current_char)
        self.current_char = self.text[self.pos.idx] if self.pos.idx < len(self.text) else None

    def peek(self, offset=1):
        idx = self.pos.idx + offset
        return self.text[idx] if 0 <= idx < len(self.text) else None

    def make_tokens(self):
        tokens = []
        errors = []
        
        while self.current_char is not None:
            pos_start = self.pos.copy()

            if self.current_char in ' \t':
                self.advance()
            elif self.current_char == '[':
                tokens.append(Token(TT_DELIM_LBRACKET, '[', pos_start)); self.advance()
            elif self.current_char == ']':
                tokens.append(Token(TT_DELIM_RBRACKET, ']', pos_start)); self.advance()
            elif self.current_char == '#':
                tokens.append(self.make_comment()) 
            elif self.current_char == '\n':
                new_tokens, new_err = self.make_newline()
                tokens.extend(new_tokens)
                if new_err: errors.append(new_err)
            elif self.current_char in letters or self.current_char == '_':
                tokens.append(self.make_identifier())
            elif self.current_char in numbers:
                tokens.append(self.make_number())
            elif self.current_char == '"':
                # FIX: Check for errors (unterminated string)
                tok, err = self.make_string('"')
                if err: errors.append(err)
                if tok: tokens.append(tok)
            elif self.current_char == "'":
                # FIX: Check for errors (unterminated string)
                tok, err = self.make_string("'")
                if err: errors.append(err)
                if tok: tokens.append(tok)
            elif self.current_char in '+-*/%=!<>':
                tok, err = self.make_operator()
                if err: errors.append(err)
                if tok: tokens.append(tok)
            elif self.current_char == '(':
                tokens.append(Token(TT_DELIM_LPAREN, '(', pos_start)); self.advance()
            elif self.current_char == ')':
                tokens.append(Token(TT_DELIM_RPAREN, ')', pos_start)); self.advance()
            elif self.current_char == ',':
                tokens.append(Token(TT_DELIM_COMMA, ',', pos_start)); self.advance()
            elif self.current_char == ':':
                tokens.append(Token(TT_DELIM_COLON, ':', pos_start)); self.advance()
            elif self.current_char == '.':
                nxt = self.peek()
                if nxt is not None and nxt in numbers:
                    tokens.append(self.make_number())
                else:
                    tokens.append(Token(TT_DELIM_DOT, '.', pos_start)); self.advance()
            else:
                unknown_char = self.current_char
                self.advance()
                errors.append(IllegalCharError(pos_start, self.pos, f"'{unknown_char}'"))

        # End of File: Deduct any remaining indentation
        while len(self.indent_stack) > 1:
            tokens.append(Token(TT_DEDENT, None, self.pos))
            self.indent_stack.pop()

        return tokens, (errors if errors else None)

    def make_newline(self):
        pos_start = self.pos.copy()
        tokens = [Token(TT_NEWLINE, '\\n', pos_start)]
        self.advance() 

        spaces = 0
        while self.current_char == ' ' or self.current_char == '\t':
            spaces += 1
            self.advance()
        
        if self.current_char == '\n' or self.current_char == '#':
            return tokens, None
        
        current_indent = self.indent_stack[-1]

        if spaces > current_indent:
            self.indent_stack.append(spaces)
            tokens.append(Token(TT_INDENT, None, self.pos))
        elif spaces < current_indent:
            while spaces < self.indent_stack[-1]:
                self.indent_stack.pop()
                tokens.append(Token(TT_DEDENT, None, self.pos))
            
            if spaces != self.indent_stack[-1]:
                 return tokens, IllegalCharError(self.pos, self.pos, "Unindent does not match any outer indentation level")
        
        return tokens, None

    def make_comment(self):
        pos_start = self.pos.copy()
        comment_text = ''
        self.advance() 

        while self.current_char is not None and self.current_char != '\n':
            comment_text += self.current_char
            self.advance()
        
        return Token(TT_COMMENT, comment_text.strip(), pos_start, self.pos)

    def make_string(self, quote_type):
        pos_start = self.pos.copy()
        self.advance()
        s = ''
        escape = False
        
        # Loop until we find the closing quote or run out of file
        while self.current_char is not None and (self.current_char != quote_type or escape):
            if escape:
                escape = False
                if self.current_char == 'n': s += '\n'
                elif self.current_char == 't': s += '\t'
                else: s += self.current_char
            else:
                if self.current_char == '\\': escape = True
                else: s += self.current_char
            self.advance()
        
        # FIX: Check if we hit EOF without closing the quote
        if self.current_char != quote_type:
             return None, ExpectedCharError(pos_start, self.pos, f"Unterminated string literal (expected {quote_type})")

        self.advance() # Eat the closing quote
        return Token(TT_STRING, s, pos_start, self.pos), None

    def make_identifier(self):
        pos_start = self.pos.copy()
        id_str = ''
        while self.current_char is not None and (self.current_char in letters + numbers + '_'):
            id_str += self.current_char
            self.advance()
        
        tok_type = TT_IDENTIFIER
        if id_str in TYPE_KEYWORDS: tok_type = TYPE_KEYWORDS[id_str]
        elif id_str in RESERVED_WORDS: tok_type = TT_RESERVED
        elif id_str in KEYWORDS: 
            if id_str in ('True', 'False', 'true', 'false'):
                tok_type = TT_BOOL_LITERAL
            else:
                tok_type = TT_KEYWORD
        
        return Token(tok_type, id_str, pos_start, self.pos)

    def make_number(self):
        pos_start = self.pos.copy()
        num_str = ''
        dot_count = 0
        while self.current_char is not None and (self.current_char in numbers + '.'):
            if self.current_char == '.':
                if dot_count == 1: break
                dot_count += 1
            num_str += self.current_char
            self.advance()
        
        if dot_count == 0: return Token(TT_INT_LITERAL, int(num_str), pos_start, self.pos)
        return Token(TT_FLOAT_LITERAL, float(num_str), pos_start, self.pos)

    def make_operator(self):
        pos_start = self.pos.copy()
        
        # FIX: Longest Match approach (Greedy check)
        # Check 3 chars ahead (e.g. **=)
        c1 = self.current_char
        c2 = self.peek(1)
        c3 = self.peek(2)
        
        op3 = (c1 or '') + (c2 or '') + (c3 or '')
        if len(op3) == 3 and op3 in VALID_OPERATORS:
            self.advance(); self.advance(); self.advance()
            return Token(OPERATOR_TOKENS[op3], op3, pos_start, self.pos), None

        # Check 2 chars ahead (e.g. ==, <=, +=)
        op2 = (c1 or '') + (c2 or '')
        if len(op2) == 2 and op2 in VALID_OPERATORS:
            self.advance(); self.advance()
            return Token(OPERATOR_TOKENS[op2], op2, pos_start, self.pos), None

        # Check 1 char (e.g. +, -)
        op1 = (c1 or '')
        if op1 in VALID_OPERATORS:
            self.advance()
            return Token(OPERATOR_TOKENS[op1], op1, pos_start, self.pos), None

        # Fallback error
        self.advance()
        return None, IllegalCharError(pos_start, self.pos, f"'{op1}'")

def run(fn, text):
    lexer = Lexer(fn, text)
    tokens, error_list = lexer.make_tokens()
    return tokens, error_list