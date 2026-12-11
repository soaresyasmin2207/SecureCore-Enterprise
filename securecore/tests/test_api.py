from securecore.app import app

def test_api_processamento_e_historico():
    c=app.test_client()
    r=c.post('/api/processar',json={'texto':'AVL!','modo':'cifrar','filial':'MATRIZ'})
    assert r.status_code==200 and r.json['resultado']=='xLTCh8KccQ=='
    assert c.get('/api/historico').status_code==200

def test_validacao():
    c=app.test_client()
    assert c.post('/api/processar',json={'texto':'','modo':'cifrar','filial':'MATRIZ'}).status_code==400
    assert c.get('/api/filiais/MATRIZ').status_code==200
    assert c.delete('/api/filiais/MATRIZ').status_code==400
