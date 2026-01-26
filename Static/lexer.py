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

    def advance(self, current_char):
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

# Data Types
TT_TYPE_INT    = 'TYPE_INT'
TT_TYPE_FLOAT  = 'TYPE_FLOAT'
TT_TYPE_STR    = 'TYPE_STR'
TT_TYPE_BOOL   = 'TYPE_BOOL'
TT_TYPE_LIST   = 'TYPE_LIST'
TT_TYPE_TUPLE  = 'TYPE_TUPLE'
TT_TYPE_SET    = 'TYPE_SET'
TT_TYPE_DICT   = 'TYPE_DICT'

# Arithmetic Operators
TT_ARITH_PLUS   = 'ARITH_PLUS'      # +
TT_ARITH_MINUS  = 'ARITH_MINUS'     # -
TT_ARITH_MUL    = 'ARITH_MUL'       # *
TT_ARITH_DIV    = 'ARITH_DIV'       # /
TT_ARITH_MOD    = 'ARITH_MOD'       # %
TT_ARITH_FLOOR  = 'ARITH_FLOOR'     # //
TT_ARITH_POW    = 'ARITH_POW'       # **

# Assignment Operators
TT_ASSIGN        = 'ASSIGN'          # =
TT_ASSIGN_ADD    = 'ASSIGN_ADD'      # +=
TT_ASSIGN_SUB    = 'ASSIGN_SUB'      # -=
TT_ASSIGN_MUL    = 'ASSIGN_MUL'      # *=
TT_ASSIGN_DIV    = 'ASSIGN_DIV'      # /=
TT_ASSIGN_FLOOR  = 'ASSIGN_FLOOR'    # //=
TT_ASSIGN_MOD    = 'ASSIGN_MOD'      # %=
TT_ASSIGN_POW    = 'ASSIGN_POW'      # **=

# Relational Operators
TT_REL_EQUAL     = 'REL_EQUAL'       # ==
TT_REL_NOT_EQ    = 'REL_NOT_EQ'      # !=
TT_REL_LT        = 'REL_LT'          # <
TT_REL_GT        = 'REL_GT'          # >
TT_REL_LTE       = 'REL_LTE'         # <=
TT_REL_GTE       = 'REL_GTE'         # >=

# Delimiters & Structures
TT_IDENTIFIER   = 'IDENTIFIER'
TT_KEYWORD      = 'KEYWORD'
TT_RESERVED     = 'RESERVED'

TT_DELIM_LPAREN   = 'DELIM_LPAREN'    # (
TT_DELIM_RPAREN   = 'DELIM_RPAREN'    # )
TT_DELIM_LBRACKET = 'DELIM_LBRACKET'  # [
TT_DELIM_RBRACKET = 'DELIM_RBRACKET'  # ]
TT_DELIM_COMMA    = 'DELIM_COMMA'     # ,
TT_DELIM_COLON    = 'DELIM_COLON'     # :
TT_DELIM_DOT      = 'DELIM_DOT'       # .

TT_STRING       = 'STRING_LITERAL'
TT_NEWLINE      = 'NEWLINE'
TT_COMMENT      = 'COMMENT'

class Token:
    def __init__(self, type_, value=None):
        self.type = type_
        self.value = value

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
    'inOrder','preOrder','postOrder'
}

RESERVED_WORDS = {
    'int','float','str','bool','list','tuple','set','dict',
    'flow','route','transaction','event','ref','move','borrow',
    'try','catch','finally','raise','ensure'
}

####################################
# OPERATOR TOKENS
####################################

OPERATOR_TOKENS = {
    '+': TT_ARITH_PLUS,
    '-': TT_ARITH_MINUS,
    '*': TT_ARITH_MUL,
    '/': TT_ARITH_DIV,
    '%': TT_ARITH_MOD,
    '**': TT_ARITH_POW,
    '//': TT_ARITH_FLOOR,
    '=': TT_ASSIGN,
    '==': TT_REL_EQUAL,
    '!=': TT_REL_NOT_EQ,
    '<': TT_REL_LT,
    '>': TT_REL_GT,
    '<=': TT_REL_LTE,
    '>=': TT_REL_GTE,
    '+=': TT_ASSIGN_ADD,
    '-=': TT_ASSIGN_SUB,
    '*=': TT_ASSIGN_MUL,
    '/=': TT_ASSIGN_DIV,
    '%=': TT_ASSIGN_MOD,
    '**=': TT_ASSIGN_POW,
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
        self.advance()

    def advance(self):
        self.pos.advance(self.current_char)
        self.current_char = self.text[self.pos.idx] if self.pos.idx < len(self.text) else None

    def peek(self, offset=1):
        idx = self.pos.idx + offset
        return self.text[idx] if 0 <= idx < len(self.text) else None

    def make_tokens(self):
        tokens = []
        errors = []  # Changed: Store multiple errors in a list

        while self.current_char is not None:
            # whitespace
            if self.current_char in ' \t':
                self.advance()
            
            # square brackets
            elif self.current_char == '[':
                tokens.append(Token(TT_DELIM_LBRACKET, '[')); self.advance()
            elif self.current_char == ']':
                tokens.append(Token(TT_DELIM_RBRACKET, ']')); self.advance()

            # comments
            elif self.current_char == '#':
                tokens.append(self.make_comment())

            # newline
            elif self.current_char == '\n':
                tokens.append(Token(TT_NEWLINE, '\\n'))
                self.advance()

            # identifiers
            elif self.current_char in letters or self.current_char == '_':
                tokens.append(self.make_identifier())

            # numbers
            elif self.current_char in numbers:
                tokens.append(self.make_number())

            # strings
            elif self.current_char == '"':
                tokens.append(self.make_string('"'))
            elif self.current_char == "'":
                tokens.append(self.make_string("'"))

            # Operators
            elif self.current_char in '+-*/%=!<>':
                tok, err = self.make_operator()
                if err: errors.append(err)
                if tok: tokens.append(tok)

            # Delimiters
            elif self.current_char == '(':
                tokens.append(Token(TT_DELIM_LPAREN, '(')); self.advance()
            elif self.current_char == ')':
                tokens.append(Token(TT_DELIM_RPAREN, ')')); self.advance()
            elif self.current_char == ',':
                tokens.append(Token(TT_DELIM_COMMA, ',')); self.advance()
            elif self.current_char == ':':
                tokens.append(Token(TT_DELIM_COLON, ':')); self.advance()

            elif self.current_char == '.':
                nxt = self.peek()
                if nxt is not None and nxt in numbers:
                    tokens.append(self.make_number())
                else:
                    tokens.append(Token(TT_DELIM_DOT, '.')); self.advance()

            else:
                # Catch unknown characters or sequences, add to errors, and advance
                pos_start = self.pos.copy()
                unknown_str = ''
                while self.current_char is not None and self.current_char in special_characters:
                    unknown_str += self.current_char
                    self.advance()
                if unknown_str:
                    errors.append(IllegalCharError(pos_start, self.pos, f"'{unknown_str}'"))
                else:
                    # If not special, it's truly unknown
                    ch = self.current_char
                    self.advance()
                    errors.append(IllegalCharError(pos_start, self.pos, f"'{ch}'"))

        # Return both tokens and the list of errors
        return tokens, (errors if len(errors) > 0 else None)

    ####################
    # helpers
    ####################

    def make_comment(self):
        comment_str = ''
        while self.current_char is not None and self.current_char != '\n':
            comment_str += self.current_char
            self.advance()
        return Token(TT_COMMENT, comment_str)

    def make_string(self, quote_type):
        self.advance()
        s = ''
        escape = False
        while self.current_char is not None and (self.current_char != quote_type or escape):
            if escape:
                if self.current_char == 'n': s += '\n'
                elif self.current_char == 't': s += '\t'
                else: s += self.current_char
                escape = False
            else:
                if self.current_char == '\\': escape = True
                else: s += self.current_char
            self.advance()
        if self.current_char == quote_type:
            self.advance()
            return Token(TT_STRING, s)
        return Token(TT_STRING, s)

    def make_identifier(self):
        id_str = self.current_char
        self.advance()
        while (self.current_char is not None and (self.current_char in letters or self.current_char in numbers or self.current_char == '_')):
            id_str += self.current_char
            self.advance()
        if id_str in TYPE_KEYWORDS: return Token(TYPE_KEYWORDS[id_str], id_str)
        if id_str in RESERVED_WORDS: return Token(TT_RESERVED, id_str)
        if id_str in KEYWORDS: return Token(TT_KEYWORD, id_str)
        return Token(TT_IDENTIFIER, id_str)

    def make_number(self):
        num_str = ''
        dot_count = 0
        while self.current_char is not None and (self.current_char in numbers + '.'):
            if self.current_char == '.':
                if dot_count == 1: break
                dot_count += 1
            num_str += self.current_char
            self.advance()
        if dot_count == 0: return Token(TT_TYPE_INT, int(num_str))
        return Token(TT_TYPE_FLOAT, float(num_str))

    def make_operator(self):
        pos_start = self.pos.copy()
        op_str = ''
        while self.current_char is not None and self.current_char in '+-*/%=!<>':
            op_str += self.current_char
            self.advance()
        if op_str in VALID_OPERATORS:
            return Token(OPERATOR_TOKENS[op_str], op_str), None
        else:
            return None, IllegalCharError(pos_start, self.pos, f"'{op_str}'")

####################################
# RUN
####################################

def run(fn, text):
    lexer = Lexer(fn, text)
    tokens, error_list = lexer.make_tokens()
    return tokens, error_list