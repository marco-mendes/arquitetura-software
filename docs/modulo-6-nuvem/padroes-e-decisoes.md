# Padrões e decisões: capacidade sem ilusões

## Stateless, stateful e os doze fatores

Uma aplicação **stateless** não mantém, no processo de uma réplica, o único estado necessário para atender a próxima requisição. Sessão, arquivo temporário relevante e fila local precisam ter destino explícito: token assinado, cache compartilhado, banco ou armazenamento de objeto. Isso permite substituir um Pod sem perder a conversa por acidente. Stateless não significa “sem dados”. O estado durável fica fora da instância descartável e tem owner, política de consistência e recuperação.

Uma aplicação **stateful** conserva identidade ou estado ligado à réplica: banco, nó de fila, volume ou processo com sequência. Ela pode rodar em Kubernetes, mas exige decisões adicionais sobre volume, ordem, quorum, backup, restore e atualização. Forçar banco relacional a parecer stateless só desloca o risco para um volume sem estratégia. Para a API de elegibilidade, o armazenamento em memória é deliberadamente didático: no laboratório a API é tratada como stateless e os dados não sobrevivem à troca de Pod. Produção exigiria um store externo e teste de recuperação.

### Os doze fatores

Os **doze fatores** são um conjunto de heurísticas para aplicações entregues como serviço, publicado por Adam Wiggins em 2011 a partir da operação da plataforma Heroku. O texto de referência está em [12factor.net](https://12factor.net/pt_br/), com tradução para português, e cada fator tem sua própria página. A lista abaixo traz o nome do fator, o que ele exige e a consequência prática de ignorá-lo num ambiente de nuvem.

| Fator | O que fazer no código | Sintoma de que foi violado |
| --- | --- | --- |
| [1. Base de código](https://12factor.net/pt_br/codebase) | um repositório por aplicação, e o mesmo commit segue para homologação e produção | pastas separadas por ambiente no repositório, ou um `if ambiente == "prod"` no meio da regra |
| [2. Dependências](https://12factor.net/pt_br/dependencies) | declarar versões em `pom.xml`, `requirements.txt` ou `package.json` e isolar o ambiente | funciona numa máquina porque a biblioteca já estava instalada no sistema operacional dela |
| [3. Configurações](https://12factor.net/pt_br/config) | ler endereço, credencial e chave de variável de ambiente | um `application-prod.properties` versionado com a senha do banco |
| [4. Serviços de apoio](https://12factor.net/pt_br/backing-services) | tratar banco, fila e cache como recurso anexado, trocável pela configuração | `localhost:5432` escrito no código, ou um cliente instanciado com endereço fixo |
| [5. Build, release, run](https://12factor.net/pt_br/build-release-run) | gerar artefato imutável com tag ou digest, e formar o release como artefato mais configuração | `git pull` seguido de recompilação dentro do servidor de produção |
| [6. Processos](https://12factor.net/pt_br/processes) | guardar sessão em token assinado ou em cache compartilhado | `HttpSession` com carrinho em memória, sustentado por sessão fixa no balanceador |
| [7. Vínculo de portas](https://12factor.net/pt_br/port-binding) | a aplicação sobe o próprio servidor HTTP e escuta numa porta | um WAR que só roda se houver um servidor de aplicação instalado e configurado antes |
| [8. Concorrência](https://12factor.net/pt_br/concurrency) | crescer subindo mais processos iguais | aumentar `-Xmx` ou o tamanho da máquina toda vez que a fila cresce |
| [9. Descartabilidade](https://12factor.net/pt_br/disposability) | tratar `SIGTERM`, terminar o que está em andamento e devolver a mensagem à fila | cada implantação derruba requisições em curso e gera erro no cliente |
| [10. Paridade dev/prod](https://12factor.net/pt_br/dev-prod-parity) | mesma imagem e mesmos serviços de apoio em desenvolvimento e produção | SQLite na máquina do desenvolvedor e Postgres em produção |
| [11. Logs](https://12factor.net/pt_br/logs) | escrever em `stdout` e deixar a coleta com a plataforma | rotação de arquivo dentro do contêiner, com o log morrendo junto com ele |
| [12. Processos administrativos](https://12factor.net/pt_br/admin-processes) | rodar migração como job separado, a partir do mesmo artefato | executar a migração por `kubectl exec` dentro de uma réplica que está atendendo tráfego |

Quatro fatores explicam boa parte do que este módulo pratica, e vale ver cada um deles em código.

**Fator 3, configuração no ambiente.** É o que permite promover a mesma imagem entre ambientes sem recompilar.

```python
# Viola o fator 3: o endereço e a credencial vivem no código versionado.
DATABASE_URL = "postgresql://app:s3nh4@10.0.1.20:5432/pedidos"

# Atende ao fator 3: o código não conhece o ambiente em que roda.
import os

DATABASE_URL = os.environ["DATABASE_URL"]
```

Para executar, salve o bloco acima como `config.py` e acrescente ao final do mesmo arquivo o bloco `main` abaixo.

```python
if __name__ == "__main__":
    # A credencial não vai para o log. Só o destino da conexão é exibido.
    destino = DATABASE_URL.split("@")[-1]
    print(f"Configuração lida do ambiente. Banco de destino: {destino}")
```

O primeiro comando define a variável de ambiente apenas para aquela execução, e o segundo executa o mesmo arquivo sem ela.

```sh
DATABASE_URL="postgresql://app:segredo@banco-homologacao:5432/pedidos" python3 config.py
env -u DATABASE_URL python3 config.py 2>&1 | tail -n 1
```

A execução imprime:

```text
Configuração lida do ambiente. Banco de destino: banco-homologacao:5432/pedidos
KeyError: 'DATABASE_URL'
```

Usar `os.environ[...]` em vez de `os.environ.get(...)` é deliberado. A aplicação falha ao iniciar quando a configuração está ausente, em vez de subir e falhar mais tarde, no meio de uma requisição.

**Fator 6, processos sem estado.** É o que torna a substituição de uma réplica indolor.

A versão que viola o fator 6 fica no arquivo `carrinho_em_memoria.py` e é executada com `python3 carrinho_em_memoria.py`. A nova atribuição a `carrinhos` dentro do bloco `main` representa a réplica nova, que nasce com a memória vazia.

```python
# Viola o fator 6: o carrinho vive na memória desta réplica.
carrinhos: dict[str, list] = {}

def adicionar(cliente_id: str, item: dict) -> None:
    carrinhos.setdefault(cliente_id, []).append(item)

if __name__ == "__main__":
    adicionar("cliente-42", {"sku": "LIVRO-ARQ", "quantidade": 1})
    print("Réplica A, carrinho do cliente-42:", carrinhos.get("cliente-42"))

    # A réplica nova que substitui a réplica A começa com a memória vazia.
    carrinhos = {}
    print("Réplica B, carrinho do cliente-42:", carrinhos.get("cliente-42"))
```

A execução imprime:

```text
Réplica A, carrinho do cliente-42: [{'sku': 'LIVRO-ARQ', 'quantidade': 1}]
Réplica B, carrinho do cliente-42: None
```

A versão que atende ao fator 6 fica no arquivo `carrinho_em_cache.py` e é executada com `python3 carrinho_em_cache.py`. A classe `CacheCompartilhado` é um substituto didático do Redis, declarado no próprio arquivo para que o exemplo rode sem contêiner.

```python
class CacheCompartilhado:
    """Substituto didático de um cache compartilhado, como o Redis.

    Ele guarda os valores num dicionário e ignora o ttl, o que basta para o exemplo.
    """

    def __init__(self) -> None:
        self._valores: dict[str, list] = {}

    def get(self, chave: str) -> list | None:
        valor = self._valores.get(chave)
        return list(valor) if valor is not None else None

    def set(self, chave: str, valor: list, ttl: int) -> None:
        self._valores[chave] = list(valor)


cache = CacheCompartilhado()

# Atende ao fator 6: o estado vive fora, e qualquer réplica atende o mesmo cliente.
def adicionar(cliente_id: str, item: dict) -> None:
    carrinho = cache.get(f"carrinho:{cliente_id}") or []
    carrinho.append(item)
    cache.set(f"carrinho:{cliente_id}", carrinho, ttl=3600)

if __name__ == "__main__":
    # A réplica A atende a primeira requisição do cliente.
    adicionar("cliente-42", {"sku": "LIVRO-ARQ", "quantidade": 1})
    print("Réplica A gravou:", cache.get("carrinho:cliente-42"))

    # A réplica A foi substituída, e a réplica B atende a requisição seguinte.
    adicionar("cliente-42", {"sku": "CANETA-AZUL", "quantidade": 2})
    print("Réplica B leu e gravou:", cache.get("carrinho:cliente-42"))
```

A execução imprime:

```text
Réplica A gravou: [{'sku': 'LIVRO-ARQ', 'quantidade': 1}]
Réplica B leu e gravou: [{'sku': 'LIVRO-ARQ', 'quantidade': 1}, {'sku': 'CANETA-AZUL', 'quantidade': 2}]
```

A primeira versão obriga o balanceador a mandar o mesmo cliente sempre para a mesma réplica. Quando essa réplica é substituída numa atualização gradual, o carrinho some. A segunda versão torna as réplicas intercambiáveis, que é a condição para a reconciliação funcionar.

**Fator 5, separação entre build, release e run.** É o que dá ao rollback uma revisão anterior para onde voltar.

```sh
# Viola o fator 5: build e run acontecem no mesmo lugar, sem artefato identificável.
ssh servidor-prod "cd /opt/app && git pull && mvn package && systemctl restart app"

# Atende ao fator 5: o artefato nasce uma vez, com identidade, e é promovido.
docker build -t registry.exemplo/app:1.4.2 .
docker push registry.exemplo/app:1.4.2
kubectl set image deployment/app app=registry.exemplo/app:1.4.2
```

Na primeira forma, a pergunta “voltar para qual versão?” fica sem resposta, porque o que está no servidor é um diretório atualizado no lugar. Na segunda, `1.4.2` é um endereço para onde se pode retornar.

**Fator 9, descartabilidade.** É o que faz a atualização gradual não derrubar requisições em andamento.

```python
import signal

encerrando = False

def _encerrar(signum, frame):
    global encerrando
    encerrando = True  # o readiness passa a responder 503 e a réplica sai do balanceamento

signal.signal(signal.SIGTERM, _encerrar)
```

Para executar, salve o bloco acima como `descartabilidade.py`, acrescente ao final do mesmo arquivo o trecho abaixo e rode `python3 descartabilidade.py`. O bloco `main` envia `SIGTERM` ao próprio processo durante o segundo pedido, como o kubelet faria numa atualização gradual.

```python
import os


def readiness() -> int:
    return 503 if encerrando else 200


def atender(pedidos: list[int]) -> None:
    for numero in pedidos:
        if encerrando:
            print(f"Pedido {numero} recusado e devolvido à fila. Readiness: {readiness()}")
            continue
        print(f"Pedido {numero} aceito. Readiness: {readiness()}")
        if numero == 2:
            # Simula o kubelet enviando SIGTERM durante uma atualização gradual.
            os.kill(os.getpid(), signal.SIGTERM)
            print("SIGTERM recebido durante o pedido 2")
        print(f"Pedido {numero} concluído")
    print("Trabalho aceito concluído. O processo encerra sem erro.")


if __name__ == "__main__":
    atender([1, 2, 3, 4])
```

A execução imprime:

```text
Pedido 1 aceito. Readiness: 200
Pedido 1 concluído
Pedido 2 aceito. Readiness: 200
SIGTERM recebido durante o pedido 2
Pedido 2 concluído
Pedido 3 recusado e devolvido à fila. Readiness: 503
Pedido 4 recusado e devolvido à fila. Readiness: 503
Trabalho aceito concluído. O processo encerra sem erro.
```

```yaml
spec:
  terminationGracePeriodSeconds: 30
  containers:
    - name: app
      lifecycle:
        preStop:
          exec:
            command: ["sleep", "5"]
```

Os dois lados são necessários. O `preStop` dá ao balanceador tempo de parar de mandar tráfego novo antes de o processo começar a encerrar, e o tratamento de `SIGTERM` faz a aplicação recusar trabalho novo enquanto termina o que já aceitou. Sem esse par, `maxUnavailable: 0` protege a capacidade e ainda assim o usuário vê erro.

Eles não substituem análise de domínio nem decisão de segurança. A regra de configuração, por exemplo, não autoriza pôr segredo em ConfigMap. Para isso há mecanismo próprio e controle de acesso.

## Elasticidade e escalabilidade

**Escalabilidade** é a capacidade de crescer mantendo comportamento aceitável. **Elasticidade** é ajustar capacidade em resposta a demanda. Escalar horizontalmente aumenta réplicas. Escalar verticalmente muda recursos da mesma réplica. O HPA do laboratório declara mínimo de duas e máximo de cinco réplicas, com alvo de CPU. Isso é uma política que ainda precisa de verificação: a métrica deve existir, o request de CPU deve ser definido e a equipe precisa observar latência, fila, erro e saturação para confirmar que CPU é um sinal útil.

Cada réplica tem request de `100m` de CPU e `128Mi` de memória: são insumos para agendamento. Os limits de `250m` e `256Mi` estabelecem teto. CPU pode sofrer throttling, e memória excedida pode resultar em término. Escolher números por hábito é pior que não declarar hipótese. Comece com uma carga sintética, registre consumo e latência, ajuste e repita. A capacidade de banco, conexão e dependências também limita a escala. Aumentar somente a API pode amplificar uma falha posterior.

**Texto alternativo:** uma métrica disponível alimenta o HPA, que altera réplicas no Deployment. Essas réplicas ainda dependem de serviços que podem se tornar o próximo gargalo.

*Figura 8 — Escala da API limitada por suas dependências. Fonte: curso.*

```mermaid
flowchart LR
    M[Métrica disponível] --> H[HPA]
    H -->|aumenta ou reduz| D[Deployment]
    D --> P[Pods]
    P --> X[Dependências: banco, API, fila]
    X -. limite pode migrar .-> P
```

**Leitura textual da figura:** uma métrica alimenta o HPA, que ajusta Pods pelo Deployment. Novas réplicas ainda dependem de banco, APIs e filas. Se uma delas saturar, a elasticidade da camada web pode apenas deslocar o gargalo.

## Resiliência, rollout e rollback

Resiliência é continuar ou recuperar serviço dentro de um objetivo explícito diante de falhas. Réplicas reduzem impacto de queda de um Pod. Readiness impede que uma instância ainda não pronta receba tráfego. O rollout com `maxUnavailable: 0` preserva capacidade desejada durante atualização. Isso não garante ausência de erro: uma versão logicamente inválida pode responder saúde e ainda produzir decisão errada. Por isso, health check, teste de contrato, telemetria e revisão de mudança são complementares.

Um **rollback** retorna o Deployment à revisão anterior. Ele é útil se existe uma versão anterior saudável, mas não desfaz efeitos irreversíveis em banco, mensagens ou integrações. A migração de dados deve ter compatibilidade de ida e volta ou procedimento separado. Na oficina, a falha é segura: muda-se somente a imagem para uma tag propositalmente ausente. Os novos Pods ficam indisponíveis, e `kubectl rollout undo` restaura a imagem local conhecida. Não se altera dado hospitalar.

## Serviços gerenciados em código {#servicos-gerenciados-em-codigo}

Os três programas desta seção são os da ODA 11 e usam o [serviço gerenciado](conceitos.md#servicos-gerenciados-e-funcoes) como a API de elegibilidade e o serviço Resultados da rede hospitalar usariam na AWS. As chamadas da biblioteca `boto3` são as mesmas da nuvem real. O Moto responde a elas dentro do processo, o que permite rodar tudo sem conta e repetir a saída exatamente. Em cada caso vale perguntar o que a equipe deixou de operar e o que continua sendo decisão dela.

### Um laudo no armazenamento de objetos {#um-laudo-no-armazenamento-de-objetos}

Resultados guarda o laudo do exame E-101 num bucket do S3. Não há servidor de arquivos, disco ou réplica no código, porque esses itens passaram ao provedor. O bloqueio de acesso público e o link temporário dado ao paciente ficaram no código porque continuam sendo responsabilidade da equipe, que é o sentido prático da [responsabilidade compartilhada](conceitos.md#os-quatro-modelos-de-servico).

```python
# codigo/oda-11/alo_mundo.py, linhas 38 a 48
    print("\n3. A equipe declara que o bucket não aceita acesso público")
    s3.put_public_access_block(Bucket=BUCKET, PublicAccessBlockConfiguration={
        "BlockPublicAcls": True, "IgnorePublicAcls": True, "BlockPublicPolicy": True, "RestrictPublicBuckets": True})
    publico = s3.get_public_access_block(Bucket=BUCKET)["PublicAccessBlockConfiguration"]
    print(f"   quatro bloqueios de acesso público ativos: {all(publico.values())}")

    print("\n4. O paciente recebe um link temporário, e não o bucket")
    link = s3.generate_presigned_url("get_object", Params={"Bucket": BUCKET, "Key": CHAVE}, ExpiresIn=300)
    partes = urlparse(link)
    print(f"   endereço do link: {partes.netloc}{partes.path}")
    print(f"   validade do link: {parse_qs(partes.query)['X-Amz-Expires'][0]} segundos")
```

```text
$ python alo_mundo.py
1. Resultados cria o bucket e guarda o laudo
   bucket hospital-laudos, objeto laudos/E-101.txt

2. O laudo é lido pela mesma API
   conteúdo: Exame E-101, paciente P-01: hemograma dentro da referência.
   tamanho: 60 bytes

3. A equipe declara que o bucket não aceita acesso público
   quatro bloqueios de acesso público ativos: True

4. O paciente recebe um link temporário, e não o bucket
   endereço do link: hospital-laudos.s3.amazonaws.com/laudos/E-101.txt
   validade do link: 300 segundos
```

O link vale 300 segundos e aponta para um objeto só. Entregar o endereço do bucket ao portal do paciente exigiria abrir o bucket a qualquer pessoa que conhecesse o nome de um objeto.

### Estado fora da réplica {#estado-fora-da-replica}

O [sexto dos doze fatores](#stateless-stateful-e-os-doze-fatores) pede processos sem estado. No programa, as réplicas A e B da API de elegibilidade só conhecem o nome da tabela `hospital-elegibilidade` do DynamoDB. A gravação usa uma condição, `attribute_not_exists`, que recusa a segunda solicitação com a mesma chave de idempotência, como a ODA 05 fazia com a chamada síncrona.

```python
# codigo/oda-11/demo_estado_externo.py, linhas 36 a 45
    def registrar(self, patient_id, request_id, exame):
        try:
            self.tabela.put_item(
                Item={"patient_id": patient_id, "request_id": request_id, "exame": exame,
                      "protocolo": f"PROT-{request_id}", "registrado_por": self.nome},
                ConditionExpression="attribute_not_exists(request_id)",
            )
            return f"protocolo PROT-{request_id} criado"
        except self.tabela.meta.client.exceptions.ConditionalCheckFailedException:
            return f"solicitação {request_id} já registrada, nenhum protocolo novo"
```

```text
$ python demo_estado_externo.py
Tabela hospital-elegibilidade, modo de capacidade: PAY_PER_REQUEST

1. As solicitações chegam a réplicas diferentes
   réplica A, P-01, REQ-001: protocolo PROT-REQ-001 criado
   réplica B, P-01, REQ-002: protocolo PROT-REQ-002 criado
   réplica A, P-02, REQ-003: protocolo PROT-REQ-003 criado

2. A réplica B consulta o paciente P-01
   REQ-001  hemograma  PROT-REQ-001  gravado pela réplica A
   REQ-002  glicemia   PROT-REQ-002  gravado pela réplica B

3. O portal repete REQ-001 depois de um tempo esgotado, agora na réplica B
   réplica B, P-01, REQ-001: solicitação REQ-001 já registrada, nenhum protocolo novo
   solicitações de P-01 na tabela: 2
```

A réplica B listou a solicitação gravada pela réplica A, e a repetição de REQ-001 na réplica B não criou protocolo novo. O modo `PAY_PER_REQUEST` cobra por leitura e escrita, sem capacidade reservada, o que troca o dimensionamento da tabela por um custo que acompanha o volume de chamadas.

### Configuração e segredo fora do código {#configuracao-e-segredo-fora-do-codigo}

O terceiro fator pede a configuração no ambiente, e não no código. A operação publica o prazo e o endereço da operadora de saúde no Parameter Store do AWS Systems Manager e a credencial no AWS Secrets Manager, uma vez por ambiente. A aplicação recebe só o nome do ambiente e lê os valores publicados sob o prefixo correspondente, como `/hospital/producao/elegibilidade/`.

```python
# codigo/oda-11/demo_configuracao.py, linhas 27 a 32
def carregar_configuracao(ssm, segredos, amb):
    """Feito pela aplicação na partida: o código só conhece o nome do ambiente."""
    parametros = ssm.get_parameters_by_path(Path=f"/hospital/{amb}/elegibilidade/")["Parameters"]
    config = {p["Name"].rsplit("/", 1)[1]: p["Value"] for p in parametros}
    credencial = json.loads(segredos.get_secret_value(SecretId=f"hospital/{amb}/operadora")["SecretString"])
    return config, credencial
```

```text
$ python demo_configuracao.py
1. Mesmo código, ambiente homologacao
   prazo_ms       2000
   url_operadora  https://operadora.exemplo/sandbox
   cliente        hospital-homologacao
   chave          ******** (lida do Secrets Manager, nunca impressa)

2. Mesmo código, ambiente producao
   prazo_ms       800
   url_operadora  https://operadora.exemplo/api
   cliente        hospital-producao
   chave          ******** (lida do Secrets Manager, nunca impressa)

3. A operação troca a credencial de produção sem nova versão do código
   versões guardadas do segredo: 2
   a próxima partida lê a chave nova: True
```

A troca da credencial de produção gerou uma segunda versão do segredo, e a próxima partida da aplicação leu a chave nova sem compilação nem imagem nova. O segredo nunca passou pelo repositório e não aparece na saída.

## Funções disparadas por eventos em código {#funcoes-disparadas-por-eventos-em-codigo}

Os programas desta seção são os da ODA 12 e retomam no modelo de [funções](conceitos.md#servicos-gerenciados-e-funcoes) a entrega de eventos do Módulo 5. Na AWS, quem lê a fila e chama a função é o próprio serviço Lambda, por meio de um mapeamento de origem de eventos, chamado em inglês de *event source mapping*. A equipe declara a fila, a função e o tamanho do lote, e o serviço cuida da leitura, da chamada e da remoção da mensagem processada.

### O gatilho entre a fila e a função {#o-gatilho-entre-a-fila-e-a-funcao}

O Moto simula S3, SQS, SNS e DynamoDB, mas não executa funções sem Docker. Por isso o arquivo `gatilho.py` faz o papel do mapeamento em poucas linhas: recebe um lote, monta o evento no formato da AWS, chama a função e apaga a mensagem só se a função terminar sem erro.

```python
# codigo/oda-12/gatilho.py, linhas 19 a 34
def acionar(fila_url, funcao, nome, lote=10):
    """Uma rodada do mapeamento: apaga a mensagem só se a função terminar sem erro."""
    sqs = boto3.client("sqs")
    recebidas = sqs.receive_message(QueueUrl=fila_url, MaxNumberOfMessages=lote,
                                    MessageSystemAttributeNames=["ApproximateReceiveCount"]).get("Messages", [])
    resultados = []
    for m in recebidas:
        evento = {"Records": [{"messageId": m["MessageId"], "body": m["Body"], "eventSource": "aws:sqs",
                               "attributes": m["Attributes"]}]}
        try:
            funcao(evento, Contexto(nome))
            sqs.delete_message(QueueUrl=fila_url, ReceiptHandle=m["ReceiptHandle"])
            resultados.append(("ok", m, None))
        except Exception as erro:  # a mensagem volta à fila quando o prazo de visibilidade acaba
            resultados.append(("falha", m, erro))
    return resultados
```

A função `registrar_laudo` recebe o aviso do S3 dentro da mensagem da fila e grava o laudo na tabela de controle. O nome da tabela chega por variável de ambiente, de modo que o mesmo código roda em qualquer conta.

```python
# codigo/oda-12/funcoes/registrar_laudo.py, linhas 15 a 25
def lambda_handler(event, context):
    tabela = boto3.resource("dynamodb").Table(os.environ["TABELA_LAUDOS"])
    registrados = 0
    for record in event.get("Records", []):
        aviso_s3 = json.loads(record["body"])
        for r in aviso_s3.get("Records", []):
            chave = unquote_plus(r["s3"]["object"]["key"])  # o S3 codifica a chave no aviso, como numa URL
            tabela.put_item(Item={"chave": chave, "bucket": r["s3"]["bucket"]["name"],
                                  "tamanho": r["s3"]["object"]["size"], "status": "registrado"})
            registrados += 1
    return {"statusCode": 200, "registrados": registrados}
```

```text
$ python alo_mundo.py
1. Resultados envia o laudo ao bucket
   objeto laudos/E-101.txt no bucket hospital-laudos

2. O S3 publica um aviso na fila
   mensagens em hospital-laudos-recebidos: 2
   s3:TestEvent, aviso de teste enviado quando a notificação foi configurada
   ObjectCreated:Put, chave no aviso laudos%2FE-101.txt

3. O gatilho aciona a função registrar_laudo
   execução da função: ok (aviso de teste, ignorado)
   execução da função: ok (laudo)
   mensagens em hospital-laudos-recebidos: 0

4. A tabela de controle tem o laudo
   laudos/E-101.txt  38 bytes  status registrado
```

A fila recebeu duas mensagens. A primeira é o aviso de teste que o S3 envia quando a notificação é configurada, e a função a ignora porque ela não traz `Records`. A segunda traz a chave do objeto codificada como numa URL, `laudos%2FE-101.txt`, e a função a decodifica antes de gravar. Esquecer essa decodificação é um defeito frequente em funções acionadas pelo S3.

### Um evento para várias filas {#um-evento-para-varias-filas}

O [fan-out](../modulo-5-eventos/conceitos.md#fila-topico-e-log-distribuido) do Módulo 5 aparece aqui com serviços gerenciados. Resultados publica uma vez no tópico SNS `hospital-resultados-disponiveis`, e as filas de Faturamento e de Notificação, que assinam o tópico, guardam cada uma a própria cópia do evento para acionar a própria função.

```python
# codigo/oda-12/funcoes/consumidores.py, linhas 15 a 28
def abrir_envelope(record):
    envelope = json.loads(record["body"])
    evento = json.loads(envelope["Message"])
    faltando = [c for c in CAMPOS if c not in evento]
    if faltando:
        raise ValueError(f"campo obrigatório ausente: {', '.join(faltando)}")
    return evento


def faturamento(event, context):
    tabela = boto3.resource("dynamodb").Table(os.environ["TABELA_FATURAMENTO"])
    for record in event["Records"]:
        evento = abrir_envelope(record)
        tabela.put_item(Item={"event_id": evento["event_id"], "exam_id": evento["exam_id"], "valor_centavos": 4500})
```

```text
$ python demo_fanout.py
1. Resultados publica 2 eventos no tópico hospital-resultados-disponiveis
   evt-001  E-101  P-01
   evt-002  E-102  P-02
   assinaturas do tópico: 2

2. Cada fila recebeu uma cópia de cada evento
   hospital-faturamento  2 mensagens
   hospital-notificacao  2 mensagens

3. Notificação está fora do ar, e só Faturamento é acionado
   faturamento processou 2 eventos
   hospital-faturamento  0 mensagens
   hospital-notificacao  2 mensagens

4. Notificação volta e processa o que ficou guardado na própria fila
   notificacao processou 2 eventos
   aviso para P-01: O resultado do exame E-101 está disponível.
   aviso para P-02: O resultado do exame E-102 está disponível.
   cobranças registradas por Faturamento: 2
```

Com Notificação fora do ar, Faturamento processou os dois eventos e a fila de Notificação guardou os dela. Quando Notificação voltou, encontrou as duas mensagens na própria fila. Uma fila por consumidor é o que isola a indisponibilidade de um do trabalho do outro.

### Nova tentativa e DLQ declaradas na fila {#nova-tentativa-e-dlq-declaradas-na-fila}

A [dead-letter queue](../modulo-5-eventos/padroes-e-decisoes.md#dead-letter-queue-como-registro-de-falhas) do Módulo 5 vira configuração da fila no SQS. A política de reenvio diz quantas vezes uma mensagem pode ser recebida sem sucesso antes de ir para a DLQ, e nenhum laço de nova tentativa aparece no código da função.

```python
# codigo/oda-12/demo_dlq.py, linhas 31 a 33
    dlq_url, dlq_arn = criar_fila("hospital-faturamento-dlq")
    politica = {"deadLetterTargetArn": dlq_arn, "maxReceiveCount": str(MAXIMO_DE_RECEBIMENTOS)}
    fila_url, fila_arn = criar_fila("hospital-faturamento", VisibilityTimeout=0, RedrivePolicy=json.dumps(politica))
```

```text
$ python demo_dlq.py
Fila hospital-faturamento: até 3 recebimentos, depois hospital-faturamento-dlq
Resultados publicou 3 eventos: evt-201, evt-202 sem exam_id, evt-203

Rodada 1 do gatilho
   evt-201  recebimento 1  cobrança registrada
   evt-202  recebimento 1  falha: campo obrigatório ausente: exam_id
   evt-203  recebimento 1  cobrança registrada
   na fila: 1   na DLQ: 0
Rodada 2 do gatilho
   evt-202  recebimento 2  falha: campo obrigatório ausente: exam_id
   na fila: 1   na DLQ: 0
Rodada 3 do gatilho
   evt-202  recebimento 3  falha: campo obrigatório ausente: exam_id
   na fila: 1   na DLQ: 0
Rodada 4 do gatilho
   nada entregue: a mensagem que atingiu o limite foi movida para a DLQ
   na fila: 0   na DLQ: 1

Cobranças registradas: E-201, E-203
Na DLQ: {"event_id": "evt-202", "patient_id": "P-02"}
```

O evento evt-202 chegou sem `exam_id`, falhou nos três recebimentos e foi movido para a DLQ na quarta tentativa de entrega. Os eventos evt-201 e evt-203 geraram cobrança na primeira rodada. A DLQ guarda o corpo original, e o motivo da falha fica só no registro da execução, o que obriga a equipe a guardar o motivo se quiser examiná-lo depois.

### Emulador local da AWS {#emulador-local-da-aws}

Testar integrações com a AWS sem conta exige um emulador. Desde março de 2026 a imagem atual do LocalStack só inicia com conta registrada e token de autenticação, inclusive no plano gratuito, que é restrito a uso não comercial, e o plano de estudante exige o GitHub Student Developer Pack. Para uma turma em que ninguém precisa se cadastrar num serviço externo, as ODAs usam o Moto, que roda como biblioteca Python. O custo da escolha é a fidelidade: o Moto não executa funções sem Docker, não aplica políticas de IAM por padrão e não mede latência nem cota. O teste no emulador prova o contrato entre o código e a API, e o comportamento sob carga continua dependendo de um ambiente real.

## Orquestradores: Swarm e Kubernetes

Orquestrar contêineres é automatizar cinco responsabilidades que não se sustentam em escala quando executadas à mão: gerenciar muitos contêineres distribuídos entre máquinas, aumentar ou reduzir instâncias conforme a demanda, distribuir carga entre os serviços, monitorar e reiniciar o que falhou e repartir recursos entre os nós de um cluster. Um orquestrador é a peça que transforma essas cinco em configuração declarada.

Duas opções aparecem com frequência e têm pesos operacionais diferentes.

O **Docker Swarm** é a orquestração nativa do Docker e usa o mesmo vocabulário de quem já constrói imagens.

![Cluster Docker Swarm com três nós gerenciadores num grupo de consenso Raft sobre um repositório de estado distribuído, e sete nós trabalhadores numa rede gossip.](https://github.com/user-attachments/assets/8cc1d428-9e49-4755-8765-ff5c1dc0f869)

*Figura 13 — Como o Swarm reparte decisão e execução entre nós. Fonte: Docker.*

**Leitura textual da figura:** na parte de cima, uma área tracejada rotulada como grupo de consenso Raft contém três nós gerenciadores, ligados entre si, e um repositório interno de estado distribuído que os três compartilham. Na parte de baixo, outra área tracejada rotulada como rede gossip contém sete nós trabalhadores. Setas de mão dupla ligam cada trabalhador a gerenciadores diferentes, sem que um trabalhador dependa de um gerenciador específico. A decisão sobre o estado desejado vive no grupo de consenso, e a execução vive nos trabalhadores.

Na prática, `docker swarm init` transforma um host em nó gerenciador e devolve um token de adesão. `docker swarm join` liga trabalhadores ao cluster, e `docker node ls` lista os nós com seu papel. Um serviço replicado nasce com `docker service create --name webserver -p 8080:80 --replicas 3 nginx`, e `docker service ps webserver` mostra em qual nó cada réplica está. Sair do cluster é `docker swarm leave --force`.

O **Kubernetes** paga um custo operacional maior e entrega um modelo de extensão bem mais amplo.

![Cluster Kubernetes com o plano de controle contendo servidor de API, etcd, escalonador e gerenciadores de controladores, e três nós de trabalho com kubelet e kube-proxy.](https://github.com/user-attachments/assets/39f5105e-6892-4248-8ef6-106af52f6e71)

*Figura 14 — Os componentes que sustentam a reconciliação em um cluster Kubernetes. Fonte: Kubernetes.*

**Leitura textual da figura:** uma área tracejada à esquerda delimita o plano de controle e contém o servidor de API ao centro, o etcd como repositório de persistência, o escalonador, o gerenciador de controladores e o gerenciador de controladores de nuvem, este último ligado por uma seta à API do provedor de nuvem. À direita, três nós de trabalho aparecem lado a lado, cada um com um kubelet e um kube-proxy. Setas partem dos nós em direção ao servidor de API, que concentra as leituras e escritas do estado. Nenhum componente conversa com o etcd diretamente, exceto o servidor de API.

A escolha entre os dois segue o mesmo critério das demais decisões deste módulo. Para poucas cargas e uma equipe pequena, o Swarm entrega replicação e balanceamento com um custo de aprendizado baixo. Para muitas cargas que precisam de políticas comuns, extensões e controle fino de rollout, o Kubernetes justifica a operação. A oficina deste módulo usa kind, que é Kubernetes local e descartável, justamente para tornar a reconciliação observável sem contratar um cluster gerenciado.

## Custo e lock-in

Custo inclui recursos ociosos, armazenamento, tráfego, observabilidade, suporte, licenças, operação e teste de continuidade. “Pague pelo uso” não significa custo baixo quando um recurso nunca reduz, logs crescem sem retenção ou uma saída de dados é frequente. Etiquetas de custo, orçamento, limite de ambiente e decisão de desligamento são arquitetura. Um SLO mais exigente pode justificar redundância. A justificativa deve mostrar valor e custo marginal.

**Lock-in** é a dificuldade de trocar ou negociar uma dependência, técnica ou organizacional. Serviços gerenciados podem ser escolhas excelentes quando reduzem risco operacional, mas ficam explícitos no ADR: API proprietária, formato de dados, identidade, observabilidade, egress e habilidades da equipe. Abstrair tudo prematuramente cria uma plataforma paralela. Prefira contratos de domínio, exportação testada, infraestrutura declarativa e uma condição mensurável de saída. Aceite lock-in quando o benefício específico é conhecido e revisável.

## Os seis Rs da modernização

As decisões acima valem para uma aplicação que já se decidiu levar para a nuvem. Antes disso vem outra pergunta, e ela se aplica a cada aplicação do portfólio separadamente: o que fazer com esta aqui? O vocabulário mais usado para responder é o dos **seis Rs**, na formulação da [Microsoft App Modernization Guidance](https://learn.microsoft.com/pt-br/azure/app-modernization-guidance/plan/the-6-rs-of-application-modernization), que por sua vez estende os [cinco Rs de racionalização](https://learn.microsoft.com/pt-br/azure/cloud-adoption-framework/digital-estate/5-rs-of-rationalization) usados em migração.

| R | O que significa | Esforço | Sinal de que é este |
| --- | --- | --- | --- |
| **Rehost** | mover sem alterar código, também chamado de *lift and shift* | baixo | prazo curto, aplicação estável, ganho esperado é sair do data center |
| **Replatform** | mover para uma plataforma de execução nova com alterações mínimas de código, o *lift, tinker and shift* | baixo a médio | trocar o banco por um gerenciado ou o servidor de aplicação por um runtime operado já resolve |
| **Refactor** | alterar o código existente sem mudar de forma relevante o comportamento externo | alto | o monolito atende ao negócio, mas não escala nem integra |
| **Rebuild** | recomeçar a aplicação | muito alto | o custo de replatform ou refactor supera o benefício, e há função nova a incorporar |
| **Retire** | desativar e desligar | baixo | o uso caiu, ou outra aplicação já faz o mesmo |
| **Retain** | manter como está, por ora | nenhum | custo, dependência ou risco impedem mexer agora |

Três leituras ajudam a não escolher no chute.

**Rehost e replatform** são os movimentos de entrada. Eles cabem quando a organização quer começar a usar PaaS, precisa de adoção rápida com mudança mínima em aplicações legadas críticas, tem uma aplicação pouco complexa que não exige ganho expressivo de desempenho, ou precisa preservar os arranjos existentes de identidade, segurança e conformidade sem ruptura. A recompensa é a troca de despesa de capital por despesa operacional, pagando pelo recurso que se usa.

**Refactor** é descrito pela Microsoft como atividade de alto impacto e alto esforço. Ele cabe quando é preciso melhorar desempenho, escala e integração de um monolito sem redesenhá-lo por completo, quando há recursos para uma evolução significativa de funcionalidade, ou quando segurança e governança precisam de aprimoramento. A aplicação alvo costuma ter complexidade moderada e se beneficiar de otimização de código.

**Rebuild** é para quem já tem maturidade e quer decompor monolitos em microsserviços, redesenhar a arquitetura para crescimento futuro sobre contêineres ou serverless, ou implantar controles avançados de segurança e conformidade. É o movimento mais caro e o que mais depende de agilidade organizacional.

Os dois Rs restantes costumam ser esquecidos, embora sejam os mais baratos. **Retire** remove custo e superfície de ataque de uma vez. **Retain** é uma decisão legítima, desde que registrada com a razão e com a data de reavaliação. Manter por omissão, sem registro, deixa a dívida da aplicação sem razão declarada e sem data de reavaliação.

O R escolhido resume uma decisão que precisa citar o atributo que se quer melhorar, a restrição que limita a escolha e a evidência que confirmará o acerto.
