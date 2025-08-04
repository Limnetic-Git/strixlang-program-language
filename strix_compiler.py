import re
import sys

class StrixCompiler:
    def __init__(self):
        self.indent = 0
        self.variables = set()
        self.functions = set()

    def _remove_parens(self, condition: str) -> str:
        condition = condition.strip()
        if condition.startswith('(') and condition.endswith(')'):
            return condition[1:-1]
        return condition

    def compile(self, code: str) -> str:
        lines = [line.strip() for line in code.split('\n') if line.strip()]
        python_lines = []
        
        for line in lines:
            try:
                if line.startswith(('int ', 'str ', 'float ')):
                    match = re.match(r'(int|str|float)\s+(\w+)\s*=\s*(.+)', line)
                    if match:
                        var_type, var_name, value = match.groups()
                        self.variables.add(var_name)
                        python_lines.append(f"{'    ' * self.indent}{var_name} = {value}")
                
                elif line.startswith('func '):
                    match = re.match(r'func\s+(int|str|float)\s+(\w+)\((.*)\):', line)
                    if match:
                        return_type, func_name, params = match.groups()
                        self.functions.add(func_name)
                        py_params = []
                        for p in params.split(','):
                            p = p.strip()
                            if p:
                                if ' ' in p:
                                    param_type, param_name = p.split()
                                    self.variables.add(param_name)
                                    py_params.append(param_name)
                                else:
                                    py_params.append(p)
                        python_lines.append(f"{'    ' * self.indent}def {func_name}({', '.join(py_params)}):")
                        self.indent += 1
                
                elif line.startswith('while '):
                    condition = self._remove_parens(line[6:].split(':')[0])
                    python_lines.append(f"{'    ' * self.indent}while {condition}:")
                    self.indent += 1
                
                elif '++' in line:
                    var = line.replace(';', '').replace('++', '').strip()
                    if var in self.variables:
                        python_lines.append(f"{'    ' * self.indent}{var} += 1")
                    else:
                        raise NameError(f"Необъявленная переменная: {var}")
                
                elif '--' in line: 
                    var = line.replace(';', '').replace('--', '').strip()
                    if var in self.variables:
                        python_lines.append(f"{'    ' * self.indent}{var} -= 1")
                    else:
                        raise NameError(f"Необъявленная переменная: {var}")
                    
                elif line.startswith('echo('):
                    expr = line[5:-1].strip()
                    python_lines.append(f"{'    ' * self.indent}print({expr})")
                
                elif line == 'end':
                    self.indent = max(0, self.indent - 1)
                
                elif line.startswith('return '):
                    expr = line[7:].strip()
                    python_lines.append(f"{'    ' * self.indent}return {expr}")
                
                else:
                    python_lines.append(f"{'    ' * self.indent}{line}")
            
            except Exception as e:
                raise CompilationError(f"Ошибка в строке: '{line}'\n{str(e)}")
        
        return '\n'.join(python_lines)

    def execute(self, code: str):
        python_code = self.compile(code)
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
