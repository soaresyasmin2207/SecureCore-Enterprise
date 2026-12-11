# SecureCore Enterprise

Aplicação acadêmica em Python 3.11+ e Flask 3 para cifrar e decifrar mensagens, demonstrando a geração das chaves por uma árvore AVL. As quatro estruturas exigidas são implementadas manualmente, sem `heapq`, `bisect`, `sortedcontainers`, `bintrees`, bibliotecas de árvore, `dict`, `set` ou `collections` como implementação da tabela hash.

> Projeto de estudo: leia e compreenda as estruturas e o algoritmo antes da apresentação. O professor pode solicitar que você explique qualquer trecho do código.

## 1. Como executar no Windows / VS Code

Abra a pasta que contém `run.py` no VS Code. No terminal PowerShell:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py
```

Se o PowerShell bloquear a ativação, use o Prompt de Comando (CMD):

```bat
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python run.py
```

Também é possível executar `iniciar.bat` no Windows. Abra `http://127.0.0.1:5000` no navegador.

## 2. Testes

Com o ambiente virtual ativado:

```powershell
python -m pytest -q
```

Os testes cobrem as quatro estruturas, o vetor oficial da cifra e as rotas Flask. A dependência Flask é instalada pelo comando `pip install -r requirements.txt`.

## 3. Funcionalidades da interface

- Entrada de texto com contador, modos Cifrar/Decifrar e seleção de filial/prioridade.
- Colar, carregar `.txt`/`.bat`, selecionar e limpar.
- Simulação por caractere: Próximo, Anterior, execução automática a cada 700 ms, pausa e Reiniciar.
- Execução instantânea, faixa de caracteres e detalhamento matemático.
- Desenho SVG da AVL, zoom, centralização e navegação por arraste.
- Resultado copiável, exportável em `.txt`/`.bat` e compartilhável por WhatsApp/e-mail.
- Painéis da fila de prioridade, tabela hash das filiais e histórico rubro-negro com filtro por ID.
- A filial `MATRIZ` é criada automaticamente com seed 2026 e não pode ser removida.

Os dados são mantidos em memória e reiniciam quando o servidor é encerrado. Não há banco de dados porque ele não foi solicitado no enunciado.

## 4. API JSON

| Método | Rota | Função |
|---|---|---|
| GET | `/` | Interface web |
| POST | `/api/processar` | Cifra/decifra e registra no histórico |
| POST | `/api/simular` | Processa e devolve passos e árvore |
| GET, POST | `/api/filiais` | Lista/cadastra filiais (`codigo`, `nome`, `seed`) |
| GET, DELETE | `/api/filiais/<codigo>` | Consulta/remove filial (MATRIZ protegida) |
| GET, POST | `/api/fila` | Consulta/enfileira (`texto`, `modo`, `filial`, `prioridade`) |
| POST | `/api/fila/processar` | Processa próximo; `?todos=1` processa todos |
| GET | `/api/historico` | Lista; aceita `?de=` e `?ate=` |
| GET | `/api/historico/<id>` | Consulta registro |
| GET | `/api/historico/<id>/exportar?formato=txt\|bat` | Exporta resultado |
| POST | `/api/importar` | Importa arquivo multipart `.txt`/`.bat` no campo `arquivo` |

Corpos JSON de processamento: `{"texto":"Olá","modo":"cifrar","filial":"MATRIZ"}`. Erros de validação retornam `{"erro":"mensagem"}` com HTTP 400; recurso inexistente retorna 404.

## 5. Estruturas de dados implementadas

### AVL — `securecore/estruturas/avl.py`

Inserção recursiva com LL, RR, LR e RL; busca; altura; pré-ordem, em-ordem e pós-ordem; verificação do fator de balanceamento em todos os nós. Inserção e busca: O(log n) quando balanceada; percurso e validação: O(n).

### Rubro-negra — `securecore/estruturas/rubro_negra.py`

Inserção com recoloração e rotações simétricas; busca por ID; listagem ordenada; consulta por intervalo; validação da raiz preta, folhas NIL pretas, ausência de vermelho consecutivo, ordenação e altura negra uniforme. Busca/inserção: O(log n); listagem: O(n); intervalo: O(log n + k) em condições usuais.

### Heap binário mínimo — `securecore/estruturas/heap.py`

Vetor binário; prioridade menor primeiro e sequência crescente para FIFO em empates; inserir, topo, remover, heapify bottom-up e validação. Inserção/remoção: O(log n); topo: O(1); heapify: O(n).

### Tabela hash aberta — `securecore/estruturas/hash_aberto.py`

Endereçamento aberto por sondagem linear, função hash própria determinística, tombstone e redimensionamento antes de ultrapassar fator de carga 0,7. Operações O(1) esperado e O(n) no pior caso; redimensionamento O(n). O vetor mostra posições vazias, ocupadas e removidas.

## 6. Algoritmo da cifra

Para cada posição `i`, insere na AVL a chave `(i * 31 + seed) % 10007`. Após montar a árvore, obtém os percursos pré-ordem e pós-ordem. Calcula `shift_i = (K_pre[i] + K_pos[i]) % 256` e desloca o ponto de código Unicode módulo 1.114.112. O texto cifrado é codificado em UTF-8 e Base64. A decifragem desfaz Base64, reconstrói a AVL e subtrai o mesmo deslocamento.

Vetor de conferência do enunciado: com seed `2026`, `AVL!` deve produzir `xLTCh8KccQ==`.

## 7. Estrutura do repositório

```text
run.py
requirements.txt
README.md
iniciar.bat
securecore/
  app.py
  cifra.py
  estruturas/
    avl.py
    rubro_negra.py
    heap.py
    hash_aberto.py
  templates/index.html
  static/app.js
  static/style.css
tests/
```

## 8. Git e entrega

O enunciado exige no mínimo 40 commits pequenos, descritivos e distribuídos ao longo do desenvolvimento. Não crie commits artificiais nem altere datas para simular esse histórico. Faça commits reais à medida que implementar, testar e revisar cada parte. Depois publique o repositório como público e envie o link pelo AVA dentro do prazo.
