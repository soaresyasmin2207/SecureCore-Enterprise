import base64
from .estruturas.avl import AVL

def construir(texto,seed):
    arv=AVL()
    for i in range(len(texto)):arv.inserir((i*31+seed)%10007)
    pre=arv.pre_ordem(); pos=arv.pos_ordem()
    return arv,pre,pos

def cifrar(texto,seed):
    arv,pre,pos=construir(texto,seed); chars=[]; passos=[]
    for i,c in enumerate(texto):
        shift=(pre[i]+pos[i])%256; novo=chr((ord(c)+shift)%1114112); chars.append(novo)
        parcial=AVL()
        for j in range(i+1):parcial.inserir((j*31+seed)%10007)
        chave=(i*31+seed)%10007
        passos.append({'indice':i,'caractere':c,'codigo':ord(c),'K_pre':pre[i],'K_pos':pos[i],'shift':shift,'codigo_resultante':ord(novo),'caractere_resultante':novo,'rotacoes': [x['caso'] for x in arv.rotacoes if x['chave']==chave], 'avl_parcial':parcial.para_svg()})
    bruto=''.join(chars); resultado=base64.b64encode(bruto.encode('utf-8')).decode('ascii')
    return resultado,arv,passos

def decifrar(texto,seed):
    try: bruto=base64.b64decode(texto,validate=True).decode('utf-8')
    except Exception as e: raise ValueError('Base64 inválido ou corrompido.') from e
    arv,pre,pos=construir(bruto,seed); chars=[]; passos=[]
    for i,c in enumerate(bruto):
        shift=(pre[i]+pos[i])%256; novo=chr((ord(c)-shift)%1114112); chars.append(novo)
        parcial=AVL()
        for j in range(i+1):parcial.inserir((j*31+seed)%10007)
        chave=(i*31+seed)%10007
        passos.append({'indice':i,'caractere':c,'codigo':ord(c),'K_pre':pre[i],'K_pos':pos[i],'shift':shift,'codigo_resultante':ord(novo),'caractere_resultante':novo,'rotacoes': [x['caso'] for x in arv.rotacoes if x['chave']==chave], 'avl_parcial':parcial.para_svg()})
    return ''.join(chars),arv,passos
