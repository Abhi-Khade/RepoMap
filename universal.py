import os,re,ast
from pathlib import Path
LANG={'.py':'Python','.js':'JavaScript','.jsx':'JavaScript','.mjs':'JavaScript','.cjs':'JavaScript','.ts':'TypeScript','.tsx':'TypeScript','.html':'HTML','.htm':'HTML','.css':'CSS','.scss':'SCSS','.sass':'Sass','.vue':'Vue','.svelte':'Svelte','.c':'C','.h':'C/C++','.cpp':'C++','.cc':'C++','.hpp':'C++','.rs':'Rust','.go':'Go','.java':'Java','.kt':'Kotlin','.kts':'Kotlin','.cs':'C#','.swift':'Swift','.rb':'Ruby','.php':'PHP','.sh':'Shell','.fish':'Fish','.lua':'Lua','.dart':'Dart','.sql':'SQL','.json':'JSON','.yaml':'YAML','.yml':'YAML','.toml':'TOML','.xml':'XML','.md':'Markdown','.gradle':'Gradle','.cmake':'CMake','.zig':'Zig','.ex':'Elixir','.exs':'Elixir','.r':'R','.scala':'Scala','.pl':'Perl','.proto':'Protobuf','.graphql':'GraphQL','.tf':'Terraform'}
IMAGES={".png",".jpg",".jpeg",".webp",".gif",".bmp",".ico"}
LANG.update({x:"Image" for x in IMAGES})
SKIP={'.git','.venv','venv','node_modules','__pycache__','build','dist','target','vendor','.next','.gradle','.idea','coverage','out','bin','obj','decompiled','apktool','smali','generated','third_party','third-party','__MACOSX'}
PATTERNS=[r'''\b(?:import|export)\s+(?:[^;\n]*?\s+from\s+)?["']([^"']+)["']''',r'''\b(?:require|import|include|require_once|include_once)\s*\(\s*["']([^"']+)["']''',r'''^\s*#\s*include\s*["<]([^">]+)[">]''',r'''\b(?:src|href)\s*=\s*["']([^"']+)["']''',r'''@(?:import|use)\s+["']([^"']+)["']''',r'''^\s*(?:import|using)\s+([\w.]+)\s*;?\s*$''',r'''^\s*import\s+"([^"\n]+)"''',r'''^\s*mod\s+(\w+)\s*;''',r'''^\s*(?:require_relative|source)\s+["']([^"']+)["']''']
def scan(root):
 root=Path(root).resolve(); nodes=[]; errors=[]; refs={}; index={}; modules={}; limited=False; qualified={}; skipped=[]; sources={}; packages={}; declarations={}; reasons={}
 for base,dirs,files in os.walk(root):
  skipped.extend(str((Path(base)/d).relative_to(root)) for d in dirs if d in SKIP or d.startswith("smali_classes"))
  dirs[:]=sorted(d for d in dirs if d not in SKIP and not d.startswith("smali_classes") and not d.startswith('.') and not (Path(base)/d).is_symlink())
  for f in sorted(files):
   p=Path(base)/f; lang=LANG.get(p.suffix.lower()) or {'Dockerfile':'Docker','Makefile':'Make','CMakeLists.txt':'CMake'}.get(f)
   if not lang or p.is_symlink(): continue
   if len(nodes)>=2000: limited=True; break
   rel=p.relative_to(root).as_posix(); n=dict(id=rel,name=f,folder=str(Path(rel).parent),language=lang,lines=0,symbols=[],external=[]); nodes.append(n); index[rel]=n; refs[rel]=[]
   mod=str(Path(rel).with_suffix('')).replace('/','.').removesuffix('.__init__'); modules[mod]=rel
   if mod.startswith('src.'): modules[mod[4:]]=rel
   try:
    if lang=='Image': continue
    if p.stat().st_size>2000000: raise ValueError('File exceeds 2 MB')
    s=p.read_text(encoding='utf-8',errors='replace'); n['lines']=len(s.splitlines()); sources[rel]=s
    if lang in ("Java","Kotlin"):
     pkg=re.search(r"(?m)^\s*package\s+([\w.]+)",s)
     if pkg: packages[rel]=pkg[1]; qualified[pkg[1]+"."+p.stem]=rel
     refs[rel].extend(re.findall(r"(?m)^\s*import\s+(?:static\s+)?([\w.]+)",s))
    if lang=='Python':
     tree=ast.parse(s); package=mod if f=='__init__.py' else mod.rpartition('.')[0]
     for a in ast.walk(tree):
      if isinstance(a,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): n['symbols'].append(dict(name=a.name,line=a.lineno,kind='class' if isinstance(a,ast.ClassDef) else 'function'))
      elif isinstance(a,ast.Import): refs[rel].extend(x.name for x in a.names)
      elif isinstance(a,ast.ImportFrom):
       prefix=a.module or ''
       if a.level: prefix='.'.join(package.split('.')[:max(0,len(package.split('.'))-a.level+1)]+([prefix] if prefix else []))
       refs[rel].extend((prefix+'.' if prefix else '')+x.name for x in a.names)
    else:
     if lang in ('JavaScript','TypeScript','Vue','Svelte'):
      refs[rel].extend(re.findall(r"\bfrom\s+['\"]([^'\"]+)['\"]",s))
     if lang=='Rust':
      refs[rel].extend(re.findall(r"(?m)^\s*(?:pub\s+)?mod\s+(\w+)\s*;",s))
     for pat in PATTERNS: refs[rel].extend(re.findall(pat,s,re.M))
     for m in re.finditer(r'\b(class|interface|struct|enum|function|func|fn|fun|def|trait|record)\s+([A-Za-z_$][\w$]*)',s): n['symbols'].append(dict(name=m[2],kind=m[1],line=s.count('\n',0,m.start())+1))
   except (OSError,ValueError,SyntaxError) as e: errors.append(dict(file=rel,error=str(e)))
  if limited: break
 # Index declared JVM symbols, not just filenames (Kotlin top-level functions).
 for n in nodes:
  rel=n['id']; pkg=packages.get(rel,'')
  if n['language'] not in ('Java','Kotlin'): continue
  for sym in n['symbols']:
   key=(pkg,sym['name']); declarations.setdefault(key,set()).add(rel)
  for m in re.finditer(r'(?m)^\s*(?:(?:public|private|internal|protected|const|lateinit|override)\s+)*(?:val|var|object|typealias)\s+(\w+)',sources.get(rel,'')):
   declarations.setdefault((pkg,m[1]),set()).add(rel)
 for (pkg,name),ids in declarations.items():
  if len(ids)==1: qualified[(pkg+'.' if pkg else '')+name]=next(iter(ids))
 edges=set()
 # Resolve same-package and wildcard-import references conservatively.
 for rel,pkg in packages.items():
  source=sources.get(rel,''); clean=re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"',' ',source)
  clean=re.sub(r'(?m)^\s*(?:package|import)\s+[^\n]+',' ',clean)
  tokens=set(re.findall(r'\b[A-Za-z_]\w*\b',clean)); own={x['name'] for x in index[rel]['symbols']}
  allowed={pkg}|set(re.findall(r'(?m)^\s*import\s+([\w.]+)\.\*',source))
  for name in tokens-own:
   candidates=set().union(*(declarations.get((k,name),set()) for k in allowed))-{rel}
   if len(candidates)==1:
    target=next(iter(candidates)); edges.add((rel,target)); reasons[(rel,target)]='JVM symbol reference (inferred)'
 # Android resource references, scoped to unique resource files.
 resources={}
 for n in nodes:
  m=re.search(r'(?:^|/)res/([^/]+)/([^/]+)\.xml$',n['id'])
  if m: resources.setdefault((m[1].split('-')[0],m[2]),set()).add(n['id'])
 for rel,source in sources.items():
  matches=re.findall(r'\bR\.(\w+)\.(\w+)',source)+re.findall(r'(?<![\w:])@(\w+)/(\w+)',source)
  for key in matches:
   ids=resources.get(key,set())-{rel}
   if len(ids)==1:
    target=next(iter(ids)); edges.add((rel,target)); reasons[(rel,target)]='Android resource reference'

 for n in nodes:
  rel=n['id']; parent=Path(rel).parent
  for raw in set(refs[rel]):
   if raw.startswith(('http:','https:','data:','#','mailto:')): continue
   target=None; name=raw
   if n["language"] in ("Java","Kotlin"):
    while name:
     if name in qualified: target=qualified[name]; break
     name=name.rpartition(".")[0]
   if n['language']=='Python':
    while name:
     if name in modules: target=modules[name]; break
     name=name.rpartition('.')[0]
   elif not target:
    raw=raw.split('?')[0].split('#')[0]; candidates=[os.path.normpath(str(parent/raw)),raw.lstrip('/'), 'src/'+raw.removeprefix('@/')]
    if '.' in raw and '/' not in raw: candidates.append(raw.replace('.','/'))
    for c in candidates:
     for v in [c]+[c+e for e in LANG]+[c+'/index'+e for e in ('.js','.ts','.jsx','.tsx')]+[c+'/mod.rs']:
      if v in index: target=v; break
     if target: break
   if target and target!=rel: edges.add((rel,target)); reasons[(rel,target)]='Import / path reference'
   elif not target: n['external'].append(raw)
  n['external'].sort()
 return dict(root=str(root),nodes=nodes,edges=[dict(source=a,target=b,kind=reasons.get((a,b),'Static reference')) for a,b in sorted(edges)],errors=errors,limited=limited,skipped=skipped)
