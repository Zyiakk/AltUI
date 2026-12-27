## Sobre o AltUI {#about}

O AltUI é uma alternativa às telas de guarda-roupa e aparência de The Killing Antidote: um único painel para tudo isso.

### Resumo
- As telas do próprio jogo continuam funcionando.
- Ele abre em qualquer lugar de um nível com B – sem idas ao guarda-roupa ou ao espelho.
- O painel abre na aba em que foi deixado. Abas que você não usa podem ser desligadas em Opções › Abas. Uma aba desligada não custa nada; o que você ajustou nela continua funcionando.

### O que ele tem
- Todos os itens do jogo e de todos os mods instalados, organizados em uma lista por slot, com busca, filtros, favoritos e ocultação.
- Cabelo, maquiagem, corpo, rosto, poses, armas e trajes e looks salvos.
- Ragdolls: cópias da Jodi, zumbis e pessoas para posicionar e posar.
- Velocidade de andar e correr da Jodi.
- Uma aba Inventário move itens entre a mochila da Jodi e a Hiper-Caixa de Armazenamento.
- Looks viram seguidores e NPCs que andam e lutam com ela.

## Instalação e atualizações {#install}

O AltUI.pak contém o mod inteiro e vai em TheKillingAntidote/Mods/.

### Instalação
Mais um arquivo o inicia:
- o Blueprint Loader (um pequeno mod separado): TKA_BlueprintLoader.pak em TheKillingAntidote/Content/Paks/~mods/, ou
- o hook próprio do AltUI: AltUI_Hook_P.pak na mesma pasta ~mods/.
- Qualquer um dos dois basta; os dois juntos também funcionam.
- Só com o AltUI.pak, o B não faz nada.

### Atualizações
- Uma atualização normalmente só substitui o AltUI.pak.
- O changelog avisa quando o hook também muda; um hook antigo não pode ficar em ~mods/.

### Aviso de versão do jogo
- Depois de uma atualização do jogo, ou com um mod que substitui tabelas do jogo, o AltUI pode encontrar um jogo para o qual não foi feito. Então ele mostra um aviso antes de fazer qualquer coisa.
- "Continuar mesmo assim (por minha conta)" fica lembrado para esta versão do jogo.
- "AltUI desligado por ora" pergunta de novo no próximo nível.

### Remover o AltUI
Exclua os arquivos que você copiou:
- TheKillingAntidote/Mods/AltUI.pak
- TheKillingAntidote/Content/Paks/~mods/AltUI_Hook_P.pak – se você usa o hook
- TheKillingAntidote/Content/Paks/~mods/TKA_BlueprintLoader.pak – só se nenhum outro mod precisar dele

O AltUI guarda seus próprios dados na pasta de saves do jogo, no Windows %LOCALAPPDATA%\TheKillingAntidote\Saved\SaveGames. Para remover tudo, exclua também estes de lá:
- AltUI.sav – ajustes e escolhas
- AltUI_Looks.sav – looks salvos
- AltUI_Faces.sav – rostos salvos
- AltUI_Names.sav – seus próprios nomes
- AltUI_Ragdolls.sav – cenas e poses de ragdoll
- AltUI_Followers.sav – seguidores e NPCs
- AltUI_Drawers.sav – gavetas de roupas
- AltUI_SlotOverrides.sav – peças movidas para outro slot
- AltUI_BodyPresets.sav – predefinições de corpo
- AltUI_ModPresets_<mod>.sav – predefinições dos ajustes de um mod (aba Mods), um arquivo por mod
- AltUI_Props.sav – objetos posicionados e cenas de objetos
- AltUI_ObjCache.sav – os objetos que a busca nos mods encontrou
- AltUI_ModScan.sav – de qual mod vem cada peça; é reescrito sozinho
- AltUI_Log.sav, BPLoader_Log.sav – só de builds de teste
- a pasta AltUI – fotos de looks, rostos, predefinições de aparência, de corpo e de mods, suas próprias imagens de fundo e de botões
- a pasta WeaponIcons – imagens das armas
- a pasta ObjectIcons – imagens dos objetos

Roupas, trajes, maquiagem e cabelo ficam nos arquivos de save do próprio jogo e permanecem.

## Controles {#controls}

Teclas e mouse no painel, em volta da Jodi e durante o jogo.

### Painel
- B abre e fecha o painel (outra tecla em Opções › Controles); Esc o fecha.
- Clique esquerdo seleciona, veste ou aplica; clique direito abre o menu de contexto de um bloco, de uma linha ou de uma aba.
- A roda do mouse rola a lista; a velocidade de rolagem é ajustada em Opções › Controles.
- Desfazer e refazer (cinco passos) ficam na barra de status embaixo.
- Segure 4 para o menu rápido (veja "Menu rápido").

### Câmera e Jodi
- Enquanto o painel está aberto, a Jodi não anda.
- Arraste no fundo para girar a câmera.
- Clique na Jodi e arraste para girá-la – ela volta quando o painel fecha.
- + e − mudam a distância da câmera em passos de 5 %, a roda do mouse sobre a Jodi em passos de 4 %.

### Durante o jogo
- Com o painel fechado, a roda do mouse aproxima ou afasta a câmera da Jodi.
- Com a entrada do menu rápido "Altura da câmera (roda)", ela move a câmera para cima ou para baixo em vez disso (clique esquerdo ou Esc encerra).
- Ao mirar, a vista do jogo é mantida. Distância e altura são mantidas.

### Botões redondos
Os botões redondos acima de + e −:
- Uma câmera livre: o mouse gira, W A S D e Q E movem, Shift é mais rápido, a roda ajusta a velocidade, Esc volta.
- O Modo Foto do jogo (Esc volta).
- O modo ragdoll (veja "Modo ragdoll").
- O mais alto (a lâmpada) é a luz da câmera: ela ilumina o que a câmera vê – ao lado do painel, na câmera livre e no Modo Foto.
- Um clique na lâmpada abre um pequeno menu: liga / desliga, a cor da luz (paleta) e um controle de brilho.
- A luz só clareia (sem pontos de brilho, sem feixe na névoa). Ela fica desligada durante o jogo e volta como você a deixou quando o painel abre de novo.
- O anel no topo do menu (com um visto quando ativo) mantém a luz ligada enquanto você joga com o painel fechado – a mesma luz, seguindo a câmera do jogo.

### Menu principal
- No menu principal, B abre um pequeno menu: as três cenas do menu e a cena de carregamento, a próxima câmera, e ocultar o menu e os textos do jogo (Esc os traz de volta).

## Roupas {#clothes}

Os slots ficam à esquerda, os itens do slot escolhido à direita.

### Vestir e encontrar
- Clique em um item para vesti-lo, clique em um item em uso para tirá-lo.
- Os grupos acima da lista filtram por mod ou grupo; "..." recolhe as linhas de grupos.
- Um campo de busca filtra os grupos; a busca acima da lista encontra itens por nome, mod ou grupo.
- A busca também encontra um mod pelo nome do pak dele, aqui e em todas as outras abas.
- Filtros: só obtidos, só favoritos, só vanilla, só em uso.
- As dicas mostram de qual mod vem um item.

### Menu de contexto
- Clique direito em um item: favorito, manter vestido, ocultar, cor pela paleta do jogo, resetar cor, colocar na mochila, marcar como possuído, renomear, só este grupo, ver conteúdo do mod, mostrar na aba.
- "Marcar como possuído" (só em peças e penteados que a Jodi ainda não tem) os coloca para sempre no guarda-roupa ou nos penteados do jogo, também no espelho; o jogo não pode desfazer isso.
- Dano: de 0 a 100 %, ao vivo numa peça em uso; em qualquer outra peça ele fica guardado até a peça ser vestida. Peças em uso sem texturas de dano não têm controle.

### Manter vestido
- Uma peça marcada que você mesmo vestiu continua no corpo quando você aplica um look ou um traje.
- O look então deixa de fora as peças do mesmo slot (ou de um slot que não combina com ele) e as cita no aviso.
- Uma peça que um look ou traje vestiu não fica na próxima troca, mesmo marcada – experimentar trajes nunca empilha peças.
- O bloco mostra "mantido". Desfazer restaura exatamente o estado anterior.

### Códigos de cor
- Abaixo da paleta de cores do jogo, um campo mostra a cor como #RRGGBB; digite um código e pressione Enter para aplicá-lo.
- "Lembrar" guarda a cor no AltUI, "Usar" a aplica em outra peça ou slot.

### Gavetas
Suas próprias coleções de roupas, numa barra acima da lista.
- "Padrão" mostra tudo; "+" cria uma nova gaveta ("Gaveta 1", "Gaveta 2" …).
- Uma gaveta mostra a mesma página – slots, grupos, busca, filtros, favoritos – só com as peças dela, e os slots contam só essas.
- Clique direito em um item › "Gaveta ›" abre a lista de gavetas ao lado do menu: uma marca indica que a peça está nela, um clique a coloca ou tira, "+ Nova gaveta" cria uma já com a peça.
- Uma peça pode estar em quantas gavetas quiser; dentro de uma gaveta o menu também tem "Tirar desta gaveta".
- Clique direito em uma gaveta: renomear (Enter mantém o nome, Esc cancela), mover para a esquerda / direita, excluir (pergunta antes – as peças ficam).
- A gaveta mostrada é mantida depois de reiniciar.

### Outro slot para uma peça
- Clique direito em uma peça › "Slot ›" a move para outro slot – por exemplo quando um mod classificou uma jaqueta como camisa. A peça passa a aparecer na lista daquele slot.
- "Também vestir neste slot" (por peça, desligado no início): a peça passa a ser vestida ali também e toma o lugar do que está naquele slot, não do que está no slot original. Sem a marca, ela só aparece na lista e é vestida como antes.
- "Slot original" a traz de volta; a dica cita o slot original.
- Vale para a Jodi, looks e seguidores. O guarda-roupa do espelho do jogo continua organizando pelo slot original.

## Trajes {#outfits}

Os trajes salvos do jogo, os mesmos que o guarda-roupa e o espelho usam.

### Salvar e vestir
- O bloco "+" salva o que a Jodi veste agora como um novo traje.
- Clique em um traje para vesti-lo.
- Um traje sem nome próprio aparece como "Traje" com sua posição na lista.
- O tamanho dos blocos e quantas peças um bloco mostra são ajustados em Opções › Blocos.

### Menu de contexto
- Clique direito: vestir, ver conteúdo, adicionar ao menu rápido ou remover dele, renomear, mover para a esquerda / direita / para o início / para o fim, excluir.
- "Atualizar com o que ela veste": o traje pega o que a Jodi veste agora, nas cores atuais; nome, posição, entrada no menu rápido e tecla própria ficam.

### Cores
- Um traje salvo aqui guarda todos os slots de cor das peças, como o AltUI as coloriu.
- O próprio jogo guarda uma cor por peça; um traje salvo no espelho só tem essa.

### Compartilhar
- Clique direito → "Exportar (compartilhar)…" o mostra como texto – Ctrl+A, Ctrl+C e envie.
- "Importar…" no canto inferior direito: cole com Ctrl+V; "Verificar" lista o que há nele e quais mods faltam (o que já está salvo aqui exatamente assim fica de fora).
- Depois importe tudo ou sem as peças faltando.
- Fotos não são compartilhadas – tire uma nova com "Atualizar".

## Looks {#looks}

Um look é tudo de uma vez: roupas com suas cores, penteado e cor do cabelo, maquiagem, olhos, pele, mutação, controles do corpo, mod de corpo e rosto.

### Salvar e aplicar
- O bloco "+" salva o look atual com uma foto de corpo inteiro: de frente, ou com a câmera livre – voe para onde quiser e clique para tirar a foto (Esc: a foto de frente em vez disso).
- Clique em um look para aplicá-lo.
- Opções › Geral, "Looks mantêm o dano das peças" (desligado por padrão): um look salvo ou atualizado com isso ligado também guarda o quanto cada peça em uso está danificada. Vestir um look assim aplica esse dano de novo - o jogo guarda o dano por peça, então a peça o tem fora do look também; Desfazer traz o dano anterior de volta. A dica dele diz "com dano". Um look salvo sem isso (ou antes de esta opção existir) veste as peças intactas.
- Opções › Geral, "Dano nas roupas persiste entre níveis" (desligado por padrão): o jogo começa um nível novo com roupas intactas; com isso ligado, o último dano das peças da Jodi volta ali, e a figura no menu principal e na cena de carregamento mostra o dano do que ela veste. Um save carregado mantém seu próprio dano.

### Ordenação
- "Ordem: …" no canto inferior direito da aba Looks (clique esquerdo ou direito) abre um menu com sete ordens: Personalizada, Nome A–Z, Nome Z–A, Mais novos primeiro, Mais antigos primeiro, Alterados recentemente, Alterados há mais tempo. A ativa é marcada com ">".
- Personalizada mantém a sua própria ordem – a que você obtém com "Mover". Mover só é oferecido em Personalizada; nas outras ordens a posição segue a ordenação.
- As datas são guardadas a partir desta versão. Looks salvos antes não têm data: contam como os mais antigos nas ordens por data e não mostram data na dica.
- Passe o mouse sobre um look para ver quando ele foi criado e alterado pela última vez ("Criado em … · Alterado em …"). Renomear não muda a data; "Atualizar" muda. Um look importado conta como novo.
- O menu rápido lista os looks na mesma ordem.

### Menu de contexto
- Clique direito: ver conteúdo, renomear, atualizar (foto de frente, com a câmera livre ou mantendo a foto), mover, excluir, adicionar ao menu rápido ou remover dele.
- "Ver conteúdo" lista os valores do corpo na ordem da página Corpo, com os títulos "Seios" e "Glúteos e quadril" acima de ângulo e balanço.
- Também: "Gerar como ragdoll", "Gerar como seguidor", "Gerar como NPC", "Gerar como inimigo" (veja "Ragdolls" e "Seguidores").

### Cópia limpa
- "Cópia limpa (sem partes faltando)" só aparece quando o look contém peças de um mod que não está mais instalado, ou linhas de maquiagem / olhos que nenhuma tabela tem.
- Ela cria um novo look logo depois dele sem essas entradas, com a mesma foto.
- O original fica como está; salvar um look de novo nunca as remove sozinho.

### Compartilhar
- Clique direito → "Exportar (compartilhar)…" o mostra como texto – Ctrl+A, Ctrl+C e envie.
- "Importar…" no canto inferior direito: cole com Ctrl+V; "Verificar" lista o que há nele e quais mods faltam (o que já está salvo aqui exatamente assim fica de fora).
- Depois importe tudo ou sem as peças faltando.
- Fotos não são compartilhadas – tire uma nova com "Atualizar".

## Mochila {#bag}

O que a Jodi veste e o que ela carrega.

### Itens avulsos
- Clique em um item em uso para tirá-lo, em um item carregado para vesti-lo.
- Clique direito: vestir ou tirar, reparar (precisa de um kit de costura), tirar da mochila, de volta para o guarda-roupa.
- O menu de contexto também tem o controle de dano (veja "Roupas").

### Mochila inteira
- "Arrumar a mochila" remove os itens que não estão em uso e que também estão no guarda-roupa.
- "Tudo para a mochila" tira todos os itens em uso e os coloca na mochila.

## Inventário {#inventory}

Os itens da Jodi e a Hiper-Caixa de Armazenamento, uma lista embaixo da outra.

### Listas
- Os grupos filtram pelas categorias do jogo (armas, munição, acessórios de armas, ferramentas …).
- O peso mostra o que a Jodi carrega, o que ela consegue carregar e o quanto está sobrecarregada.
- "..." acima de uma lista a recolhe, ↑↓ lhe dá a altura total (clique de novo: voltar).
- O tamanho dos blocos desta aba é ajustado em Opções › Blocos.
- Em mapas onde o jogo nunca salva a mochila (a Prática de Tiro, por exemplo) a aba avisa: guarde o que quiser na caixa.

### Mover itens
- Um clique coloca um item na caixa ou tira um dela.
- Clique direito: metade ou tudo, usar, inspecionar, descartar, Acesso Rápido 1 ou 2, remover as balas, "Acessórios…" (abre a arma na aba Armas).
- O menu de contexto de uma pilha termina com "Quantidade": um controle e um campo numérico, e abaixo uma entrada por destino com esse número ("Guardar 5 na caixa", "Pegar 5"). Enter no campo executa a primeira entrada.
- No catálogo o número conta unidades e o campo aceita mais do que o controle alcança. Armas e itens únicos não têm quantidade.
- "Equipar armas automaticamente" (Opções › Geral, ligado por padrão): uma arma vinda da caixa ou do catálogo vai para a mão da Jodi como no jogo; desligado, ela fica com o que está segurando.
- Tudo passa pelas funções do próprio jogo, então as regras do jogo continuam valendo – inclusive a sobrecarga.

### Descartar Tudo
- "Descartar Tudo" coloca um objeto no chão por pacote.
- A partir de 100 objetos, uma janela pergunta antes: "Cancelar", "Destruir em vez disso" (os itens somem, nada cai) ou "Descartar mesmo assim" – tantos objetos com física de uma vez podem travar o jogo. Esc cancela.

### Sempre equipar automaticamente
- "Sempre equipar automaticamente" (clique direito, também em itens do catálogo): depois de cada carregamento de nível, o AltUI coloca o item na mochila da Jodi, criado do zero, até a quantidade que o bloco tinha quando você o marcou (no mínimo um pacote). Ele nunca tira nada.
- Esses blocos mostram uma seta circular dourada e uma borda dourada. "Parar de equipar automaticamente" encerra isso.
- "Repor itens marcados também no modo história" (Opções › Geral, ligado por padrão): desligado, o AltUI não repõe nada nos níveis da história; as marcas ficam e o escritório e os desafios seguem como antes.
- Uma arma marcada volta como estava quando você a marcou (a carregada ou a da caixa, do catálogo sem acessórios), com o carregador cheio; uma peça avulsa na mochila fica.
- Se a Jodi a carrega com outros acessórios ao carregar um nível, eles são restaurados e as peças retiradas vão para a mochila.
- Para uma nova montagem, pare de equipar automaticamente e marque de novo.

### Todos os itens
- "Todos os itens" vem desligado (Opções › Geral): todos os itens do jogo como uma terceira lista com busca própria.
- Um clique coloca um pacote na mochila; clique direito: cinco, ou para a caixa.
- "Colecionáveis" também contém a Mão Invisível do jogo: enquanto ela está na mochila, traz para a Jodi os itens próximos, um depois do outro, mais rápido com mais mãos (um a cada 2,5 s, a partir de seis um a cada 0,1 s).
- "Colecionáveis" na mochila mostra quantas a Jodi tem.

## Penteados {#hair}

Todos os penteados do jogo e dos mods.

### Escolher
- Clique em um penteado para usá-lo.
- Os favoritos ficam no topo, acima de todos os penteados.
- A caixa de busca acima dos blocos encontra penteados pelo nome mostrado, identificador, nome do mod e arquivo pak; × a limpa.

### Cor do cabelo
- "Cor do cabelo..." abre a paleta do jogo.
- "Cores naturais de cabelo" mostra 14 cores prontas.

### Menu de contexto
- Clique direito: adicionar aos / remover dos favoritos, resetar cor do cabelo, marcar como possuído, renomear, ver conteúdo do mod.
- Em um penteado de mod também: "Renomear mod…".

## Poses {#poses}

Todas as animações de ação que o jogo e seus mods de pose conhecem – a lista por trás do app de "ritmo" do celular.

### Tocar
- Clique em uma pose para tocá-la; clique de novo ou pressione "Parar pose" para parar.
- "Repetir poses: sim" na barra de status reinicia uma pose que termina sozinha, até a Jodi se mover, a tecla de usar ou "Parar pose" a encerrar, ou outra pose ser escolhida. Muitos mods de pose repetem suas poses de qualquer jeito.
- Um alto-falante no canto de um bloco marca uma pose com som.

### Ordenar e encontrar
- As poses são organizadas por postura (em pé, sentada, deitada) e por capítulo.
- Os grupos filtram por mod, a busca encontra títulos.
- "Medir todas" toca uma vez cada pose que ainda não tem postura e a classifica; mostra o nome da pose sendo medida. Fica no botão de menu (três traços) no canto inferior direito da barra de status.

### Menu de contexto
- Clique direito: favorito, ocultar, marcar como em pé / sentada / deitada / em movimento, renomear, adicionar ao menu rápido.
- "Usar como pose parada": a pose começa depois de 1,5 s parada e termina quando a Jodi anda, saca uma arma ou se agacha. "Não usar mais como pose parada" a desliga.
- "Silenciar som" (só para uma pose com som): a pose toca sem o som, seja como for iniciada; o alto-falante no bloco fica riscado. O jogo abaixa a música do nível quando uma pose assim começa – uma pose silenciada deixa silêncio, não a música do nível.

### Playlists
- A barra lateral lista suas playlists em "Playlists"; "+ Nova" cria uma. Um clique mostra as poses dela na sua ordem.
- Clique direito numa pose › "Playlist ›" a coloca numa playlist ou a tira (uma marca indica as playlists em que ela está); "+ Nova playlist" cria uma com a pose. Uma pose pode estar em várias playlists.
- Numa playlist, o menu da pose também tem "Tirar desta playlist", "Antes" e "Depois".
- Clique direito numa playlist: renomear, mover para cima / para baixo, excluir (pergunta antes; as poses ficam).
- "Tocar playlist" toca as poses uma depois da outra, em ciclo, também com o painel fechado. "Trocar após" define quanto tempo cada pose fica (10–600 s). Uma pose que termina sozinha antes dá lugar à próxima na hora – com "Repetir poses: sim" ela se repete até o tempo acabar.
- Um clique num bloco de uma playlist toca a playlist a partir daquela pose; enquanto ela toca, um clique em outro de seus blocos salta para lá. A playlist termina com "Parar playlist", "Parar pose" ou quando a Jodi anda.
- Poses de um mod que não está instalado ficam na playlist e são puladas.

### Poses personalizadas
- Uma pose que você deu a uma cópia da Jodi na aba Ragdolls pode ser tocada na própria Jodi: na linha aberta da cópia, digite um nome (sem nome ela se chama "Pose", "Pose 2" …) e clique em "usar na Jodi", ou clique direito num grupo de pose salva › "Usar na Jodi". A pose é copiada; a partir daí ela existe por conta própria na barra lateral da aba Poses, em Postura › Personalizadas (e em Tudo).
- Clique no bloco dela: a Jodi entra suavemente na pose e fica nela, com dedos, pálpebras e olhar. Uma arma é guardada, a lanterna se apaga. Cabelo, roupas e os controles do corpo continuam funcionando.
- A pose termina com a tecla de usar, a tecla de pular, a tecla da arma, a tecla da lanterna, "Parar pose", um segundo clique no bloco ou outra pose.
- Clique direito: favorito, ocultar, renomear, excluir, "Exportar (compartilhar)…". "Importar…" na barra de status lê uma pose compartilhada.
- As poses personalizadas animadas (de mods de poses ou importadas como texto) rodam em ciclo, no tempo do jogo: câmera lenta e parada do tempo as freiam. Seus blocos têm uma pequena marca de imagem em movimento e a dica diz "animada". Algumas trazem adereços que aparecem na mão de Jodi e somem com a pose.
- Algumas poses animadas trazem um parceiro: um zumbi que faz a sua própria parte da gravação ao lado de Jodi, no mesmo ritmo que ela, e some quando a pose termina. Ele não é um inimigo: não ataca, não pode ser atingido e não conta na aba Inimigos. Clique direito no bloco: "Parceiro: ligado" / "Parceiro: desligado". Se o parceiro não puder ser colocado, a pose roda sem ele.
- Grave as suas: botão de menu (três traços) no canto inferior direito da barra de status › "Iniciar gravação" grava o que a Jodi faz pelo tempo definido ali ("Duração da gravação", 1–60 s; também com o painel fechado) e salva como pose personalizada animada "Rec 1", "Rec 2"… "Iniciar gravação com zumbi" leva como parceiro o zumbi vivo mais próximo a menos de 3 m. "Parar gravação" termina antes e guarda o que foi gravado. As três também estão no menu rápido.
- Poses personalizadas precisam de um corpo convertido para o AltUI; em outro corpo, os blocos delas ficam apagados.

## Armas {#weapons}

Uma entrada por arma à esquerda, armas brancas incluídas. Para cada arma, o modelo, a skin e o som do tiro são escolhidos separadamente. A escolha é guardada e aplicada de novo quando a arma é pega ou tirada da caixa de armazenamento.

### Modelos e skins
- Em cima: os modelos – os do próprio jogo e todos os mods de modelo de arma instalados.
- Embaixo: as skins – as pinturas de armas do jogo (sem precisar de spray) e todos os mods de skin instalados.
- Se um mod de modelo traz versões próprias das pinturas de armas do jogo (feitas para o seu modelo), elas aparecem como skins extras ao lado das do jogo enquanto esse modelo está escolhido.
- Os blocos de modelo mostram cada modelo com a skin escolhida.
- A pintura própria de um modelo só funciona no próprio modelo – em qualquer outro a arma fica como está, e o bloco dela também.
- O bloco de um mod de skin fica apagado quando a skin não faz nada no modelo escolhido; isso fica conhecido depois que a arma esteve na mão da Jodi com aquele modelo.
- Uma pintura aplicada com spray no jogo é mantida: ela vira a skin escolhida.

### Som
- O som de tiro próprio da arma ("Original") e todo som de tiro instalado feito para ela.
- Um clique escolhe o som e o toca; todas as outras armas mantêm o seu.
- Um silenciador montado com som próprio continua tendo prioridade.

### Filtros e menu de contexto
- Os grupos em cima filtram as três seções de uma vez.
- Clique direito em um bloco: favorito, ocultar, só este mod.
- Clique direito em um modelo de mod: forçar skins nele, deixar o carregador, a mira, o silenciador ou a empunhadura de fora, mostrar a imagem do próprio mod.
- Clique direito em um modelo, skin ou som de mod: "Renomear mod…".

### Imagens
- "Tirar as fotos de novo" na barra de status renderiza de novo todos os blocos da arma.
- "Mostrar imagens dos itens" na barra de status coloca a imagem própria do item ou do mod em cada bloco, em vez da renderizada.

### Acessórios
- Uma linha por slot que a arma aceita (mira, cano, empunhadura, carregador), "Nenhum" primeiro.
- As peças vêm da mochila, ou da caixa de armazenamento e são levadas para a mochila.
- Acessórios só vão em armas que a Jodi carrega; a arma mantém o modelo, a skin e o som escolhidos aqui.

### Mods de armas
- Mods de armas e de som de tiro precisam ser convertidos com o weaponpak.pyz primeiro; veja o guia WEAPON_MODS na página do mod.

## Aparência {#look}

Pele, todos os tipos de maquiagem, olhos e as predefinições de aparência do jogo.

### Maquiagem e olhos
- Clique em uma entrada para aplicá-la.
- Clique direito na maquiagem: tonalidade com a paleta do jogo, resetar a tonalidade.
- Olhos: cor da íris e dos cílios no menu de contexto.

### Pele oleosa
- "Pele oleosa" acima das peles deixa a pele dela brilhante, como a pele molhada no jogo (a pele molhada do próprio jogo é 50 %).
- Marcado = seu valor, também contra a história; desmarcado = o jogo decide de novo.
- Só na Jodi. Looks e predefinições de aparência guardam o ajuste; os mais antigos trazem "o jogo decide".

### Mutação
O visual mutado da Jodi da história, em partes.
- Cor da pele e brilho como controles (marcado = ligado), veias e olhos como interruptores; "Resetar" desliga tudo.
- A maquiagem continua visível na pele descolorida; sua própria cor de íris tinge o olho mutado.
- "Look da história" aplica o visual da cutscene: o material de pele da própria história, todas as linhas no máximo; depois você pode desfazer linhas avulsas. Maquiagem e cicatrizes não ficam visíveis com ele.
- Enquanto a própria história faz a Jodi mutar, vale o visual da história.

### Predefinições
- O bloco "+" salva a aparência atual com uma foto.
- Clique direito: aplicar, ver conteúdo, renomear, atualizar, mover, excluir, menu rápido.

### Compartilhar
- Clique direito numa predefinição → "Exportar (compartilhar)…", "Importar…" no canto inferior direito – como nos looks.
- Sem peças faltando, um penteado, pele ou linha de maquiagem faltando é deixado de fora.
- Um texto pode misturar looks, trajes, rostos e todo tipo de predefinição; toda página com "Importar…" aceita tudo isso.

## Corpo {#body}

Os controles de seios e cintura do jogo, e mais em mods de corpo convertidos.

### Corpos
- Os grupos alternam entre o corpo do jogo e cada mod de corpo convertido.
- Mods que substituem o corpo precisam ser convertidos com o bodypak.pyz primeiro; veja o guia BODY_MODS na página do mod.

### Controles
- Controles de seios e cintura do jogo.
- Corpos convertidos também ganham controles de escala de ossos: escala, tamanho da cabeça, comprimento do pescoço, espessura do pescoço, busto, cintura, glúteos e quadril, coxas, panturrilhas, braços, mãos, pés.
- Eles são guardados por corpo; "Resetar forma" os restaura.
- O controle de mamilos só funciona enquanto o peito está descoberto.

### Balanço
- Seios e glúteos e quadril: o balanço (0 % = só animação) ajusta a física do jogo e funciona em qualquer corpo.
- Um sutiã ainda amortece como no jogo.
- Ângulo (só em corpos convertidos): o ângulo aparece mais quanto menos balanço houver (nada em 100 %).

### Quadril e pernas
- Largura do quadril e abertura das pernas só existem em corpos convertidos.
- A abertura das pernas move a perna inteira para o lado, em cm por lado.
- A largura do quadril também afasta as pernas (em 1,3× cerca de -2 cm as traz de volta), mas custa um pouco de largura do quadril.

### Cabeça e pescoço
- Tamanho da cabeça, comprimento do pescoço e espessura do pescoço têm um título próprio «Cabeça e pescoço», logo abaixo de Escala.
- Existem só em corpos convertidos.
- A cabeça mantém o tamanho quando o pescoço fica mais longo ou mais grosso.
- 1,0 é neutro.

### Predefinições
- Acima dos controles, "+" salva todos os controles da página – os do corpo e os de seios e cintura do jogo – com uma foto como predefinição do grupo de corpo selecionado.
- Metade de cima do "+": foto de frente; metade de baixo: câmera livre.
- Cada grupo de corpo mostra só as próprias predefinições. "..." recolhe as predefinições.
- Um clique carrega uma; clique direito: aplicar, renomear, atualizar, mover, excluir, menu rápido.
- Pelo menu rápido, uma predefinição troca primeiro para o seu corpo.

### Compartilhar
- Clique direito numa predefinição → "Exportar (compartilhar)…", "Importar…" no canto inferior direito – como nos looks.
- Uma predefinição vai para o seu corpo, mesmo quando esse corpo não está aqui; ela aparece assim que o corpo for convertido.

## Rosto {#face}

A expressão facial da Jodi.

### Expressões
- Controles para as expressões do jogo (relaxada, concentrada, sorriso, dor, susto, cansada, sofrimento), olhar e formatos de boca.
- As expressões são mescladas (juntas no máximo 100 %) ou somadas.
- Uma entrada marcada mantém seu valor, também em poses; uma desmarcada fica por conta da animação do jogo.
- "Fixar todas" e "Todas para o jogo" alternam todas as entradas de uma vez.

### Olhos fechados
- "Olhos fechados" (em Olhar) fecha os olhos, de abertos a totalmente fechados; o piscar do próprio jogo continua como antes.
- Só em corpos convertidos, como os controles do corpo. Em qualquer outro corpo essas linhas ficam em cinza; a dica explica por quê.
- "Olho esquerdo fechado" e "Olho direito fechado" fecham um olho (esquerdo / direito da Jodi), por exemplo para uma piscadela.
- Cada olho fecha tanto quanto o maior valor entre sua linha e "Olhos fechados".

### Formato do rosto
- 40 controles em 9 áreas: olhos, sobrancelhas, testa, nariz, bochechas, lábios, queixo, mandíbula, orelhas. Cada um vai de −125 a +125; 0 deixa o rosto como está.
- "Resetar esta área" e "Resetar formato do rosto" voltam para 0; "Todas para o jogo" não mexe no formato do rosto.
- Só em corpos convertidos para o AltUI com esta versão. No corpo padrão as linhas ficam em cinza; num corpo convertido antes, a dica pede para convertê-lo de novo.
- O formato do rosto fica salvo em looks, rostos salvos e texto compartilhado, e funciona também nos seguidores.

### Rostos salvos
- O bloco "+" salva o rosto atual com uma foto.
- Clique direito: aplicar, ver conteúdo, renomear, atualizar, mover, excluir.
- Compartilhar: clique direito num rosto → "Exportar (compartilhar)…", "Importar…" no canto inferior direito – como nos looks.

## Reações {#reactions}

Como a Jodi reage ao que acontece ao redor dela: as entradas à esquerda, as configurações da escolhida à direita. A primeira entrada é "Olhar", de BenenG47.

### Olhar
- "Jodi olha para a câmera" liga; vem desligado.
- Quando a câmera está na frente dela, ela percebe e olha para ela com os olhos, a cabeça, o pescoço e um pouco a parte de cima das costas; as pálpebras acompanham os olhos. De vez em quando desvia o olhar, pisca e sorri quando percebe você e inclina a cabeça depois de um tempo.
- Só em corpos convertidos para o AltUI; converta um corpo de novo para ter os ângulos exatos dos olhos dele. Em qualquer outro corpo as linhas ficam em cinza; a dica explica por quê.
- Outros mods podem fazê-la olhar para um ponto deles (MOD_UI.md).

### Quando ela olha
- Um interruptor por situação: "Jogando (câmera virada de frente para ela)", "Enquanto anda ou corre", "Enquanto anda no Scoot", "Enquanto voa" (desligado por padrão), "Câmeras do AltUI (painel, câmera livre, câmera do modo ragdoll)", "Modo Foto", "Durante as poses", "Câmera de close (agarrões)".
- Abaixo, as configurações principais: "Ângulo de percepção (°)", "Distância máxima (cm)", "Força de acompanhamento (%)", "De vez em quando desvia o olhar", "Intensidade do sorriso (%)", "Inclinação da cabeça (°)", "Tímida (0) ou ousada (100)".

### Avançado
- Os ajustes finos ficam em seis seções, recolhidas no início: "Avançado: situações", "Avançado: olhos", "Avançado: cabeça", "Avançado: pálpebras", "Avançado: vivacidade", "Avançado: reações".
- Se, num corpo com as pálpebras já meio fechadas, os olhos parecem quase fechados quando ela olha para baixo, diminua "Pálpebras seguem os olhos para baixo (fração do fechamento)" em "Avançado: pálpebras".
- "Voltar aos valores padrão", lá embaixo, restaura todos os valores da página; o interruptor principal fica como está.

### Predefinições e busca
- Como na aba de mods: predefinições acima dos campos e, no topo, uma caixa de busca que acha configurações em todas as seções.
- A aba pode ser movida e ocultada como qualquer outra.

## Mods {#mods}

Ajustes de outros mods que se registram no AltUI: as entradas deles à esquerda, e à direita os interruptores, controles, números, opções, cores, campos de texto, teclas e botões do escolhido. Esta aba só aparece quando um mod assim está instalado.

### Abas e seções
- Um mod pode dividir sua página em abas: elas parecem as abas do topo e ficam acima dos campos dele.
- O que vem antes da primeira aba fica visível em todas as abas.
- Os campos de uma aba e de cada seção ficam numa superfície clara própria, para você ver o que pertence junto.
- Um título com uma seta recolhe os campos abaixo dele com um clique.
- O AltUI lembra a aba escolhida de cada página e quais seções estão recolhidas.
- Um mod pode fixar o topo da sua página: esses campos, e com eles as abas, ficam no lugar enquanto o resto rola.
- Um mod pode dar à sua página uma caixa de busca no topo: digite parte do nome de um ajuste e a página mostra os ajustes correspondentes de todas as abas. × ou um clique numa aba encerra a busca.

### Predefinições
- Acima dos campos: predefinições da página. O bloco "+" salva os ajustes atuais com uma foto (de frente ou com a câmera livre); um clique aplica uma predefinição.
- As predefinições sempre guardam a página inteira, seja qual for a aba mostrada.
- Clique direito: aplicar, ver conteúdo, renomear, atualizar, mover, excluir, menu rápido.
- "Ver conteúdo" lista os valores, cada um com uma caixa de marcação: só os valores marcados são aplicados, os desmarcados ficam guardados.
- As abas e os títulos da página também ficam acima dos seus valores ali, para que campos com o mesmo nome fiquem separados.
- Guardadas por mod em AltUI_ModPresets_<mod>.sav.
- "..." na barra acima dos blocos recolhe a área de predefinições de todas as páginas de mods e a abre de novo.

### Predefinições que um mod traz
- Elas vêm primeiro.
- Podem ser aplicadas, renomeadas, ganhar uma foto própria ("Nova foto") e ter seus valores marcados ou desmarcados – não alteradas nem excluídas.
- Podem ser ocultadas (clique direito "Ocultar"); "Mostrar predefinições ocultas" na barra acima dos blocos traz de volta as desta página.

### Compartilhar
- Clique direito numa predefinição própria → "Exportar (compartilhar)…", "Importar…" no canto inferior direito – como nos looks.
- As predefinições que vêm com o mod chegam com o próprio mod.
- Uma predefinição importada vai para a página do seu mod, mesmo quando o mod não está instalado; ela aparece assim que ele estiver.

## Opções {#options}

As categorias ficam à esquerda. O que cada uma contém:

### Geral
- Idioma e quanto da tela fica livre para a Jodi.
- A roupa íntima pode ser tirada; como itens que você não obteve são mostrados.
- O interruptor do Códex para a enciclopédia.
- O catálogo "Todos os itens" e "Equipar armas automaticamente" para a aba Inventário.
- "Sem avisos" oculta todos os avisos embaixo, os do AltUI e os do próprio jogo.
- "Roupas seguem a forma do corpo" (desligado por padrão, só corpos convertidos): tecido que balança, como saias e casacos, fica mais perto de seios, quadril, glúteos, coxas e cintura aumentados pelos controles em vez de afundar no corpo; ele balança menos quanto maior a forma.

### Blocos
- Tamanho dos blocos, tamanhos próprios para blocos de traje, look e ragdoll.
- Peças por bloco de traje, sem limite em listas longas.
- Detalhes das dicas.
- O tamanho dos blocos da aba Inventário.

### Grupos
- Juntar grupos ou mods com o mesmo nome.
- Comprimento dos nomes de grupo, altura da área de grupos, busca de grupos.
- "Mostrar gavetas" (ligado por padrão): desligado oculta a barra de gavetas da aba Roupas, e a lista mostra tudo. As gavetas ficam e ainda podem ser preenchidas com clique direito › "Gaveta ›".
- "Mostrar grupos" (ligado por padrão): desligado oculta os grupos, a busca de grupos e "..." em Roupas, Looks e Gerenciar e limpa um filtro de grupo que estava ativo. A busca acima da lista ainda encontra peças por grupo e mod.

### Câmera
- Campo de visão, distância, altura, câmera segue o slot escolhido.
- Dois interruptores para a câmera livre (também no modo ragdoll): sem colisão – ela atravessa paredes e a Jodi – e qualquer distância da Jodi.

### Controles
- Tecla do painel, velocidade de rolagem, altura da câmera com o botão direito do mouse.
- Quanto a roda do mouse levanta um ragdoll por clique.

### Movimento
Velocidade própria de andar e correr da Jodi (50 a 200 %); agachar e pular ficam como estão. "Resetar (padrão)" restaura as velocidades de andar, correr e da câmera lenta.

- "Pular no escritório" (desligado por padrão) deixa a Jodi pular e escalar no escritório dela, onde o jogo bloqueia as duas coisas; o menu do Esc então também pausa ali, como nos níveis.
- "Câmera lenta ligada" liga a câmera lenta, "Velocidade da câmera lenta" (5 a 90 %, padrão 25 %) define o quão lenta ela fica. A entrada do menu rápido "Câmera lenta liga / desliga" faz o mesmo que o interruptor.

Pés no chão (desligado por padrão, só em corpos convertidos):
- "Pés seguem o chão": os pés pisam em degraus e rampas enquanto a Jodi está parada.
- "Joelhos e mãos seguem o chão": joelhos e mãos se apoiam no chão em poses no chão.
- Dica: deixe o primeiro ligado e ligue o segundo para poses. Foot IK por BenenG47.

Estilos de ficar parada e de andar:
- "Parada" escolhe a pose parada da Jodi: as animações de ficar em pé do jogo (olhando em volta, olhando as unhas, olhando a perna, cautelosa, ferida, posando) e as de mods de pose parada instalados (IdleAltUI_…).
- Mods de andar / correr (WalkAltUI_…) adicionam grupos a "Estilo de andar" e "Estilo de correr"; essas linhas só aparecem quando há o que escolher.
- Um mod de andar tem prioridade sobre um mod de correr ou de pose parada escolhido ao mesmo tempo: esse lado fica normal e avisa embaixo da sua linha.

### Voar
- Visual de voo: o corpo todo dela voa (ligado por padrão). Desligado: voo como antes.
- Toque duplo de Espaço inicia e para o voo (desligado por padrão: Espaço também pula, e um pulo duplo rápido a faria decolar).
- O mouse a conduz (ligado por padrão): o mouse gira e inclina o voo. Desligado: olhar livremente ao redor dela.
- Soltura, de sério a espaguete (0 a 100, 75 por padrão): quão soltos ondulam braços e pernas.
- Inclinação (0 a 150 %, 150 por padrão): 0 a mantém ereta, 100 é a inclinação normal.
- Cabelo flutua, Roupas flutuam (ligados por padrão).
- Cada mudança vale na hora, também durante o voo. Créditos: BenenG47.

### Mapa
- O minimapa: três marcações o ocultam na câmera livre, no Modo Foto e no modo ragdoll (todas ligadas por padrão). "Ocultar / mostrar a interface do jogo" também oculta o minimapa.

### Tema
- Todas as cores do painel e sua opacidade.
- Uma imagem de fundo (preenchimento, alinhamento, matiz, sépia, inverter, opacidade própria) e uma imagem para blocos e abas.
- Esquemas de cores salvos com um nome; um tema salvo também guarda as imagens e seus ajustes. Resetar fica na barra de status.
- Suas próprias imagens: Background_1 … Background_30 e Button_1 … Button_30 (.png, .jpg ou .jpeg) na pasta que a página indica.
- "Mostrar prévias" mostra as próprias imagens nos seus botões. Clique direito na prévia de uma imagem própria: "Refazer prévia".

### Conflitos de slot
- Libere os pares de slots do jogo (por exemplo sutiã e camisa) para que os dois possam ser usados.
- "Várias peças em um slot": um slot ligado mantém suas peças quando outra é vestida (por exemplo meias 3/4 sobre meia-calça), para a Jodi, seguidores e looks.

### Abas
- Texto, ícones ou os dois na barra de abas; desligar abas.
- Clique com o botão direito em uma aba na barra para movê-la; "Ordem das abas" restaura a ordem padrão.
- "Tentar caber em uma linha": os rótulos ficam menores e depois mais curtos, para que a barra caiba em uma linha quando possível.

## Gerenciar {#manage}

Nomes de exibição, os mods em uso e compartilhar muitas coisas de uma vez.

### Nomes
Seus próprios nomes de exibição para mods, grupos, roupas, penteados, peles, maquiagem, poses e predefinições de aparência.
- Os nomes são usados em todo o painel e encontrados pela busca; o identificador original continua pesquisável e aparece na dica.
- Grupos e uma busca filtram a lista; "só mods" oculta as entradas do próprio jogo; ↺ volta ao nome padrão.
- Mods de armas são listados com os outros mods.
- Com o altui_names.pyz os nomes podem ser exportados para um arquivo de texto e importados de novo.
- "Ler mods de novo" (ao lado da busca) lê outra vez qual peça vem de qual mod. O AltUI guarda isso entre inícios do jogo e nota sozinho mods alterados; o link é para o caso de ele não notar.

### Uso
"Uso" mostra quais mods estão em uso agora.
- Por mod: as peças em uso e onde estão (Jodi agora, trajes, looks, predefinições, favoritos, seguidores, cenas de ragdoll, pose parada, armas, cenas e posições de objetos, gavetas de roupas).
- Cenas de objetos e posições de objetos salvas também contam como uso (modelos de mods).
- Peças que estão só no guarda-roupa não contam como em uso.
- Mods não usados são listados abaixo em cinza, assim como mods cujo uso o AltUI não consegue detectar (mapas, mods de script). "Ver conteúdo" abre qualquer um deles.
- Cada mod é um bloco com o nome mostrado e o arquivo pak; os lugares de uma peça são resumidos por tipo (ex.: "Trajes 4–6, 8").
- A lista é montada quando você abre "Uso"; em outros lugares o número à esquerda é o da última vez (nenhum antes da primeira vez).

### Compartilhar
"Compartilhar" coloca todos os looks, trajes, rostos, predefinições de aparência, predefinições de corpo e predefinições próprias de mods numa só página.
- Agrupados por tipo ("todos" / "nenhum" por tipo), com o corpo ou o mod ao lado.
- Marque-os, depois "Exportar (n)…" no canto inferior direito entrega todos os marcados como um único texto; "Importar…" ao lado lê um texto assim.
- As marcações só valem enquanto a página está aberta.
- Predefinições de mods que não estão instalados agora não são listadas.
- Poses personalizadas (Poses › Personalizadas) também são listadas.
- Scripts: um texto que começa com "altui script 1" é um pequeno script – um comando por linha – que o AltUI executa uma vez. Cole-o em "Importar…" como uma exportação: "Verificar" mostra o que ele mudaria, quais mods faltam e quais linhas têm erro; depois "Executar tudo" ou "Sem peças faltando".
- clothSlotMove <piece> <slot> [worn] move uma peça de roupa para outro slot (com "worn" ela também é vestida ali), clothSlotReset <piece> a traz de volta – o que "Slot ›" faz no menu de uma peça, para muitas peças de uma vez.
- "Atribuições de slot" no fim desta página lista as peças que você moveu, por mod. "Exportar como script…" as entrega como um script assim para compartilhar – a sua arrumação de um pacote de roupas, por exemplo –, "Script reverso…" o script que a desfaz. Nada marcado significa tudo.
- Todos os comandos: SCRIPTS.md na página do AltUI no GitHub.

## Ragdolls {#ragdolls}

Figuras com física para posicionar no nível e posar: cópias da Jodi, zumbis e pessoas.

### Gerar
- "+ Gerar uma cópia da Jodi" coloca uma cópia na frente dela, em pé e congelada na pose atual, com tudo o que ela veste.
- Um look vira uma figura com "Gerar como ragdoll" no menu de contexto dele.
- "Zumbis e pessoas": um bloco com imagem por tipo de zumbi, mais a enfermeira e um sobrevivente. Um clique o gera; os links abaixo de um bloco geram suas variantes.
- O mercenário também é um tipo de figura; ele mantém o fuzil nas mãos.

### Linhas das figuras
- Toda figura tem uma linha: ativa (física, ela cai e pode ser arremessada) ou congelada (mantém a pose), "articulações ›", travar tudo, soltar tudo, remover.
- No canto inferior direito da barra de status: "Remover tudo" (remove todas as figuras) e "Esferas das articulações: sim/não".

### Articulações
- "articulações ›" abre as 17 articulações da figura, cada uma com dois interruptores: travada/livre e móvel/fixa.
- Uma articulação travada fica rígida enquanto a figura está ativa; uma móvel pode ser posicionada na figura congelada.
- As esferas das articulações mostram onde dá para pegar: cinza, vermelho = travada, verde = móvel, azul = presa.
- As escondidas brilham pálidas através do corpo; um clique numa esfera pega exatamente aquela articulação.
- Elas só aparecem nesta aba e no modo ragdoll.

### Poses e cenas
- Poses (na linha aberta): um nome e "salvar pose" guardam como as partes do corpo estão posicionadas e quais articulações estão travadas ou móveis.
- "usar na Jodi" ao lado (só cópias da Jodi) coloca a pose da figura em Poses › Personalizadas, para tocá-la na própria Jodi; um grupo de pose salva tem "Usar na Jodi" no menu do clique direito.
- Uma pose carrega em toda figura do mesmo tipo, em todo nível – clique carrega, botão direito: carregar / excluir. A figura congela e fica de pé no chão.
- Cenas: "Salvar cena como" guarda todas as figuras do nível com look, lugar, pose e articulações; o mesmo nome no mesmo nível substitui.
- Só as cenas do nível atual são mostradas. Um clique carrega uma cena e substitui as figuras que estão lá; botão direito: carregar / excluir.

### Atacável
- "Tornar atacável" (cópias da Jodi, de NPCs e de mercenários): zumbis atacam o ragdoll como a uma figura; o cabeçalho dele então mostra "· atacável".
- Cada golpe empurra a parte do corpo mais próxima do zumbi; um ragdoll congelado volta para a pose cerca de um segundo depois do último golpe.
- Ragdolls não morrem. O estado é salvo com a cena.

### Mouse sobre uma figura
Ao lado do painel e no modo ragdoll:
- Arrastar com o esquerdo uma figura congelada a move pelo chão; a roda do mouse a levanta ou abaixa enquanto você arrasta.
- Arrastar com o esquerdo uma figura ativa pega a parte do corpo sob o mouse; solte e ela cai. A roda do mouse levanta ou abaixa o ponto seguro enquanto isso.
- Um clique direito durante o arrasto prende a parte onde ela está; o resto da figura fica pendurado nela. Pegue-a de novo e ela fica livre. "soltar todos" na linha da figura solta todas.
- Arrastar com o direito gira a figura em torno do quadril.

### Posar com o mouse
- Shift + clique esquerdo trava ou solta a articulação clicada.
- Shift + clique direito numa figura congelada torna a articulação móvel.
- Arrastar com o esquerdo uma parte do corpo abaixo de uma articulação móvel então move só essa parte; ela fica onde você soltar – é assim que se posa uma figura.
- Arrastar com o direito uma parte do corpo abaixo de uma articulação móvel de uma figura congelada gira esse membro em torno da articulação: o ponto que você pegou segue o mouse, mão e dedos giram junto.
- A roda do mouse torce o membro em torno do próprio eixo enquanto isso.
- Anéis de rotação: o membro de uma figura congelada que você tocou por último tem três anéis coloridos na articulação. Arrastar com o esquerdo um anel gira o membro só em torno do eixo daquele anel; nenhuma articulação precisa ficar móvel para isso; os anéis no quadril giram a figura inteira. "Anéis de rotação: sim/não" fica no canto inferior direito da barra de status.
- O giro fica na pose e é salvo com poses e cenas; os limites das articulações só valem quando a figura fica ativa.

### Dedos e olhos
Figuras congeladas com o corpo da Jodi:
- De perto (a menos de cerca de 1 m) aparecem pequenas esferas nas articulações dos dedos e nas pálpebras.
- Arraste com o direito uma esfera de dedo para girar aquela articulação, a roda do mouse a torce; arrastar com o esquerdo dobra o dedo inteiro (puxe a ponta em direção ao nó do dedo).
- Arraste com o esquerdo uma esfera de pálpebra para direcionar os dois olhos; a roda abre e fecha as pálpebras enquanto isso (com Shift ao pegar: só aquela pálpebra).
- Numa figura aberta, "Mão esquerda" e "Mão direita" aplicam poses de mão prontas (aberta, relaxada, punho, joinha, paz, apontar, segurar, pose base).
- "Olhos: resetar" abre as pálpebras e olha para a frente.
- Poses e cenas salvam dedos, pálpebras e olhar.

### Menu rápido
Sem o painel, o menu rápido ativa ou congela figuras:
- "Ragdoll: ativar / congelar o que está à vista" pega a figura no meio da tela.
- "Ragdolls: ativos / congelados" alterna todas elas.

## Modo ragdoll {#ragmode}

Move e posa as figuras sem o painel, com a câmera livre pelo ambiente.

### Iniciar e encerrar
- Inicie-o com o terceiro botão redondo acima de + e − ou pelo menu rápido.
- Esc ou B encerra o modo.

### Câmera
- W A S D e Q E movem a câmera, Shift é mais rápido; Shift + roda do mouse ajusta a velocidade.
- Arraste no vazio para girar a câmera.
- Segure o botão do meio do mouse para girar a câmera sem que as bordas da tela a parem; o ponteiro volta para onde estava.

### Figuras
- O ponteiro do mouse continua visível; sobre uma figura tudo funciona como ao lado do painel (veja "Ragdolls").

## Inimigos {#enemies}

Zumbis vivos e hostis de todos os tipos.

### Gerar
- Um bloco gera o seu tipo, os links abaixo dele as suas variantes.
- Eles aparecem na direção da câmera, na distância que você definir, tantos quanto diz "Quantidade", espalhados em volta desse ponto.

### Comportamento
- *Caçar* – eles vêm atrás da Jodi na hora.
- *Espreitar* – eles esperam até ver ou ouvir alguém (seguidores também).
- *Passivo* – eles ficam parados e nada os acorda.
- Uma mudança vale para todos os inimigos que o AltUI gerou.

### Remover
- *Remover todos* / *Remover o mais próximo* os tiram (sem saque, sem EXP).
- *Matar todos* os faz morrer como no jogo – os corpos ficam até *Remover todos*.

### Vistas Gerar e Vivos
- Duas vistas: "Gerar" (em cima) e "Vivos (n)".
- "Vivos: n" conta os inimigos vivos que o AltUI gerou; os zumbis do próprio jogo nunca são tocados.
- "Vivos (n)": uma linha por inimigo – figuras geradas a partir de um look (com tudo o que a aba Seguidores oferece) e, abaixo delas, todo zumbi que o AltUI gerou, com tipo, distância e comportamento.
- Links por zumbi: caça, espreita, passivo, remover, matar.

### Bom saber
- O jogo salva inimigos vivos junto com o progresso: depois de carregar, eles são zumbis do jogo. Remova ou mate-os antes de salvar.
- Num desafio, inimigos vivos impedem a vitória (o jogo conta todo zumbi vivo). Cutscenes os removem.
- Onde não há caminhos (o escritório da Jodi, o Nível 3, a Prática de Tiro) eles só andam em linha reta até um alvo que conseguem ver.

### Menu rápido
- "Gerar: <tipo>" por tipo e variante (com a quantidade, distância e comportamento atuais).
- "Inimigos: remover todos / matar todos / passivos / ativos".
- Os dois na aba Ações, também em teclas próprias.

## Navegação {#navigation}

Voar, e as camas do nível atual para se teleportar.

### Voar / Pousar
- Voar: a Jodi voa. Mova-se como de costume, Espaço sobe, Ctrl desce, Shift é três vezes mais rápido; o controle ajusta a velocidade. Paredes a param.
- Pousar a deixa cair até o chão – uma queda alta machuca como no jogo.
- Também no menu rápido, então pode ter uma tecla própria (Ações › Teclas próprias).
- Visual de voo (Opções › Voar, ligado por padrão): o corpo todo dela voa – ela se inclina no voo, inclina nas curvas, mergulha de cabeça, braços e pernas ondulam atrás, cabelo e roupas flutuam, e ela pousa com peso. O comportamento é o "Jodi's Flight" de BenenG47. Braços e pernas se movem em corpos convertidos para o AltUI; em outros corpos ela ainda se inclina, fica suspensa na sua pose de voo e o cabelo e as roupas flutuam.
- Clique direito em "Voar / Pousar": ligar ou desligar o visual de voo, "O mouse a conduz", o toque duplo de Espaço e "Cabelo e roupas flutuam" (o menu mostra o estado), pôr ou tirar a entrada do menu rápido, ou "Mais opções..." (abre Opções › Voar).
- Entrada do menu rápido "O mouse a conduz (voando)", para poder ter uma tecla própria.

### Camas e teleporte
- Lista as camas do nível atual onde a Jodi pode salvar, a mais próxima primeiro, com o nome do cômodo e a distância.
- Teleportar coloca a Jodi ao lado daquela cama, virada para ela; salve como de costume usando a cama.
- Seguidores que a seguem vão junto, os que esperam ficam.
- Um teleporte pula tudo no caminho: etapas da história que o jogo inicia quando a Jodi passa por uma área não acontecem no caminho, só quando ela entrar nelas depois.
- O escritório da Jodi, o Nível 3 e a Prática de Tiro não têm camas assim.

## Objetos {#objects}

Coloque no mundo modelos do jogo, armas e modelos de mods (ex.: objetos de mods de pose), mova-os e salve-os como cena.

### Catálogo
- À esquerda, CATÁLOGO: Tudo, ★ Favoritos, as pastas do jogo, "Do nível: …", Armas e Mods (+ abre os mods individuais).
- À direita uma busca e os modelos como blocos, por nome; "Mostrar mais" carrega outros. Imagens só com "Carregar" marcado (desligado no início): então o AltUI as tira sozinho e as guarda; desmarcado, nenhuma imagem é carregada nem tirada.
- Clicar num bloco coloca o modelo no chão na frente da Jodi, fixo. Clique direito: favorito, "Gerar com física".

### Modelos de mods
- O AltUI encontra modelos de mods buscando nos mods uma vez, pasta por pasta (o contador aparece no topo), e guarda o resultado; depois disso só mods novos são buscados.
- "Buscar mods de novo" recomeça.
- Alguns mods colocam modelos em pastas com nome diferente do pak; "Buscar em todas as pastas de mods" encontra esses (o jogo pausa por cerca de meio minuto).

### Objeto selecionado
- Embaixo, o bloco "Selecionado": imagem, nome, fixo ou com física, desmarcar, física ligada/desligada, para o chão, copiar, remover.
- Campos para posição, giro (guinada, arfagem, rolagem) e tamanho – Enter aplica.
- O objeto selecionado tem uma borda amarela.
- Luz: «Luz» no bloco «Selecionado» abre as linhas de luz do objeto: «Luz acesa», «Pontual» ou «Spot» (o spot ilumina para baixo e gira com o objeto), «Cor», «Brilho», «Alcance» e «Cone» (controle deslizante ou número digitado), «Deslocamento» (a luz começa no alto do modelo, onde fica a lâmpada de um abajur; «Redefinir deslocamento» a traz de volta) e «Sombras» (o próprio objeto então não projeta nenhuma, para que a cúpula não esconda a própria luz). Cópias, cenas e posições mantêm a luz.

### No mundo
- MUNDO › No mundo: uma linha por objeto com selecionar (no selecionado: desmarcar), física ligada/desligada, copiar, remover.
- "Posições" abre um bloco: um nome e "Salvar posição" guardam lugar, giro, tamanho e física.
- A posição aparece para todo objeto do mesmo modelo no mesmo nível – um clique o coloca lá, botão direito: aplicar / excluir.

### Cenas
- MUNDO › Cenas: um nome e "Salvar cena" guardam todos os objetos do nível; o mesmo nome no mesmo nível substitui.
- Só as cenas do nível atual são mostradas. Um clique carrega uma cena e substitui os objetos que estão lá; botão direito: carregar / excluir.
- Um modelo faltando (mod não instalado) é pulado e informado.
- Os objetos vão embora com o nível; uma cena os traz de volta.

### Mouse sobre um objeto
Ao lado do painel e no modo ragdoll:
- Um clique o seleciona.
- Arrastar com o esquerdo desliza um objeto fixo na altura dele; um objeto com física é agarrado, e soltá-lo o arremessa.
- Arrastar com o direito o gira em torno do eixo vertical, Shift + arrastar com o direito o gira livremente. Um objeto com física fica parado enquanto isso e cai de novo depois.
- Anéis de rotação: o objeto que você tocou por último tem três anéis coloridos; arrastar com o esquerdo um anel o gira só em torno daquele eixo. "Anéis de rotação: sim/não" fica no canto inferior direito da barra de status.
- A roda do mouse durante o arrasto o levanta ou abaixa (também quando seguro com física); Ctrl + roda muda o tamanho.

## Seguidores {#followers}

Looks como pessoas no jogo: um seguidor anda com a Jodi, luta e recebe ordens; um NPC fica onde está e se defende.

### Gerar
- Na aba Looks, clique direito num look: "Gerar como seguidor", "Gerar como NPC" ou "Gerar como inimigo". A figura aparece na frente da Jodi usando aquele look.
- Toda figura usa a maquiagem do seu look e tem uma das vozes de NPC do jogo.
- Uma figura feita com o AltUI antes da 2.2.0 mostra a maquiagem da Jodi até "Trocar look…" lhe dar a sua própria.

### Inimigos a partir de looks
- Um inimigo caça a Jodi com uma pistola (munição infinita) e a fere. Seus seguidores lutam contra ele.
- A linha dele fica na página Inimigos em "Vivos", com tudo o que a aba Seguidores oferece (só no nível dele) – exclua-o lá, ou transforme-o em seguidor.

### Jason
- "+ Jason" (canto inferior direito da aba) adiciona o Jason da história como seguidor, com a Glock dele. Ele recebe ordens, vai junto e é salvo.
- Ele só luta com a própria Glock: uma Glock que você der a ele vira dele, outras armas ele não aceita.
- Ele não tem look, roupas nem maquiagem; quando cai, não pode ser curado – "Reviver" o traz de volta.

### A lista
- A aba "Seguidores" lista todas as figuras com seu status (segue, espera, NPC, inativo, caído) e grupos.
- Seguidores aparecem acima dos NPCs, com uma linha entre os dois grupos. Os grupos acima das linhas mostram todos, só seguidores ou só NPCs (mantido depois de reiniciar).
- "..." recolhe e expande os blocos da figura (roupas e mochila); fica recolhido por figura, também depois de reiniciar.
- Clique numa linha para selecionar a figura.

### Botões
- "Siga-me", "Espere aqui", "Trazer aqui", → NPC / → Seguidor.
- "Ativo" desligado tira uma figura do mundo, com tudo o que ela carrega; ligado de novo, ela volta na frente da Jodi.
- ∞ com um coração, "Invulnerável": a figura não pode morrer, a saúde dela enche de novo depois de cada golpe. Ela ainda mostra reações aos golpes e as roupas ainda sofrem dano.
- ∞ com cartuchos, "Munição infinita": a figura continua recarregando as armas sem precisar de munição na bolsa. Armas com carregador não mexem na munição dela; a espingarda e o lança-granadas gastam primeiro o que ela carrega.

### Menu da engrenagem
- A engrenagem: atacável / inatacável, renomear, trocar look, reviver, remover.
- "Atacável": zumbis só miram figuras atacáveis, sejam invulneráveis ou não. Depois de "Tornar inatacável", zumbis e mercenários não escolhem a figura como alvo; ela ainda sofre dano (sem ferimentos é "Invulnerável"). O interruptor é salvo; figuras novas são atacáveis.
- "Trocar look" muda para a aba Looks: clique no look que a figura deve usar.
- Uma figura que não é invulnerável pode cair. Ela fica na lista e "Reviver" a traz de volta com o que carregava. Figuras nunca viram zumbis.
- "Remover" pergunta antes; os itens e armas da figura vão para a caixa de armazenamento, as roupas para a mochila da Jodi.

### Itens
- A mochila (à esquerda) e a caixa de armazenamento (à direita) ficam no topo: um clique dá um item à figura selecionada, uma arma com sua pintura e acessórios.
- Um clique num dos blocos da própria figura o devolve para a mochila; clique direito: tudo, ou para a caixa.
- "..." acima de uma lista a recolhe.
- O menu de contexto de uma pilha – da Jodi ou da figura – tem a linha de quantidade como na aba Inventário: "Dar 5", "5 de volta para a mochila", para a caixa.

### Roupas
- As roupas são peças reais da figura, como nos NPCs do jogo: sofrem dano, podem rasgar e aparecem no próprio inventário de NPC do jogo, onde você também pode trocá-las.
- Abaixo de uma figura, as peças dela são blocos (um selo marca as danificadas): um clique tira uma para a mochila da Jodi.
- Clique direito: reparar com um kit de costura da mochila da Jodi, ou reparar tudo.
- Na coluna da mochila, "Roupas" lista as peças da Jodi: um clique dá uma à figura selecionada, que a veste (o dano e as cores dela vão junto).
- Menu da engrenagem "Restaurar traje (sem kit de costura)": a figura volta a usar exatamente o traje do seu look, cada peça como nova, de graça – peças perdidas (rasgadas, tiradas) voltam, outras peças saem para a bolsa dela (seguidores, NPCs e inimigos).
- "Restaurar todos os trajes" no canto inferior direito da aba Seguidores faz isso para todas as figuras daquela aba.

### Saves e níveis
- O AltUI guarda as figuras num save próprio (AltUI_Followers.sav); o save do jogo nunca as contém.
- Seguidores que seguem vão junto para todo nível e depois de carregar.
- Seguidores que esperam e NPCs ficam no seu nível, no seu lugar.

### Menu rápido
- "Seguidor: siga-me / espere aqui" dá a ordem ao seguidor à vista, "Todos os seguidores: seguir / esperar" a todos eles.
- "Todos os seguidores: venham até mim" traz todo seguidor ativo para os lugares na frente da Jodi – também um que espera em outro nível.

### Figura em uma pose
- O grupo do menu rápido "Figura: poses favoritas" contém cada uma das suas poses favoritas como "Figura: <pose>".
- O item coloca a figura de seguidor ou NPC à vista naquela pose (não o Jason).
- Ela então não anda nem luta, mantém a pose mesmo depois de golpes e não se vira.
- Se ela for atacável, zumbis a atacam, e uma figura que não é invulnerável pode morrer – um jeito de montar cenas.
- "Figura: parar pose" a faz levantar; ela então segue ou espera como antes. Uma troca de nível encerra a pose.

## Códex {#kodex}

Três páginas:

- Enciclopédia: as entradas do arquivo no computador do escritório da Jodi, com imagem e texto. Só as que o jogo desbloqueou são mostradas – ou todas, com o interruptor em Opções › Geral.
- Senhas: as fechaduras com código do nível atual, a mais próxima primeiro, com a distância e se estão trancadas. Cada código fica oculto até você clicar nele.
- Manual do AltUI: este texto.

## TV {#tv}

A TV do nível atual, a partir do painel.

### Quando aparece
- Só aparece quando o nível atual tem uma TV (o escritório da Jodi), ou sempre, com o interruptor em Opções › Geral.
- Com várias TVs, ela controla a mais próxima da Jodi.

### Tocar
- Ligar / Desligar funcionam como a tecla E na TV.
- A TV lê a lista de vídeos na primeira vez que é ligada – até lá a aba pede para você ligá-la uma vez.
- "Tocar" ao lado de um vídeo o toca; o que está tocando fica destacado.
- Um vídeo iniciado antes continua de onde parou, como na própria TV.

### Playlists
- À esquerda: "Todos os vídeos" e suas playlists de vídeo; "+ Nova" cria uma. Um clique mostra os vídeos dela na sua ordem.
- Clique direito num vídeo › "Playlist ›" o coloca numa playlist ou o tira; numa playlist o menu também tem "Tirar desta playlist", "Antes" e "Depois". Clique direito numa playlist: renomear, mover para cima / para baixo, excluir.
- "Tocar" num vídeo de uma playlist faz a TV percorrer essa playlist sozinha: no fim de um vídeo, e com a tecla E, ela passa para o próximo vídeo da playlist. "Tocar" em "Todos os vídeos" lhe dá todos os vídeos de novo. "Tocar" sempre começa o vídeo do início; desligar e ligar a TV continua de onde estava.
- A linha de estado cita a playlist. Depois que o nível é carregado de novo, a TV percorre todos os vídeos.

### Pular, repetir, volume
- "-60 s", "-20 s", "+20 s" e "+60 s" voltam e avançam no vídeo que está tocando.
- "Repetir faixa: sim" toca o vídeo atual de novo e de novo em vez de passar para o próximo.
- O controle de volume ajusta o som da TV. 100 % é o volume do próprio jogo, ele vai até 200 %. Ele é mantido, e também vale quando você usa a TV com a tecla E.

### Vídeos próprios
- Coloque arquivos .mp4 na pasta do jogo TheKillingAntidote/Videos/TV/.
- Eles aparecem depois que o nível é carregado de novo.

## Menu rápido {#quick}

Segure 4 (outra tecla em Ações) e uma roda se abre em volta do mouse. Solte sobre um item para executá-lo; solte no meio para não fazer nada.

### Itens
- Trajes, looks, rostos, predefinições de aparência, poses, abas e ajustes de outros mods.
- Ações: câmera livre, Modo Foto, modo ragdoll, uma cópia da Jodi como ragdoll, alternar todos os ragdolls entre ativo e congelado, ativar / congelar o que está à vista, remover todos os ragdolls, velocidade própria liga / desliga.
- "Câmera lenta liga / desliga".
- "Parar o tempo / continuar": tudo fica parado; o painel e as câmeras continuam funcionando, também a câmera do Modo Foto do jogo.
- "Ocultar / mostrar a Jodi" (com roupas, cabelo e arma; ela volta no próximo nível).
- "Ocultar / mostrar a interface do jogo" desliga e liga o HUD do jogo, como o Modo Foto dele faz.
- "Limpar a Jodi" tira o sangue da Jodi, "Secar a Jodi" seca a pele e o cabelo dela. Os mesmos dois são links no canto inferior esquerdo da aba Aparência.
- "+1 Mão Invisível" coloca uma Mão Invisível na mochila (veja Inventário › Todos os itens).
- As ordens para seguidores (veja "Seguidores").

### Altura da câmera
- "Altura da câmera (roda)": duas setas aparecem no meio da tela, e a roda do mouse agora move a câmera para cima ou para baixo em vez de aproximá-la ou afastá-la.
- Um clique esquerdo ou Esc encerra. A altura é mantida.

### A aba Ações
- Adicione itens em Ações, ou com um clique direito num bloco, numa aba ou na entrada de um mod ("Adicionar ao menu rápido").
- À esquerda: "Na roda" (tecla, opacidade, ordem com ↑ ↓ ✕), "Teclas próprias", depois "Tudo" e cada grupo que tem itens – trajes, looks, rostos, predefinições, poses, abas, entradas de mods – e uma linha por mod com ações.
- À direita: os itens daquele grupo com uma caixa de marcação (na roda ou não) e uma busca acima deles. Cada grupo guarda sua posição de rolagem.
- A ordem na roda é a ordem da lista em Ações › Na roda.

### Teclas próprias
- Em Ações, clique direito num item em "Disponíveis" e pressione uma tecla – o item então é executado com essa tecla, com o painel fechado, também na câmera livre e no Modo Foto do jogo.
- Clique na tecla de uma linha para trocar por outra, ✕ a remove.
- A tecla do painel, a tecla do menu rápido e uma tecla já atribuída são recusadas; uma tecla que o próprio jogo usa aciona as duas coisas.

## Para autores de mods {#modding}

Como outros mods funcionam com o AltUI.

### Mods de roupa, corpo e arma
- Mods de roupa não precisam de nada especial: o AltUI lê as tabelas do jogo e organiza cada item por slot.
- Mods que substituem corpo e arma podem ser convertidos com o bodypak.pyz e o weaponpak.pyz para que vários possam ficar instalados lado a lado.
- Eles também podem ser feitos para o AltUI direto no Unreal Editor.

### Mods de pose parada
- Um pak que substitui a animação parada da Jodi pode ser convertido com o idlepak.pyz: python3 idlepak.pyz <mod>.pak.
- O novo IdleAltUI_….pak vai em Mods/ e aparece em Opções › Movimento › "Parada"; a animação parada do próprio jogo continua.
- O AltUI precisa estar instalado: o conversor monta o novo pak em parte a partir do AltUI.pak e o procura nas pastas usuais da Steam. Se ele estiver em outro lugar, informe o caminho com --altui <caminho do AltUI.pak>.

### Mods de andar e correr
- Um pak que substitui a animação de andar ou correr da Jodi pode ser convertido com o walkpak.pyz: python3 walkpak.pyz <mod>.pak.
- O novo WalkAltUI_….pak vai em Mods/ e aparece em Opções › Movimento › "Estilo de andar" (e "Estilo de correr" se trouxer uma corrida); o andar do próprio jogo continua.
- O walkpak recusa uma animação sem as curvas de movimento do jogo (MoveData_Speed, Rotation Speed) e diz qual está faltando.
- Como o idlepak, ele precisa do AltUI.pak (--altui <caminho> se não estiver nas pastas usuais da Steam).

### Ajustes na aba Mods
- Mods podem mostrar seus ajustes na aba Mods através de duas tabelas de dados e uma interface; o MOD_UI.md no repositório do código-fonte descreve como.
