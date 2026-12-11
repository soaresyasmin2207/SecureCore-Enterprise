from securecore.estruturas.avl import AVL
from securecore.estruturas.rubro_negra import RubroNegra
from securecore.estruturas.heap import HeapMinimo
from securecore.estruturas.hash_aberto import TabelaHash

def test_avl_rotacoes_e_percursos():
    for seq in ([30,20,10],[10,20,30],[30,10,20],[10,30,20]):
        a=AVL()
        for x in seq:a.inserir(x)
        assert a.raiz.chave==20 and a.validar_balanceamento()
        assert a.pre_ordem()==[20,10,30]
        assert a.em_ordem()==[10,20,30]
        assert a.pos_ordem()==[10,30,20]

def test_rubro_negra():
    r=RubroNegra()
    for x in [7,3,18,10,22,8,11,26,2,6,13]:r.inserir(x,{'id':x})
    assert r.validar() and r.buscar(10)=={'id':10}
    assert [x['id'] for x in r.intervalo(6,13)]==[6,7,8,10,11,13]

def test_heap_fifo():
    h=HeapMinimo();h.inserir(2,1,'a');h.inserir(1,2,'b');h.inserir(1,3,'c')
    assert h.remover_topo()[2]=='b';assert h.remover_topo()[2]=='c';assert h.validar()

def test_hash_tombstone_redimensionamento():
    h=TabelaHash()
    for i in range(30):h.inserir(str(i),i)
    assert h.buscar('20')==20 and h.remover('20') and h.buscar('20') is None
    h.inserir('novo',99);assert h.buscar('novo')==99
