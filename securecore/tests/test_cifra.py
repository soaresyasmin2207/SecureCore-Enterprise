from securecore.cifra import cifrar,decifrar

def test_vetor_oficial():
    resultado,_,_=cifrar('AVL!',2026)
    assert resultado=='xLTCh8KccQ=='
    original,_,_=decifrar(resultado,2026)
    assert original=='AVL!'

def test_roundtrip():
    texto='Mensagem de teste!'
    c,_,_=cifrar(texto,123)
    d,_,_=decifrar(c,123)
    assert d==texto
