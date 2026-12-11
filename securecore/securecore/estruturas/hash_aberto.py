VAZIO=object(); REMOVIDO=object()
class TabelaHash:
    def __init__(self, capacidade=11): self.capacidade=capacidade; self.tabela=[VAZIO]*capacidade; self.quantidade=0; self.usados=0
    def _hash(self,chave):
        h=0
        for i,c in enumerate(str(chave)):h=(h*37+ord(c)*(i+1))%self.capacidade
        return h
    def _indices(self,chave):
        inicio=self._hash(chave)
        for i in range(self.capacidade):yield (inicio+i)%self.capacidade
    def buscar(self,chave):
        for i in self._indices(chave):
            x=self.tabela[i]
            if x is VAZIO:return None
            if x is not REMOVIDO and x[0]==chave:return x[1]
        return None
    def inserir(self,chave,valor):
        if (self.usados+1)/self.capacidade>0.7:self._redimensionar(self.capacidade*2+1)
        primeiro_rem=None
        for i in self._indices(chave):
            x=self.tabela[i]
            if x is not REMOVIDO and x is not VAZIO and x[0]==chave:self.tabela[i]=(chave,valor); return
            if x is REMOVIDO and primeiro_rem is None:primeiro_rem=i
            if x is VAZIO:
                pos=primeiro_rem if primeiro_rem is not None else i
                if self.tabela[pos] is VAZIO:self.usados+=1
                self.tabela[pos]=(chave,valor); self.quantidade+=1; return
        self._redimensionar(self.capacidade*2+1); self.inserir(chave,valor)
    def remover(self,chave):
        for i in self._indices(chave):
            x=self.tabela[i]
            if x is VAZIO:return False
            if x is not REMOVIDO and x[0]==chave:self.tabela[i]=REMOVIDO; self.quantidade-=1; return True
        return False
    def _redimensionar(self,nova):
        antigos=[x for x in self.tabela if x is not VAZIO and x is not REMOVIDO]
        self.capacidade=nova; self.tabela=[VAZIO]*nova; self.quantidade=0; self.usados=0
        for k,v in antigos:self.inserir(k,v)
    def listar(self):
        return [{'posicao':i,'estado':'vazia' if x is VAZIO else ('removida' if x is REMOVIDO else 'ocupada'),'codigo':None if x is VAZIO or x is REMOVIDO else x[0],'valor':None if x is VAZIO or x is REMOVIDO else x[1]} for i,x in enumerate(self.tabela)]
