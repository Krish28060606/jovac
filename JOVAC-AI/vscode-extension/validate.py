import ast, json, sys
try:
    p=json.load(sys.stdin)
    a,b=(ast.parse(p[k],type_comments=True) for k in ('original','modified'))
    print(json.dumps({'equal':ast.dump(a)==ast.dump(b),'profile':{'variables':len({n.id for n in ast.walk(a) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store)}),'loops':sum(isinstance(n,(ast.For,ast.AsyncFor,ast.While)) for n in ast.walk(a)), 'functions':sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in ast.walk(a)),'classes':sum(isinstance(n,ast.ClassDef) for n in ast.walk(a))}}))
except Exception as e:
    print(json.dumps({'equal':False,'error':str(e)}))
