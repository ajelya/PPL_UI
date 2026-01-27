from lexer import *

class InvalidSyntaxError:
    def __init__(self, pos_start, pos_end, details):
        self.pos_start = pos_start
        self.pos_end = pos_end
        self.details = details

    def as_json(self):
        if self.pos_start:
            line = self.pos_start.ln + 1
            col = self.pos_start.col + 1
        else:
            line = "Unknown"
            col = "Unknown"

        return {
            'message': self.details,
            'line': line,
            'col': col
        }

class Parser:
    def __init__(self, tokens):
        # Filter out comments and None values from tokens list
        self.tokens = [t for t in tokens if t is not None and t.type != TT_COMMENT]
        self.tok_idx = -1
        self.current_tok = None
        self.errors = []
        self.advance()

    def advance(self):
        self.tok_idx += 1
        if self.tok_idx < len(self.tokens):
            self.current_tok = self.tokens[self.tok_idx]
        else:
            self.current_tok = None

    def peek(self, offset=1):
        idx = self.tok_idx + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return None

    def current_is(self, type_):
        return self.current_tok is not None and self.current_tok.type == type_

    def current_val(self, val):
        return self.current_tok is not None and self.current_tok.value == val

    @property
    def current_type(self):
        return self.current_tok.type if self.current_tok else None

    def parse(self):
        while self.current_tok is not None:
            # Skip newlines/dedents at root
            if self.current_is(TT_NEWLINE) or self.current_is(TT_DEDENT):
                self.advance()
                continue
            
            try:
                self.statement()
            except Exception as e:
                if not self.errors:
                    self.report_error(f"Critical Parser Error: {str(e)}")
                self.synchronize()
        
        return self.errors

    def statement(self):
        if self.current_tok is None: return

        if self.current_val('def'):
            self.function_definition()
        
        # Support for 'let' keyword
        elif self.current_val('let'):
             self.declaration_statement_inferred()

        elif self.current_type in (TT_TYPE_INT, TT_TYPE_FLOAT, TT_TYPE_STR, TT_TYPE_BOOL,
                                    TT_TYPE_LIST, TT_TYPE_TUPLE, TT_TYPE_SET, TT_TYPE_DICT):
            self.declaration_statement()
        
        elif self.current_val('if'): self.conditional_statement()
        elif self.current_val('while'): self.while_statement()
        elif self.current_val('for'): self.for_statement()
        elif self.current_val('print'): self.output_statement()
        elif self.current_val('return'): self.return_statement()
        elif self.current_val('pass'): self.advance(); self.consume_statement_end()
        
        # Support for DSArv types (linkedList, tree, etc.)
        elif self.current_val('linkedList') or self.current_val('tree') or \
            self.current_val('graph') or self.current_val('stack') or \
            self.current_val('queue') or self.current_val('heap'):
            
            # Distinguish between declaration "tree x" vs constructor "tree()"
            nxt = self.peek()
            if nxt and nxt.type == TT_IDENTIFIER:
                self.dsarv_declaration()
            else:
                self.expression()
                self.consume_statement_end()

        elif self.current_is(TT_IDENTIFIER):
            # Check if this is a standalone method call (e.g. stack.push(...))
            nxt = self.peek()
            if nxt and nxt.type == TT_DELIM_DOT:
                self.dsarv_operation()
            elif nxt and nxt.type == TT_DELIM_LPAREN:
                self.function_call_statement()
            else:
                if self.looks_like_assignment():
                    self.assignment_statement()
                else:
                    self.expression()
                    self.consume_statement_end()
        else:
            self.expression()
            self.consume_statement_end()

    def looks_like_assignment(self):
        idx = self.tok_idx
        while idx < len(self.tokens):
            t = self.tokens[idx]
            if t is None: break 
            if t.type == TT_NEWLINE: return False
            if t.type in (TT_ASSIGN, TT_ASSIGN_ADD, TT_ASSIGN_SUB, TT_ASSIGN_MUL, 
                        TT_ASSIGN_DIV, TT_ASSIGN_FLOOR, TT_ASSIGN_MOD, TT_ASSIGN_POW):
                return True
            idx += 1
        return False

    # --- SPECIFIC STATEMENTS ---

    def function_definition(self):
        self.advance()
        if not self.current_is(TT_IDENTIFIER): self.report_error("Expected function name"); return
        else: self.advance()
        if not self.current_is(TT_DELIM_LPAREN): self.report_error("Expected '('"); return
        else: self.advance()
        if not self.current_is(TT_DELIM_RPAREN): self.parse_id_list()
        if not self.current_is(TT_DELIM_RPAREN): self.report_error("Expected ')'")
        else: self.advance()
        if not self.current_is(TT_DELIM_COLON): self.report_error("Expected ':'")
        else: self.advance()
        self.parse_body()

    def function_call_statement(self):
        self.advance()
        self.advance()
        if not self.current_is(TT_DELIM_RPAREN): self.parse_value_list()
        if not self.current_is(TT_DELIM_RPAREN): self.report_error("Expected ')'")
        else: self.advance()
        self.consume_statement_end()

    def declaration_statement(self):
        self.advance()
        if not self.current_is(TT_IDENTIFIER):
            self.report_error("Expected identifier after type")
            self.synchronize()
            return
        if self.current_is(TT_NEWLINE) or self.current_tok is None:
             self.consume_statement_end()
             return
        self.assignment_statement()

    def declaration_statement_inferred(self):
        self.advance() # Eat 'let'
        if not self.current_is(TT_IDENTIFIER):
            self.report_error("Expected identifier after 'let'")
            self.synchronize()
            return
        self.assignment_statement()

    def assignment_statement(self):
        if self.current_is(TT_IDENTIFIER): self.parse_id_list()

        # Optional type hinting
        if self.current_is(TT_DELIM_COLON):
            self.advance() 
            if self.current_type in (TT_TYPE_INT, TT_TYPE_FLOAT, TT_TYPE_STR, TT_TYPE_BOOL, 
                                         TT_TYPE_LIST, TT_TYPE_TUPLE, TT_TYPE_SET, TT_TYPE_DICT, TT_IDENTIFIER):
                self.advance()
            else: self.report_error("Expected type after ':'")

        if self.current_type in (TT_ASSIGN, TT_ASSIGN_ADD, TT_ASSIGN_SUB, TT_ASSIGN_MUL, 
                                     TT_ASSIGN_DIV, TT_ASSIGN_FLOOR, TT_ASSIGN_MOD, TT_ASSIGN_POW):
            self.advance()
            self.parse_value_list()
        else:
             self.report_error("Expected assignment operator")
             self.synchronize()
             return
        self.consume_statement_end()

    def conditional_statement(self):
        self.advance()
        self.parse_condition()
        if not self.current_is(TT_DELIM_COLON): self.report_error("Expected ':'")
        else: self.advance()
        self.parse_body()
        while self.current_val('elif'):
            self.advance()
            self.parse_condition()
            if not self.current_is(TT_DELIM_COLON): self.report_error("Expected ':'")
            else: self.advance()
            self.parse_body()
        if self.current_val('else'):
            self.advance()
            if not self.current_is(TT_DELIM_COLON): self.report_error("Expected ':'")
            else: self.advance()
            self.parse_body()

    def while_statement(self):
        self.advance()
        self.parse_condition()
        if not self.current_is(TT_DELIM_COLON): self.report_error("Expected ':'")
        else: self.advance()
        self.parse_body()

    def for_statement(self):
        self.advance()
        if not self.current_is(TT_IDENTIFIER): self.report_error("Expected identifier")
        else: self.advance()
        if not self.current_val('in'): self.report_error("Expected 'in'")
        else: self.advance()
        self.expression()
        if not self.current_is(TT_DELIM_COLON): self.report_error("Expected ':'")
        else: self.advance()
        self.parse_body()

    def output_statement(self):
        self.advance()
        if not self.current_is(TT_DELIM_LPAREN): self.report_error("Expected '('")
        else: self.advance()
        if not self.current_is(TT_DELIM_RPAREN): self.parse_value_list()
        if not self.current_is(TT_DELIM_RPAREN): self.report_error("Expected ')'")
        else: self.advance()
        self.consume_statement_end()

    def dsarv_declaration(self):
        self.advance() # Eat the keyword (linkedList, tree, etc.)
        if not self.current_is(TT_IDENTIFIER): 
            self.report_error("Expected identifier")
            return
        else: 
            self.advance() # Eat the identifier name

        # --- UPDATED: Allow optional assignment initialization ---
        if self.current_type == TT_ASSIGN:
            self.advance()
            self.expression()

        self.consume_statement_end()

    def dsarv_operation(self):
        self.advance() # ID
        self.advance() # Dot
        
        if self.current_tok is None:
            self.report_error("Unexpected End of File after '.'")
            return
        
        if self.current_type not in (TT_KEYWORD, TT_IDENTIFIER): 
            self.report_error("Expected operation name")
        else: 
            self.advance()

        if not self.current_is(TT_DELIM_LPAREN): self.report_error("Expected '('")
        else: self.advance()
        if not self.current_is(TT_DELIM_RPAREN): self.parse_value_list()
        if not self.current_is(TT_DELIM_RPAREN): self.report_error("Expected ')'")
        else: self.advance()
        self.consume_statement_end()
    
    def return_statement(self):
        self.advance()
        if not self.current_is(TT_NEWLINE) and self.current_tok is not None:
             self.expression()
        self.consume_statement_end()

    def parse_condition(self): self.expression()
    def expression(self): self.logic_or()
    
    def logic_or(self):
        self.logic_and()
        while self.current_val('or'): self.advance(); self.logic_and()
        
    def logic_and(self):
        self.equality()
        while self.current_val('and'): self.advance(); self.equality()
        
    def equality(self):
        self.relational()
        while self.current_type in (TT_REL_EQUAL, TT_REL_NOT_EQ): 
            self.advance(); self.relational()
            
    def relational(self):
        self.arithmetic()
        while self.current_type in (TT_REL_LT, TT_REL_GT, TT_REL_LTE, TT_REL_GTE): 
            self.advance(); self.arithmetic()
            
    def arithmetic(self):
        self.term()
        while self.current_type in (TT_ARITH_PLUS, TT_ARITH_MINUS): 
            self.advance(); self.term()
            
    def term(self):
        self.factor()
        while self.current_type in (TT_ARITH_MUL, TT_ARITH_DIV, TT_ARITH_FLOOR, TT_ARITH_MOD): 
            self.advance(); self.factor()
            
    def factor(self):
        if self.current_type in (TT_ARITH_PLUS, TT_ARITH_MINUS):
            self.advance(); self.factor(); return
        self.power()
        
    def power(self):
        self.primary()
        if self.current_type == TT_ARITH_POW: 
            self.advance(); self.factor()

    def primary(self):
        tok = self.current_tok
        if tok is None: 
            self.report_error("Unexpected End of File (Expected value)")
            return

        if tok.type in (TT_INT_LITERAL, TT_FLOAT_LITERAL, TT_STRING, TT_BOOL_LITERAL):
            self.advance()
        
        elif tok.type == TT_IDENTIFIER:
            self.advance()
            
            # 1. Standard Function Call: func(args)
            if self.current_is(TT_DELIM_LPAREN):
                self.advance()
                if not self.current_is(TT_DELIM_RPAREN): self.parse_value_list()
                if self.current_is(TT_DELIM_RPAREN): self.advance()
                else: self.report_error("Expected ')'")

            # 2. Method Call / Property Access: obj.method(args) or obj.prop
            while self.current_is(TT_DELIM_DOT):
                self.advance() # Eat '.'
                if not self.current_is(TT_IDENTIFIER) and not self.current_is(TT_KEYWORD):
                    self.report_error("Expected property or method name after '.'")
                    return
                self.advance() 
                if self.current_is(TT_DELIM_LPAREN):
                    self.advance()
                    if not self.current_is(TT_DELIM_RPAREN): self.parse_value_list()
                    if self.current_is(TT_DELIM_RPAREN): self.advance()
                    else: self.report_error("Expected ')'")

        # Support DSArv constructors as values (e.g. x = tree())
        elif tok.type == TT_KEYWORD and tok.value in ('tree', 'graph', 'stack', 'queue', 'linkedList', 'heap'):
             self.advance()
             if self.current_is(TT_DELIM_LPAREN):
                 self.advance()
                 if not self.current_is(TT_DELIM_RPAREN): self.parse_value_list()
                 if self.current_is(TT_DELIM_RPAREN): self.advance()
                 else: self.report_error("Expected ')'")
             else:
                 self.report_error(f"Expected '(' after {tok.value}")

        elif tok.type == TT_DELIM_LPAREN:
            self.advance()
            self.expression()
            if self.current_is(TT_DELIM_RPAREN): self.advance()
            else: self.report_error("Expected ')'")
        elif tok.type == TT_DELIM_LBRACKET:
            self.advance()
            if not self.current_is(TT_DELIM_RBRACKET): self.parse_value_list()
            if self.current_is(TT_DELIM_RBRACKET): self.advance()
            else: self.report_error("Expected ']'")
        else:
             self.report_error(f"Unexpected token '{tok.value}'")
             self.advance()

    def parse_id_list(self):
        if not self.current_is(TT_IDENTIFIER): self.report_error("Expected identifier"); return
        self.advance()
        while self.current_is(TT_DELIM_COMMA):
            self.advance()
            if not self.current_is(TT_IDENTIFIER): self.report_error("Expected identifier"); return
            else: self.advance()

    def parse_value_list(self):
        self.expression()
        while self.current_is(TT_DELIM_COMMA):
            self.advance()
            self.expression()

    def parse_body(self):
        while self.current_is(TT_NEWLINE): self.advance()
        if self.current_is(TT_INDENT):
            self.advance() 
            while not self.current_is(TT_DEDENT) and self.current_tok is not None:
                if self.current_is(TT_NEWLINE):
                    self.advance()
                    continue
                self.statement()
            if self.current_is(TT_DEDENT): self.advance()
            else: self.report_error("Expected indented block to end (missing DEDENT)")
        else:
            self.statement()

    def consume_statement_end(self):
        if self.current_is(TT_NEWLINE): self.advance()
    
    def report_error(self, details):
        if self.current_tok:
            if hasattr(self.current_tok, 'pos_start') and self.current_tok.pos_start:
                pos = self.current_tok.pos_start
                found_val = str(self.current_tok.value) if self.current_tok.value else self.current_tok.type
                details += f" (Found: '{found_val}')"
                err = InvalidSyntaxError(pos, self.current_tok.pos_end, details)
            else:
                from lexer import Position
                dummy = Position(0, 0, 0, 'Unknown', '')
                err = InvalidSyntaxError(dummy, dummy, details)
        else:
            from lexer import Position
            dummy = Position(0, 0, 0, 'EOF', '')
            err = InvalidSyntaxError(dummy, dummy, details + " at End of File")
        self.errors.append(err.as_json())

    def synchronize(self):
        self.advance()
        while self.current_tok is not None:
            if self.current_type == TT_NEWLINE:
                self.advance()
                return
            if self.current_type == TT_KEYWORD:
                return
            self.advance()