import re
import sys

class StrixCompiler:
    def __init__(self):
        self.indent_level = 0
        self.current_class = None
        self.variables = set()
        self.classes = set()  
    def compile(self, code: str) -> str:
        lines = [line.strip() for line in code.split('\n') if line.strip()]
        python_lines = []
        
        for line in lines:
            try:
                if line.startswith('class '):
                    python_line = self._compile_class(line)
                    if python_line:
                        python_lines.append(python_line)
                        self.classes.add(line.split()[1])
                elif line.startswith('func '):
                    python_lines.append(self._compile_function(line))
                elif line.startswith(('int ', 'str ', 'float ')):
                    python_lines.append(self._compile_var_decl(line))
                elif line.startswith('echo('):
                    python_lines.append(self._compile_echo(line))
                elif line == 'end':
                    self.indent_level = max(0, self.indent_level - 1)
                    if self.indent_level == 0:
                        self.current_class = None
                elif self._is_object_creation(line):  
                    python_lines.append(self._compile_object_creation(line))
                else:
                    python_lines.append(self._indent() + line)
            except Exception as e:
                raise CompilationError(f"Ошибка в строке: '{line}'\n{str(e)}")
        
        return '\n'.join(python_lines)

    def _is_object_creation(self, line: str) -> bool:
        parts = line.split()
        return len(parts) >= 4 and parts[0] in self.classes and parts[2] == '='

    def _compile_object_creation(self, line: str) -> str:
        parts = line.split()
        class_name = parts[0]
        var_name = parts[1]
        args = ' '.join(parts[3:])
        
        return f"{self._indent()}{var_name} = {class_name}({args})"

    def _compile_class(self, line: str) -> str:
        class_name = line[6:].split(':')[0].strip()
        self.current_class = class_name
        self.indent_level += 1
        return f"class {class_name}:"

    def _compile_function(self, line: str) -> str:
        match = re.match(r'func\s+(int|str|float|void)\s+(\w+)\((.*)\):', line)
        if not match:
            return line
            
        return_type, name, params = match.groups()
        py_params = ['self'] if self.current_class else []
        for p in params.split(','):
            p = p.strip()
            if p:
                if ' ' in p:
                    param_type, param_name = p.split()
                    py_params.append(param_name)
                else:
                    py_params.append(p)
        
        result = [f"{self._indent()}def {name}({', '.join(py_params)}):"]
        self.indent_level += 1
        return '\n'.join(result)

    def _compile_var_decl(self, line: str) -> str:
        match = re.match(r'(int|str|float)\s+(\w+)\s*=\s*(.+)', line)
        if not match:
            return line
            
        var_type, var_name, value = match.groups()
        return f"{self._indent()}{var_name} = {value}"

    def _compile_echo(self, line: str) -> str:
        expr = line[5:-1].strip()
        return f"{self._indent()}print({expr})"

    def _indent(self) -> str:
        return '    ' * self.indent_level

    def execute(self, code: str):
        python_code = self.compile(code)
        with open('python_code.py', 'w+', encoding='utf-8') as file:
            file.write(python_code)
        try:
            exec(python_code, {}, {})
        except Exception as e:
            print(f"Ошибка выполнения: {e}")
            print("\nСгенерированный Python-код:")
            print(python_code)
            sys.exit(1)

class CompilationError(Exception):
    pass

if __name__ == "__main__":
    compiler = StrixCompiler()
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            code = f.read()
    else:
        print('I dont see your code! Go work;)')
    
    try:
        compiler.execute(code)
    except CompilationError as e:
        print(f"Ошибка компиляции: {e}")
        sys.exit(1)