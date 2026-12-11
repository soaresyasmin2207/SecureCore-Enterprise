const $=id=>document.getElementById(id);let sim=null,idx=0,timer=null,ultimoId=null,zoom=1;
async function api(url,opts={}){const r=await fetch(url,opts);const d=await r.json().catch(()=>({erro:'Resposta inválida do servidor.'}));if(!r.ok)throw Error(d.erro||'Falha na solicitação.');return d}
function payload(){return {texto:$('texto').value,modo:$('modo').value,filial:$('filial').value}}
function msg(e=''){$('erro').textContent=e}
$('texto').addEventListener('input',()=>$('contador').textContent=$('texto').value.length+'/100');
$('colar').onclick=async()=>{try{$('texto').value=await navigator.clipboard.readText();$('texto').dispatchEvent(new Event('input'))}catch(e){msg('Não foi possível acessar a área de transferência.')}};
$('selecionar').onclick=()=>$('texto').select();$('limpar').onclick=()=>{$('texto').value='';$('texto').dispatchEvent(new Event('input'));msg('')};
$('arquivo').onchange=async e=>{const f=e.target.files[0];if(!f)return;const fd=new FormData();fd.append('arquivo',f);try{const d=await api('/api/importar',{method:'POST',body:fd});$('texto').value=d.texto;$('texto').dispatchEvent(new Event('input'));msg('Arquivo carregado.')}catch(x){msg(x.message)}};
function renderPasso(){if(!sim)return;const n=sim.passos.length;$('passo').textContent=`Passo ${idx} de ${n}`;$('faixa').innerHTML=sim.passos.map((passo,i)=>{const c=passo.caractere;return `<span class="char ${i<idx?'done':''} ${i===idx?'current':''}">${c===' '?'␣':esc(c)}</span>`}).join('');const p=sim.passos[idx-1];$('matematica').innerHTML=p?`Caractere: <b>${esc(p.caractere)}</b> · código: ${p.codigo}<br>K_pre = ${p.K_pre}<br>K_pos = ${p.K_pos}<br>shift = (${p.K_pre} + ${p.K_pos}) mod 256 = <b>${p.shift}</b><br>Código resultante = ${p.codigo_resultante} · caractere: ${esc(p.caractere_resultante)}<br>Rotações nesta inserção: ${p.rotacoes.length?p.rotacoes.join(', '):'nenhuma'}`:'Selecione Próximo para iniciar a simulação.';drawTree(p?.avl_parcial||sim.arvore,p?.K_pre);}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function drawTree(nodes,current){if(!nodes||!nodes.length){$('arvore').textContent='Árvore vazia.';return}const inorder=nodes.map(n=>n.chave).sort((a,b)=>a-b);const pos=new Map(inorder.map((k,i)=>[k,i]));const w=Math.max(500,nodes.length*65)*zoom,h=Math.max(240,(Math.max(...nodes.map(n=>n.nivel))+1)*85)*zoom;let svg=`<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">`;for(const n of nodes){if(n.pai!==null){const p=nodes.find(x=>x.chave===n.pai);if(p)svg+=`<line class="edge" x1="${(pos.get(p.chave)+.5)*w/nodes.length}" y1="${45+p.nivel*75}" x2="${(pos.get(n.chave)+.5)*w/nodes.length}" y2="${45+n.nivel*75}"/>`}}for(const n of nodes){const x=(pos.get(n.chave)+.5)*w/nodes.length,y=45+n.nivel*75,cl=n.chave===nodes[0].chave?'root':(n.chave===current?'current':'');svg+=`<g class="node ${cl}" transform="translate(${x},${y})"><circle r="21"/><text y="4">${n.chave}</text></g>`}svg+='</svg>';$('arvore').innerHTML=svg;$('percursos').innerHTML=`Pré-ordem: ${sim.pre_ordem.join(', ')}<br>Em-ordem: ${sim.em_ordem.join(', ')}<br>Pós-ordem: ${sim.pos_ordem.join(', ')}`}
$('simular').onclick=async()=>{stop();msg('');try{sim=await api('/api/simular',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload())});idx=0;$('resultado').value=sim.resultado;ultimoId=sim.registro.id;renderPasso();await refreshAll()}catch(e){msg(e.message)}};
$('instantaneo').onclick=async()=>{stop();msg('');try{const d=await api('/api/processar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload())});$('resultado').value=d.resultado;ultimoId=d.registro.id;sim=null;$('passo').textContent='Execução instantânea';$('faixa').innerHTML='';$('matematica').textContent='Mensagem processada sem animação.';$('arvore').textContent='Use a simulação para visualizar a AVL.';await refreshAll()}catch(e){msg(e.message)}};
$('proximo').onclick=()=>{if(sim&&idx<sim.passos.length){idx++;renderPasso()}};$('anterior').onclick=()=>{if(sim&&idx>0){idx--;renderPasso()}};$('reiniciar').onclick=()=>{stop();idx=0;renderPasso()};function stop(){if(timer)clearInterval(timer);timer=null;$('auto').textContent='Execução automática'}$('auto').onclick=()=>{if(timer){stop();return}if(!sim)return;$('auto').textContent='Pausar';timer=setInterval(()=>{if(idx<sim.passos.length){idx++;renderPasso()}else stop()},700)};
$('mais').onclick=()=>{zoom=Math.min(zoom*1.2,2.5);if(sim)drawTree(sim.arvore,sim.passos[idx-1]?.K_pre)};$('menos').onclick=()=>{zoom=Math.max(zoom/1.2,.5);if(sim)drawTree(sim.arvore,sim.passos[idx-1]?.K_pre)};$('centralizar').onclick=()=>{zoom=1;if(sim)drawTree(sim.arvore,sim.passos[idx-1]?.K_pre)};
$('copiar').onclick=async()=>{try{await navigator.clipboard.writeText($('resultado').value);msg('Resultado copiado.')}catch(e){msg('Não foi possível copiar.')}};
async function download(fmt){if(!ultimoId){msg('Processe uma mensagem primeiro.');return}location.href=`/api/historico/${ultimoId}/exportar?formato=${fmt}`}$('baixarTxt').onclick=()=>download('txt');$('baixarBat').onclick=()=>download('bat');$('whats').onclick=()=>{const t=encodeURIComponent(`SecureCore — ${$('modo').value} — ${new Date().toLocaleString()}\n${$('resultado').value}`);window.open('https://wa.me/?text='+t,'_blank')};$('email').onclick=()=>{location.href='mailto:?subject=Resultado%20SecureCore&body='+encodeURIComponent(`${$('modo').value} — ${new Date().toLocaleString()}\n${$('resultado').value}`)};
$('enfileirar').onclick=async()=>{try{await api('/api/fila',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...payload(),prioridade:Number($('prioridade').value)})});msg('Mensagem adicionada à fila.');await refreshQueue()}catch(e){msg(e.message)}};$('processarFila').onclick=()=>processQueue(false);$('processarTodos').onclick=()=>processQueue(true);async function processQueue(all){try{const d=await api('/api/fila/processar'+(all?'?todos=1':''),{method:'POST'});msg(`${d.processados.length} mensagem(ns) processada(s).`);await refreshAll()}catch(e){msg(e.message)}};
$('cadastrar').onclick=async()=>{try{await api('/api/filiais',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({codigo:$('codigo').value,nome:$('nome').value,seed:Number($('seed').value)})});$('codigo').value=$('nome').value=$('seed').value='';await refreshFiliais();msg('Filial salva.')}catch(e){msg(e.message)}};
$('filtrar').onclick=refreshHistory;
async function refreshQueue(){const d=await api('/api/fila');$('fila').innerHTML=d.vetor.length?`<table><tr><th>Prioridade</th><th>Ordem</th><th>Mensagem</th></tr>${d.vetor.map(x=>`<tr><td>${x.prioridade}</td><td>${x.ordem}</td><td>${esc(x.mensagem.texto)}</td></tr>`).join('')}</table>`:'Fila vazia.'}
async function refreshFiliais(){const d=await api('/api/filiais');$('filiais').innerHTML=`<table><tr><th>Posição</th><th>Estado</th><th>Código</th><th>Nome / seed</th><th>Ação</th></tr>${d.map(x=>`<tr><td>${x.posicao}</td><td>${x.estado}</td><td>${esc(x.codigo||'—')}</td><td>${x.valor?esc(x.valor.nome)+' / '+x.valor.seed:'—'}</td><td>${x.estado==='ocupada'&&x.codigo!=='MATRIZ'?`<button class="secondary remover-filial" data-codigo="${esc(x.codigo)}">Remover</button>`:'—'}</td></tr>`).join('')}</table>`;$('filial').innerHTML=d.filter(x=>x.estado==='ocupada').map(x=>`<option value="${esc(x.codigo)}">${esc(x.codigo)} — ${esc(x.valor.nome)} (seed ${x.valor.seed})</option>`).join('');document.querySelectorAll('.remover-filial').forEach(b=>b.onclick=async()=>{try{await api('/api/filiais/'+encodeURIComponent(b.dataset.codigo),{method:'DELETE'});await refreshFiliais();msg('Filial removida.')}catch(e){msg(e.message)}})}
async function refreshHistory(){
const q=new URLSearchParams();
if($('de').value)q.set('de',$('de').value);
if($('ate').value)q.set('ate',$('ate').value);

try{
    const d=await api('/api/historico?'+q);

    $('historico').innerHTML=d.length?
    `<table>
        <tr>
            <th>ID</th>
            <th>Operação</th>
            <th>Filial</th>
            <th>Data/hora</th>
            <th>Resultado</th>
        </tr>
        ${d.map(x=>`
            <tr>
                <td>${x.id}</td>
                <td>${esc(x.registro.modo)}</td>
                <td>${esc(x.registro.filial)}</td>
                <td>${esc(x.registro.data_hora)}</td>
                <td>${esc(x.registro.resultado)}</td>
            </tr>
        `).join('')}
    </table>`:
    'Nenhum registro.';
}catch(e){
    msg(e.message);
}

}
async function refreshAll(){await Promise.all([refreshQueue(),refreshFiliais(),refreshHistory()])}refreshAll().catch(e=>msg(e.message));

// Arraste a área da árvore com o mouse ou toque para navegar pelo desenho.
(()=>{const area=$('arvore');let ativo=false,x=0,y=0,left=0,top=0;area.addEventListener('pointerdown',e=>{if(!e.target.closest('svg'))return;ativo=true;x=e.clientX;y=e.clientY;left=area.scrollLeft;top=area.scrollTop;area.setPointerCapture(e.pointerId);area.style.cursor='grabbing'});area.addEventListener('pointermove',e=>{if(!ativo)return;area.scrollLeft=left-(e.clientX-x);area.scrollTop=top-(e.clientY-y)});const fim=()=>{ativo=false;area.style.cursor='grab'};area.addEventListener('pointerup',fim);area.addEventListener('pointercancel',fim);area.style.cursor='grab'})();
