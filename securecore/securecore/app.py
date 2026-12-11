from flask import Flask, request, jsonify, render_template, Response
from datetime import datetime, timezone
from .estruturas import AVL, RubroNegra, HeapMinimo, TabelaHash
from .cifra import cifrar, decifrar
import itertools

app=Flask(__name__)
filiais=TabelaHash(); filiais.inserir('MATRIZ',{'codigo':'MATRIZ','nome':'Matriz','seed':2026})
historico=RubroNegra(); fila=HeapMinimo(); ids=itertools.count(1); sequencias=itertools.count(1)

def erro(msg,status=400):return jsonify({'erro':msg}),status

def escapar_bat(texto):
    # Escapa metacaracteres do CMD para uma atribuição sem aspas.
    texto = texto.replace('^', '^^')
    for caractere in ('&', '|', '<', '>'):
        texto = texto.replace(caractere, '^' + caractere)
    return texto.replace('%', '%%')

def desfazer_escape_bat(texto):
    # Desfaz apenas os escapes produzidos por escapar_bat, da esquerda para a direita.
    resultado=[]; i=0
    while i < len(texto):
        if texto[i] == '^' and i + 1 < len(texto) and texto[i+1] in '^&|<>':
            resultado.append(texto[i+1]); i += 2
        elif texto[i:i+2] == '%%':
            resultado.append('%'); i += 2
        else:
            resultado.append(texto[i]); i += 1
    return ''.join(resultado)
def validar_texto(t):
    if not isinstance(t,str) or not t:return 'A mensagem não pode estar vazia.'
    if len(t)>100:return 'A mensagem deve ter no máximo 100 caracteres.'
    return None
def obter_filial(codigo):return filiais.buscar(str(codigo))
def executar(texto,modo,codigo,registrar=True):
    e=validar_texto(texto)
    if e:raise ValueError(e)
    if modo not in ('cifrar','decifrar'):raise ValueError('Modo deve ser cifrar ou decifrar.')
    codigo=str(codigo).strip().upper() if isinstance(codigo,str) else codigo
    filial=obter_filial(codigo)
    if filial is None:raise ValueError('Filial inexistente.')
    if modo=='cifrar':resultado,arv,passos=cifrar(texto,filial['seed'])
    else:resultado,arv,passos=decifrar(texto,filial['seed'])
    reg={'id':next(ids),'modo':modo,'filial':codigo,'texto_entrada':texto,'resultado':resultado,'data_hora':datetime.now().astimezone().isoformat(timespec='seconds')}
    if registrar:historico.inserir(reg['id'],reg)
    return {'resultado':resultado,'registro':reg,'arvore':arv,'passos':passos}

@app.get('/')
def index():return render_template('index.html')
@app.post('/api/processar')
def api_processar():
    d=request.get_json(silent=True) or {}
    try:r=executar(d.get('texto'),d.get('modo'),d.get('filial'))
    except ValueError as e:return erro(str(e))
    return jsonify({'resultado':r['resultado'],'registro':r['registro']})
@app.post('/api/simular')
def api_simular():
    d=request.get_json(silent=True) or {}
    try:r=executar(d.get('texto'),d.get('modo'),d.get('filial'))
    except ValueError as e:return erro(str(e))
    return jsonify({'resultado':r['resultado'],'registro':r['registro'],'passos':r['passos'],'arvore':r['arvore'].para_svg(),'pre_ordem':r['arvore'].pre_ordem(),'em_ordem':r['arvore'].em_ordem(),'pos_ordem':r['arvore'].pos_ordem()})
@app.route('/api/filiais',methods=['GET','POST'])
def api_filiais():
    if request.method=='GET':return jsonify(filiais.listar())
    d=request.get_json(silent=True) or {}; codigo=d.get('codigo'); nome=d.get('nome'); seed=d.get('seed')
    if not isinstance(codigo,str) or not codigo.strip() or not isinstance(nome,str) or not nome.strip():return erro('Código e nome da filial são obrigatórios.')
    codigo=codigo.strip().upper()
    if not isinstance(seed,int) or isinstance(seed,bool) or not 1<=seed<=10006:return erro('Seed deve ser um inteiro de 1 a 10006.')
    filiais.inserir(str(codigo),{'codigo':str(codigo),'nome':nome.strip(),'seed':seed}); return jsonify({'mensagem':'Filial cadastrada/atualizada.'}),201
@app.route('/api/filiais/<codigo>',methods=['GET','DELETE'])
def api_filial(codigo):
    f=obter_filial(codigo)
    if f is None:return erro('Filial inexistente.',404)
    if request.method=='GET':return jsonify(f)
    if codigo=='MATRIZ':return erro('A filial MATRIZ não pode ser removida.')
    filiais.remover(codigo); return jsonify({'mensagem':'Filial removida.'})
@app.route('/api/fila',methods=['GET','POST'])
def api_fila():
    if request.method=='GET':return jsonify({'vetor':fila.vetor(),'valida':fila.validar()})
    d=request.get_json(silent=True) or {}; t=d.get('texto'); modo=d.get('modo'); filial=d.get('filial'); p=d.get('prioridade')
    e=validar_texto(t)
    if e:return erro(e)
    if modo not in ('cifrar','decifrar'):return erro('Modo deve ser cifrar ou decifrar.')
    if obter_filial(filial) is None:return erro('Filial inexistente.')
    if not isinstance(p,int) or isinstance(p,bool) or not 1<=p<=5:return erro('Prioridade deve ser um inteiro de 1 a 5.')
    payload={'texto':t,'modo':modo,'filial':filial}; fila.inserir(p,next(sequencias),payload); return jsonify({'mensagem':'Mensagem adicionada à fila.','fila':fila.vetor()}),201
@app.post('/api/fila/processar')
def api_fila_processar():
    todos=request.args.get('todos')=='1'; saidas=[]
    while fila.topo() is not None:
        item=fila.remover_topo(); p,seq,payload=item
        try:r=executar(payload['texto'],payload['modo'],payload['filial']); saidas.append({'prioridade':p,'resultado':r['resultado'],'registro':r['registro']})
        except ValueError as e:saidas.append({'prioridade':p,'erro':str(e)})
        if not todos:break
    if not saidas:return erro('A fila está vazia.')
    return jsonify({'processados':saidas})
@app.get('/api/historico')
def api_historico():
    try:de=int(request.args['de']) if 'de' in request.args else None; ate=int(request.args['ate']) if 'ate' in request.args else None
    except ValueError:return erro('Os limites do intervalo devem ser IDs inteiros.')
    if de is not None and ate is not None and de>ate:return erro('O ID inicial não pode ser maior que o final.')
    return jsonify(historico.intervalo(de,ate))
@app.get('/api/historico/<int:ident>')
def api_historico_id(ident):
    r=historico.buscar(ident)
    return jsonify(r) if r is not None else erro('Registro inexistente.',404)
@app.get('/api/historico/<int:ident>/exportar')
def api_exportar(ident):
    r=historico.buscar(ident)
    if r is None:return erro('Registro inexistente.',404)
    formato=request.args.get('formato','txt').lower()
    if formato not in ('txt','bat'):return erro('Formato deve ser txt ou bat.')
    conteudo=r['resultado']
    if formato=='bat':
        conteudo='@echo off\r\nset SECURECORE='+escapar_bat(conteudo)+'\r\necho %SECURECORE%\r\n'
    return Response(conteudo,mimetype='text/plain',headers={'Content-Disposition':f'attachment; filename=securecore_{ident}.{formato}'})
@app.post('/api/importar')
def api_importar():
    f=request.files.get('arquivo')
    if not f:return erro('Envie um arquivo no campo arquivo.')
    nome=(f.filename or '').lower()
    if not (nome.endswith('.txt') or nome.endswith('.bat')):return erro('Arquivo inválido: use .txt ou .bat.')
    try:conteudo=f.read().decode('utf-8-sig')
    except UnicodeDecodeError:return erro('O arquivo deve estar em UTF-8.')
    if nome.endswith('.bat'):
        # Extrai o valor da variável exportada e desfaz os escapes do CMD.
        linha=next((x for x in conteudo.splitlines() if x.lower().startswith('set securecore=')),None)
        if linha is None:return erro('Arquivo .bat não possui conteúdo SecureCore válido.')
        conteudo=desfazer_escape_bat(linha[len('set SECURECORE='):])
    conteudo=conteudo.strip()
    if not conteudo:return erro('O arquivo está vazio.')
    return jsonify({'texto':conteudo})

if __name__=='__main__':app.run(debug=True)
