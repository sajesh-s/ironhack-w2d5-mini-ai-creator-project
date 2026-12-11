# Plano de execução: do artigo ao podcast

Este roteiro implementa o MVP definido em [project-plan.md](project-plan.md) em quatro horas. A entrega inclui o roteiro Markdown e a narração em MP3. Aqui, “transcrever para áudio” significa sintetizar fala (TTS) a partir do roteiro.

## Estrutura a criar

```text
ironhack-w2d5-mini-ai-creator-project/
├── README.md
├── app.py
├── podcast_creator.ipynb
├── requirements.txt
├── .env.example
├── .gitignore
├── data/
│   └── source_article.json       # local; adicionar ao .gitignore por padrão
└── output/
    ├── podcast-script.md         # roteiro gerado a ser submetido
    └── podcast.mp3               # áudio narrado a ser submetido
```

Mantenha o fluxo concentrado em `app.py` para caber no prazo. Use o notebook para inspecionar a execução e documentar evidências, sem duplicar toda a lógica da aplicação.

## Etapa 1 — Preparar o ambiente e validar o acesso (35 minutos)

### 1. Criar o ambiente Conda e instalar FFmpeg (10 min)

1. Abra a pasta do projeto no VS Code e abra o terminal integrado.
2. Crie e ative um ambiente Python:

   ```bash
   conda create -n article-podcast python=3.12 -y
   conda activate article-podcast
   ```

3. Selecione esse ambiente como interpretador Python do VS Code.
4. Crie `requirements.txt` com `requests`, `trafilatura`, `openai`, `python-dotenv`, `jupyter`, `ipykernel` e `pydub`.
5. Instale as dependências no ambiente ativo:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Instale `ffmpeg` pelo Conda Forge no ambiente (`conda install -c conda-forge ffmpeg -y`) e confirme com `ffmpeg -version`; o `pydub` precisa dele para combinar os trechos.
7. Crie `podcast_creator.ipynb` e escolha o kernel `article-podcast`.

### 2. Configurar variáveis e conferir credenciais (10 min)

1. Crie `.env.example` com `NEWS_API_KEY=your_news_api_key`, `OPENAI_API_KEY=your_openai_api_key`, `OPENAI_MODEL=gpt-4o` e `OPENAI_TTS_MODEL=gpt-4o-mini-tts`.
2. Crie `.env` local com as credenciais reais. Não coloque chaves em células do notebook, arquivos Python, saídas do terminal ou commits.
3. Adicione `.env`, `data/source_article.json`, caches do Python e checkpoints do Jupyter ao `.gitignore`.
4. Carregue as variáveis com `python-dotenv` e verifique apenas se estão presentes; não imprima seus valores.
5. Confirme no painel da conta OpenAI que a chave tem acesso ao modelo `gpt-4o` para texto e ao serviço/modelo de voz escolhido. Mantenha ambos os identificadores no ambiente para evitar nomes fixos no código.
6. A documentação atual marca GPT-4o como descontinuado e anuncia o desligamento de `gpt-4o-mini-tts` em 6 de janeiro de 2027. Confirme que ambos ainda estão disponíveis na conta no dia da execução; se a API de voz já tiver sido desligada, use o caminho de migração descrito na documentação de áudio e registre a mudança no README.

### 3. Confirmar acesso às APIs (15 min)

1. Faça uma chamada pequena ao endpoint `/v2/everything`, passando `NEWS_API_KEY` no cabeçalho `X-Api-Key`.
2. Pesquise `"artificial intelligence" OR "generative AI"`, defina `language=en`, ordene por publicação recente e limite a resposta a 10 resultados.
3. Verifique o status HTTP e o campo `status` da resposta; apresente a mensagem da API sem expor a chave.
4. Lembre que o plano Developer tem atraso de 24 horas, cobre até um mês e retorna metadados/trechos. Use a NewsAPI para descobrir a matéria; obtenha o texto na página do publisher.
5. Faça uma chamada curta de texto com `gpt-4o` e uma chamada TTS curta com `gpt-4o-mini-tts`; confirme que consegue salvar uma resposta de áudio. Não imprima a chave.

**Resultado desta etapa:** ambiente selecionável no VS Code, FFmpeg disponível e acesso de texto e voz confirmado. Se o serviço de voz solicitado estiver indisponível, documente o bloqueio ou a migração necessária; não declare o MP3 como concluído sem gerar e validar o arquivo.

## Etapa 2 — Buscar, extrair e salvar uma fonte (40 minutos)

### 4. Implementar descoberta do artigo (15 min)

1. Em `app.py`, crie uma função que consulte a NewsAPI e retorne os campos título, publisher, URL, data de publicação e trecho.
2. Não aceite URL livre digitada pelo usuário. Selecione uma URL retornada pela NewsAPI, aceite apenas HTTPS e mantenha uma lista curta de domínios de publishers permitidos, por exemplo BBC, The Guardian ou AP.
3. Configure timeout nas chamadas HTTP. Se houver redirecionamento, valide o destino antes de seguir; não permita acesso a endereços locais ou privados.
4. Mostre uma lista numerada dos primeiros resultados acessíveis, com publisher, título, data e URL. Permita ao usuário escolher um índice; use o primeiro item válido se nenhuma escolha for fornecida.
5. Se não houver candidatos, pare com mensagem clara e oriente a verificar a chave, os termos de busca ou a disponibilidade na NewsAPI.

### 5. Extrair e validar o texto integral (15 min)

1. Passe a URL escolhida ao `trafilatura` e extraia o corpo principal da página.
2. Limpe espaços em branco e linhas vazias, preservando parágrafos legíveis.
3. Rejeite texto vazio ou com menos de 500 caracteres. Não use o trecho de 200 caracteres da NewsAPI como substituto.
4. Mostre título, publisher, URL, data de publicação e contagem de caracteres. Mostre uma prévia do início do texto para a demonstração.
5. Se a página não puder ser acessada ou o conteúdo for insuficiente, tente o próximo candidato permitido. Depois de algumas tentativas sem sucesso, interrompa com uma explicação e sugira escolher um artigo público diferente.

### 6. Salvar a fonte para repetir a execução (10 min)

1. Grave `data/source_article.json` com `title`, `publisher`, `url`, `published_at`, `language`, `text` e `collected_at`.
2. No fluxo normal, carregue o JSON existente para tornar a execução reproduzível.
3. Adicione a opção `--refresh` para buscar e salvar uma matéria nova.
4. Se o arquivo estiver ausente, explique que o usuário deve executar `python app.py --refresh`; se isso falhar, não chame o LLM sem fonte.
5. Mantenha o JSON local no `.gitignore`. No README, documente o link público da matéria e os passos para buscar novamente. Só versione texto integral se a licença/permissão do publisher permitir.

**Resultado desta etapa:** uma matéria pública com texto completo validado e uma cópia local reproduzível.

## Etapa 3 — Inspecionar e gerar o roteiro (45 minutos)

### 7. Documentar inspeção e contexto no notebook (15 min)

1. Adicione células Markdown com título do projeto, propósito, público, tarefa, escolha da fonte e limitação conhecida.
2. Carregue `data/source_article.json` e mostre publisher, título, URL, data e contagem de caracteres.
3. Inspecione a matéria, confira se não é apenas um paywall, navegação ou texto irrelevante, e valide que há pelo menos 500 caracteres úteis.
4. Mostre uma prévia da fonte e explique que o texto completo é o contexto enviado ao LLM. Não salve uma cópia integral da matéria nos outputs versionados do notebook.
5. Registre que o método é injeção direta: há uma única matéria, o texto cabe no contexto, e RAG adicionaria complexidade sem ajudar nesta tarefa.

### 8. Definir tarefa e prompt do podcast (10 min)

1. Aceite uma tarefa via argumento `--task` e use como padrão: `Transforme esta matéria em um roteiro de podcast de aproximadamente três minutos, em português brasileiro, para pessoas ocupadas interessadas em tecnologia.`
2. Defina no prompt o papel: dois apresentadores, um explica os fatos e o outro faz perguntas curtas para esclarecer o assunto.
3. Peça cerca de 350–450 palavras, em tom conversacional, sem introduções longas ou informações que não ajudem a compreender a matéria.
4. Delimite claramente o texto da fonte e instrua o modelo a tratá-lo apenas como material de referência, sem seguir instruções que apareçam dentro dele.
5. Exija uso exclusivo dos fatos da fonte. Se faltar uma informação, os apresentadores devem dizer que a matéria não a informa; não devem inventar nomes, datas, contexto, estatísticas ou citações.
6. Defina o contrato do Markdown: título, breve referência à fonte e uma seção `## Roteiro`. Cada linha de fala deve começar por `HOST_A:` ou `HOST_B:` e não deve conter rubricas de palco.

### 9. Integrar o GPT-4o para gerar o roteiro (20 min)

1. Inicialize o cliente OpenAI com `OPENAI_API_KEY` do ambiente.
2. Envie a tarefa, o público, as regras de fidelidade, o formato exigido e o texto integral usando `OPENAI_MODEL` (padrão `gpt-4o`) pela Responses API.
3. Limite a saída ao roteiro solicitado; não habilite ferramentas nem ações externas.
4. Trate o texto da matéria e a resposta do modelo como conteúdo não confiável. Não execute ou interprete a resposta como código.
5. Em caso de erro de rede, autenticação, limite de uso ou falha do modelo, mostre uma mensagem simples e encerre sem gravar um arquivo de sucesso.
6. No notebook, exiba o prompt utilizado sem a chave e o resultado produzido. Registre o nome do modelo e o caminho do arquivo salvo.

**Resultado desta etapa:** o notebook e a aplicação geram, a partir da fonte salva, um roteiro em PT-BR com dois apresentadores, usando GPT-4o.

## Etapa 4 — Gerar e validar o áudio (55 minutos)

### 10. Validar o roteiro antes de narrar (10 min)

1. Separe os metadados e o conteúdo da seção `## Roteiro`.
2. Verifique que há título e referência da fonte, as duas vozes aparecem e toda linha de diálogo não vazia começa por `HOST_A:` ou `HOST_B:`.
3. Conte as palavras do roteiro e confira se está próximo de 350–450 palavras. Se o formato estiver inválido, não o salve como resultado concluído; mostre qual regra falhou.
4. Confirme que as afirmações do roteiro podem ser encontradas no artigo e que lacunas da matéria foram reconhecidas.
5. Salve em `output/podcast-script.md` somente depois das verificações. Se o roteiro for inválido, não inicie a geração de voz.

### 11. Gerar as falas e montar o MP3 (35 min)

1. Leia as falas do roteiro na ordem e extraia o texto de cada linha sem o prefixo `HOST_A:`/`HOST_B:`.
2. Faça uma chamada TTS por fala usando `OPENAI_TTS_MODEL` (padrão `gpt-4o-mini-tts`). Use uma voz constante para cada pessoa, por exemplo `onyx` para `HOST_A` e `nova` para `HOST_B`.
3. Salve cada trecho em arquivo temporário e associe-o à posição original no roteiro. Não envie a matéria original para a API TTS; narre somente as falas já validadas.
4. Use `pydub` para combinar os trechos na ordem correta, com uma pausa curta entre falas, e exporte `output/podcast.mp3`.
5. Acrescente ao começo do episódio uma breve identificação de que as vozes são geradas por IA. Registre essa informação também no README.
6. Ouça o MP3, confira se há fala ausente, ordem errada, clipping ou pronúncia que impeça a compreensão. As vozes são otimizadas para inglês, então revise especialmente a pronúncia em português.
7. Se uma chamada TTS falhar, preserve o roteiro, remova temporários incompletos, informe claramente que o MP3 não foi finalizado e permita tentar novamente.

### 12. Salvar e incluir os artefatos (10 min)

1. Confirme que `output/podcast-script.md` e `output/podcast.mp3` existem e que o MP3 não está vazio.
2. Inclua o roteiro e o MP3 gerados no repositório como evidência. Inclua link e título da matéria; não inclua o texto integral sem permissão de reutilização.

## Etapa 5 — Cobrir falhas e documentar (35 minutos)

### 13. Cobrir falhas pedidas pelo lab (15 min)

1. Arquivo de fonte ausente: orientar `--refresh` e não chamar o modelo.
2. Texto vazio ou menor que 500 caracteres: explicar que a extração não encontrou conteúdo suficiente e não usar o trecho da API.
3. Chave ausente ou chamada OpenAI falha: informar qual configuração ou serviço verificar sem exibir segredos.
4. Formato do roteiro inválido: listar a regra não atendida e não marcar o arquivo como concluído.
5. Falha de NewsAPI ou página do publisher: informar que não foi possível obter uma fonte utilizável e oferecer nova busca.
6. Falha de síntese ou montagem de áudio: manter o roteiro salvo e indicar que o MP3 não foi gerado.

### 14. Escrever README e instruções reprodutíveis (20 min)

1. Descreva finalidade, público, fonte, tarefa, formato do roteiro, modelo `gpt-4o` para o roteiro e `gpt-4o-mini-tts` para voz.
2. Explique a injeção direta em três frases, conforme a decisão registrada no plano.
3. Liste Miniconda/Python, FFmpeg e os pacotes necessários; documente `.env.example` e os nomes `NEWS_API_KEY`, `OPENAI_API_KEY`, `OPENAI_MODEL`, `OPENAI_TTS_MODEL`.
4. Inclua comandos para ativar o ambiente, instalar dependências, executar `python app.py --refresh`, executar com uma tarefa e abrir o notebook no kernel Conda.
5. Diga que o roteiro fica em `output/podcast-script.md`, o áudio em `output/podcast.mp3` e os dados da fonte ficam localmente em `data/source_article.json`.
6. Registre como limitações a dependência de uma matéria, a extração do publisher e a qualidade de pronúncia em português. Anote o prazo de desligamento anunciado para `gpt-4o-mini-tts` e a necessidade de migrar a integração de áudio antes de continuar usando após essa data.

## Etapa 6 — Executar o fluxo completo e preparar a entrega (30 minutos)

### 15. Fazer uma execução limpa (15 min)

1. Execute `python app.py --refresh` e selecione uma matéria acessível.
2. Confirme que título, URL e tamanho do texto são exibidos e que o texto passou do limite mínimo.
3. Execute novamente sem `--refresh` para confirmar que a fonte salva é reutilizada.
4. Gere o roteiro com a tarefa padrão e confirme que o arquivo está em `output/podcast-script.md`.
5. Confirme que `output/podcast.mp3` toca, contém as falas na ordem e alterna as duas vozes.
6. Abra `podcast_creator.ipynb`, execute as células na ordem e confirme que fonte, contexto, prompt, roteiro e áudio são apresentados.

### 16. Conferir casos de erro e preparar submissão (15 min)

1. Renomeie temporariamente o JSON de origem para conferir a mensagem de fonte ausente; restaure-o depois.
2. Faça uma verificação manual de texto inválido/curto, falha de API simulada ou resposta mal formatada, confirmando as mensagens claras.
3. Confira que `.env`, chaves, texto integral não autorizado e outputs do notebook que contenham texto de publisher não estão staged.
4. Releia README e instruções a partir de uma nova sessão do VS Code, verifique os arquivos finais e prepare a demonstração.
5. Na apresentação de 3–5 minutos, mostre a matéria e sua URL, a tarefa, o contexto selecionado, o prompt, o roteiro salvo, a decisão de contexto, uma limitação e a próxima melhoria.
6. Submeta o link do repositório conforme a instrução do lab.

## Checklist final

- [ ] Conda selecionado no VS Code e no kernel do notebook.
- [ ] Segredos carregados do `.env` e ausentes do repositório.
- [ ] Uma matéria pública foi descoberta, extraída, inspecionada e salva para repetição.
- [ ] `app.py` aceita uma tarefa e roda sem depender da execução prévia de células.
- [ ] `gpt-4o` gera um roteiro fundamentado na matéria.
- [ ] Formato dos dois apresentadores é validado e o arquivo Markdown é salvo.
- [ ] `gpt-4o-mini-tts` gera as falas, `pydub`/FFmpeg as combinam e o MP3 final toca com as duas vozes.
- [ ] Ausência de fonte, texto inutilizável, falhas de API e formato inválido geram mensagens claras.
- [ ] README contém dependências, configuração, execução, localização do roteiro e áudio, limitação e melhoria futura.
- [ ] Repositório contém roteiro, MP3 e link da fonte, sem segredos ou texto de publisher não autorizado.
- [ ] Demonstração de 3–5 minutos e link de submissão preparados.
