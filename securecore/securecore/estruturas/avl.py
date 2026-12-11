class NoAVL:
    def __init__(self, chave):
        self.chave = chave; self.esq = None; self.dir = None; self.altura = 1

_OMITIDO = object()

class AVL:
    def __init__(self): self.raiz = None; self.rotacoes = []
    def altura(self, n=_OMITIDO):
        if n is _OMITIDO: n = self.raiz
        return n.altura if n else 0
    def _atualiza(self, n): n.altura = 1 + max(self.altura(n.esq), self.altura(n.dir))
    def _fb(self, n): return self.altura(n.esq) - self.altura(n.dir) if n else 0
    def _dir(self, y):
        x=y.esq; t=x.dir; x.dir=y; y.esq=t; self._atualiza(y); self._atualiza(x); return x
    def _esq(self, x):
        y=x.dir; t=y.esq; y.esq=x; x.dir=t; self._atualiza(x); self._atualiza(y); return y
    def inserir(self, chave): self.raiz=self._inserir(self.raiz, chave)
    def _inserir(self,n,k):
        if not n: return NoAVL(k)
        if k < n.chave: n.esq=self._inserir(n.esq,k)
        elif k > n.chave: n.dir=self._inserir(n.dir,k)
        else: return n
        self._atualiza(n); b=self._fb(n)
        if b>1 and k<n.esq.chave: self.rotacoes.append({'chave':k,'caso':'LL'}); return self._dir(n)       # LL
        if b < -1 and k>n.dir.chave: self.rotacoes.append({'chave':k,'caso':'RR'}); return self._esq(n)    # RR
        if b>1 and k>n.esq.chave: self.rotacoes.append({'chave':k,'caso':'LR'}); n.esq=self._esq(n.esq); return self._dir(n) # LR
        if b < -1 and k<n.dir.chave: self.rotacoes.append({'chave':k,'caso':'RL'}); n.dir=self._dir(n.dir); return self._esq(n) # RL
        return n
    def buscar(self,k):
        n=self.raiz
        while n:
            if k==n.chave:return n
            n=n.esq if k<n.chave else n.dir
        return None
    def _percurso(self, ordem):
        out=[]
        def walk(n):
            if not n:return
            if ordem=='pre':out.append(n.chave)
            walk(n.esq)
            if ordem=='in':out.append(n.chave)
            walk(n.dir)
            if ordem=='pos':out.append(n.chave)
        walk(self.raiz); return out
    def pre_ordem(self):return self._percurso('pre')
    def em_ordem(self):return self._percurso('in')
    def pos_ordem(self):return self._percurso('pos')
    def validar_balanceamento(self):
        def check(n):
            if not n:return True,0
            a,ha=check(n.esq); b,hb=check(n.dir)
            return a and b and abs(ha-hb)<=1 and n.altura==1+max(ha,hb),1+max(ha,hb)
        return check(self.raiz)[0]
    def para_svg(self):
        out=[]
        def walk(n,parent=None,depth=0):
            if not n:return
            out.append({'chave':n.chave,'pai':parent,'nivel':depth})
            walk(n.esq,n.chave,depth+1); walk(n.dir,n.chave,depth+1)
        walk(self.raiz); return out
