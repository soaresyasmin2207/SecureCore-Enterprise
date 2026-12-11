class HeapMinimo:
    def __init__(self,itens=None):
        self.dados=[]
        if itens:
            self.dados=list(itens)
            for i in range(len(self.dados)//2-1,-1,-1): self._descer(i)
    def heapify(self,itens):
        self.dados=list(itens)
        for i in range(len(self.dados)//2-1,-1,-1): self._descer(i)
    def _menor(self,a,b):
        # item: prioridade, sequencia, payload
        return (a[0],a[1]) <= (b[0],b[1])
    def _subir(self,i):
        while i>0:
            p=(i-1)//2
            if self._menor(self.dados[p],self.dados[i]):break
            self.dados[p],self.dados[i]=self.dados[i],self.dados[p]; i=p
    def _descer(self,i):
        n=len(self.dados)
        while True:
            e=2*i+1; d=e+1; m=i
            if e<n and not self._menor(self.dados[m],self.dados[e]):m=e
            if d<n and not self._menor(self.dados[m],self.dados[d]):m=d
            if m==i:break
            self.dados[i],self.dados[m]=self.dados[m],self.dados[i]; i=m
    def inserir(self,prioridade,sequencia,payload):
        self.dados.append((prioridade,sequencia,payload)); self._subir(len(self.dados)-1)
    def topo(self):return self.dados[0] if self.dados else None
    def remover_topo(self):
        if not self.dados:return None
        if len(self.dados)==1:return self.dados.pop()
        r=self.dados[0]; self.dados[0]=self.dados.pop(); self._descer(0); return r
    def validar(self):
        return all(self._menor(self.dados[(i-1)//2],self.dados[i]) for i in range(1,len(self.dados)))
    def vetor(self):return [{'prioridade':x[0],'ordem':x[1],'mensagem':x[2]} for x in self.dados]
