VERMELHO=True; PRETO=False
class NoRN:
    def __init__(self,chave=None,valor=None,cor=PRETO):self.chave=chave; self.valor=valor; self.cor=cor; self.esq=None; self.dir=None; self.pai=None
class RubroNegra:
    def __init__(self):
        self.nil=NoRN(); self.raiz=self.nil
    def _esq(self,x):
        y=x.dir; x.dir=y.esq
        if y.esq is not self.nil:y.esq.pai=x
        y.pai=x.pai
        if x.pai is self.nil:self.raiz=y
        elif x is x.pai.esq:x.pai.esq=y
        else:x.pai.dir=y
        y.esq=x; x.pai=y
    def _dir(self,y):
        x=y.esq; y.esq=x.dir
        if x.dir is not self.nil:x.dir.pai=y
        x.pai=y.pai
        if y.pai is self.nil:self.raiz=x
        elif y is y.pai.dir:y.pai.dir=x
        else:y.pai.esq=x
        x.dir=y; y.pai=x
    def inserir(self,chave,valor):
        z=NoRN(chave,valor,VERMELHO); z.esq=z.dir=self.nil; y=self.nil; x=self.raiz
        while x is not self.nil:
            y=x
            if z.chave<x.chave:x=x.esq
            elif z.chave>x.chave:x=x.dir
            else:x.valor=valor; return
        z.pai=y
        if y is self.nil:self.raiz=z
        elif z.chave<y.chave:y.esq=z
        else:y.dir=z
        self._corrigir(z)
    def _corrigir(self,z):
        while z.pai.cor==VERMELHO:
            if z.pai is z.pai.pai.esq:
                y=z.pai.pai.dir
                if y.cor==VERMELHO:z.pai.cor=PRETO; y.cor=PRETO; z.pai.pai.cor=VERMELHO; z=z.pai.pai
                else:
                    if z is z.pai.dir:z=z.pai; self._esq(z)
                    z.pai.cor=PRETO; z.pai.pai.cor=VERMELHO; self._dir(z.pai.pai)
            else:
                y=z.pai.pai.esq
                if y.cor==VERMELHO:z.pai.cor=PRETO; y.cor=PRETO; z.pai.pai.cor=VERMELHO; z=z.pai.pai
                else:
                    if z is z.pai.esq:z=z.pai; self._dir(z)
                    z.pai.cor=PRETO; z.pai.pai.cor=VERMELHO; self._esq(z.pai.pai)
        self.raiz.cor=PRETO
    def buscar(self,k):
        x=self.raiz
        while x is not self.nil and x.chave!=k:x=x.esq if k<x.chave else x.dir
        return None if x is self.nil else x.valor
    def em_ordem(self):
        out=[]
        def walk(n):
            if n is self.nil:return
            walk(n.esq); out.append({'id':n.chave,'registro':n.valor}); walk(n.dir)
        walk(self.raiz); return out
    def intervalo(self,de=None,ate=None):
        out=[]
        def walk(n):
            if n is self.nil:return
            if de is None or n.chave>de:walk(n.esq)
            if (de is None or n.chave>=de) and (ate is None or n.chave<=ate):out.append({'id':n.chave,'registro':n.valor})
            if ate is None or n.chave<ate:walk(n.dir)
        walk(self.raiz); return out
    def validar(self):
        if self.raiz is self.nil:return True
        if self.raiz.cor!=PRETO:return False
        def check(n,lo,hi):
            if n is self.nil:return True,1
            if (lo is not None and n.chave<=lo) or (hi is not None and n.chave>=hi):return False,0
            if n.cor==VERMELHO and (n.esq.cor==VERMELHO or n.dir.cor==VERMELHO):return False,0
            a,ha=check(n.esq,lo,n.chave); b,hb=check(n.dir,n.chave,hi)
            return a and b and ha==hb,ha+(1 if n.cor==PRETO else 0)
        return check(self.raiz,None,None)[0]
