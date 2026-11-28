# Padrões e decisões

Esta página trata das decisões de [governança](conceitos.md#governanca) na borda de um serviço, que definem onde cada política é aplicada e com qual mecanismo e qual evidência ela é conferida. Os termos usados aqui estão definidos na página de [Conceitos](conceitos.md), que esta página cita no primeiro uso de cada termo sem repetir a definição. A tabela mostra os blocos da página na ordem em que os assuntos aparecem na aula e a atividade que cada bloco prepara.

| Bloco | Seções | Atividade que o bloco prepara |
| --- | --- | --- |
| Borda e segurança | *Gateway* como borda técnica e segurança na borda | [ODA 07](https://aulas-marco.github.io/odas-arquitetura-software/oda-07/) |
| Limites e local da política | Limite por origem e por consumidor, custo da telemetria e comparação entre *gateway*, BFF, chassi e *sidecar* | [ODA 07](https://aulas-marco.github.io/odas-arquitetura-software/oda-07/) e exercícios [Aplicar](exercicios.md#recomendar-onde-aplicar-a-politica-de-limite-e-correlacao) e [Avaliar](exercicios.md#escolher-uma-politica-de-limite) |
| Resiliência na borda | Balanceamento, verificação de saúde passiva, resposta alternativa e *cache* | [ODA 08](https://aulas-marco.github.io/odas-arquitetura-software/oda-08/) |
| Rastreabilidade | Correlação e rastreamento distribuído | [ODA 08](https://aulas-marco.github.io/odas-arquitetura-software/oda-08/) e exercício [Analisar](exercicios.md#investigar-uma-cadeia-sem-correlacao) |
| Registro de decisão | Registro enxuto de uma política de borda | Exercício [Criar](exercicios.md#propor-o-minimo-de-governanca-para-uma-capacidade-nova) |

Os exemplos usam o caso do módulo, a plataforma de uma rede hospitalar fictícia que atende pacientes de planos de saúde. Quando um médico pede um exame para um paciente de plano, a recepção consulta o serviço de Elegibilidade, que decide se o beneficiário pode usar o plano naquela data. Neste módulo, Elegibilidade recebe chamadas de dois consumidores externos ao serviço, o portal parceiro e o atendimento presencial. O portal parceiro é o sistema de uma empresa que tem contrato com o hospital e consulta a elegibilidade de beneficiários pela API pública. O atendimento presencial é o sistema que a recepção usa nas unidades do hospital para consultar a mesma API.

Os programas citados estão nas pastas `codigo/oda-07` e `codigo/oda-08` do [repositório das ODAs da disciplina](https://github.com/aulas-marco/odas-arquitetura-software), na versão do commit `669d58e`. Os programas da pasta `codigo/oda-07` usam apenas a biblioteca padrão do Python e reproduzem o *gateway*, o chassi e o *sidecar* em processos locais. As saídas desses programas reproduzidas nesta página vêm de execução local com Python 3.13 em 28/11/2026. A pasta `codigo/oda-08` inicia com Docker Compose o Kong 3.9.1 em modo DB-less, duas instâncias de Elegibilidade, o OpenTelemetry Collector e o Jaeger. As saídas dessa pasta vêm da subpasta `capturas`, gravada numa execução real com Docker em 28/11/2026.

## *Gateway* como borda técnica {#gateway-como-borda-tecnica}

O [*API gateway*](conceitos.md#api-gateway-e-agregacao-de-respostas), componente que recebe as chamadas externas antes de qualquer serviço, concentra os controles técnicos que se repetem em várias entradas. Chris Richardson descreve o padrão no catálogo [microservices.io](https://microservices.io/patterns/apigateway.html) como a entrada única pela qual os clientes acessam um conjunto de serviços. A [mediação](conceitos.md#mediacao) feita pelo *gateway* reduz a duplicação desses controles e cria uma superfície em que a política pode ser observada. O serviço continua sendo a autoridade que valida dados, aplica invariantes e decide o estado de negócio.

| Aspecto | Descrição |
| --- | --- |
| Problema tratado | Consumidores diferentes que exigiriam de cada serviço os mesmos controles de entrada |
| Mecanismo | Componente na frente dos serviços que roteia, autentica, limita e registra cada chamada antes de encaminhá-la |
| Custo principal | Um salto de rede a mais, um componente que precisa de alta disponibilidade e o risco de acumular regra de domínio |
| Quando usar | Quando duas ou mais entradas compartilham os mesmos controles técnicos |

A heurística usada no módulo examina a informação de que a regra precisa para ser aplicada. Uma regra pertence ao serviço quando depende do vocabulário, do estado ou das exceções da capacidade, como a regra de que um beneficiário com plano vencido não é elegível. Uma regra é candidata ao *gateway* quando independe do recurso consultado e protege a entrada de vários serviços, como a recusa de chamadas sem credencial.

A heurística exige também atenção à ordem de aplicação dentro do *gateway*, porque o limite por consumidor só pode ser contado depois que a credencial identifica o consumidor. As regras divididas entre os dois lugares precisam ainda de um comportamento de falha declarado. A autenticação feita no *gateway* e a autorização de domínio feita no serviço formam uma única política. O registro dessa política descreve a resposta de cada parte quando ela recusa a chamada ou fica indisponível.

| Regra | Local | Informação de que a regra precisa |
| --- | --- | --- |
| Encaminhar `/hospital/elegibilidades/{id}` sem o prefixo `/hospital` | *Gateway* | Caminho da requisição |
| Recusar chamada sem credencial válida | *Gateway* | Tabela de credenciais ou segredo de verificação do *token* |
| Exigir o escopo `elegibilidade:ler` | *Gateway* | Escopos declarados no *token* |
| Limitar três chamadas por segundo por consumidor | *Gateway* | Identidade do consumidor obtida na autenticação |
| Declarar inelegível o beneficiário com plano vencido | Elegibilidade | Situação do plano no banco do serviço |
| Restringir o portal parceiro aos beneficiários da própria carteira | Elegibilidade | Relação entre consumidor e beneficiário que só o domínio conhece |

A última linha da tabela é um exemplo de autorização de domínio que os programas do módulo não implementam. O método `_decidir` do *gateway* escrito em Python aplica as regras de borda na ordem da tabela, nas linhas 77 a 90 de [`codigo/oda-07/gateway.py`](https://github.com/aulas-marco/odas-arquitetura-software/blob/669d58e/codigo/oda-07/gateway.py#L77-L90).

```python
    def _decidir(self, caminho, cabecalhos, correlacao):
        if not caminho.startswith(PREFIXO + "/elegibilidades/"):
            return 404, {"codigo": "rota_desconhecida"}, {}, None
        try:
            consumidor = self._autenticar({k.lower(): v for k, v in cabecalhos.items()})
        except PermissionError as erro:  # credencial válida, mas sem o escopo
            return 403, {"codigo": str(erro)}, {}, None
        except ErroCredencial as erro:
            return 401, {"codigo": erro.motivo}, {}, None
        espera = self._reservar_cota(consumidor)
        if espera is not None:
            return 429, {"codigo": "limite_excedido"}, {"Retry-After": str(espera)}, consumidor
        status, corpo = self._encaminhar(caminho[len(PREFIXO):], correlacao)
        return status, corpo, {}, consumidor
```

A rota desconhecida recebe `404` antes de qualquer verificação de credencial. A autenticação acontece antes da reserva de cota, porque a cota é contada por consumidor e o consumidor só é conhecido depois da autenticação. O *gateway* devolve o status e o corpo recebidos de Elegibilidade sem interpretá-los, de modo que a regra do plano vencido continua escrita só no serviço.

## Segurança na borda {#seguranca-na-borda}

Na borda, a segurança é dividida entre o *gateway* e o serviço. O *gateway* faz a [autenticação](conceitos.md#autenticacao-e-autorizacao) técnica, que identifica a aplicação consumidora pela credencial apresentada na chamada. O serviço faz a autorização de domínio, que decide se aquele consumidor pode consultar aquele beneficiário. As duas partes têm responsáveis diferentes e recusam a chamada por motivos diferentes, como mostra a Figura 1.

```mermaid
sequenceDiagram
    participant C as Consumidor
    participant G as Gateway
    participant E as Elegibilidade
    C->>G: GET /hospital/elegibilidades/B-002
    alt sem credencial ou credencial inválida
        G-->>C: 401
    else token válido sem o escopo exigido
        G-->>C: 403
    else cota do consumidor esgotada
        G-->>C: 429 com Retry-After
    else credencial, escopo e cota aceitos
        G->>E: GET /elegibilidades/B-002
        E-->>G: 200 com elegivel false e motivo plano_vencido
        G-->>C: 200 com o corpo de Elegibilidade
    end
```

**Texto alternativo:** diagrama de sequência em que o gateway recusa a chamada com 401, 403 ou 429 antes de chegar a Elegibilidade e encaminha ao serviço apenas a chamada aceita nas três verificações.

*Figura 1 — Verificações do gateway antes do encaminhamento a Elegibilidade. Fonte: curso.*

**Leitura textual:** o consumidor envia ao gateway a consulta do beneficiário B-002. O gateway responde 401 quando a credencial falta ou é inválida e responde 403 quando o token é válido sem o escopo exigido. Quando a cota do consumidor está esgotada, o gateway responde 429 com o cabeçalho Retry-After. Somente a chamada aceita nas três verificações chega a Elegibilidade, que responde 200 com o beneficiário inelegível pelo motivo plano vencido. O gateway devolve ao consumidor o status 200 e o motivo plano vencido sem alterar o corpo recebido de Elegibilidade.

### Chave de API e JWT {#chave-de-api-e-jwt}

A chave de API, conhecida como [*API key*](conceitos.md#api-key), é um valor secreto e longo que identifica a aplicação consumidora. O *gateway* confere a chave numa tabela de chaves conhecidas. O [JWT](conceitos.md#jwt-e-assinatura) é um *token* assinado definido na [RFC 7519](https://www.rfc-editor.org/rfc/rfc7519), cujo nome é a sigla de *JSON Web Token*. Ele carrega campos chamados *claims*, como o sujeito no campo `sub` e o instante de expiração no campo `exp`. O *gateway* confere o JWT pela assinatura e pela expiração sem consultar o emissor. Em produção, o JWT de acesso é emitido por um servidor de autorização que segue o [OAuth 2.0](conceitos.md#oauth-20-e-token-de-acesso) da [RFC 6749](https://www.rfc-editor.org/rfc/rfc6749), enquanto o programa do módulo emite os próprios *tokens* para a demonstração.

| Critério | Chave de API | JWT |
| --- | --- | --- |
| O que a credencial identifica | A aplicação consumidora, como o portal parceiro | O sujeito do campo `sub` e as permissões declaradas no *token* |
| Verificação no *gateway* | Consulta à tabela de chaves conhecidas | Conferência da assinatura e do campo `exp` sem consulta ao emissor |
| Validade | Indefinida até a remoção da chave | Limitada pelo campo `exp` |
| Revogação antes do prazo | Imediata com a remoção da chave na configuração | Depende de lista de revogação ou de tempo de vida curto |
| Escopo | Definido na configuração do *gateway* para o consumidor | Declarado no próprio *token* pelo emissor |
| Situação favorável | Integração entre sistemas com poucos consumidores conhecidos | Consumidores com permissões diferentes concedidas por um servidor de autorização |

A função `verificar_jwt` confere o formato do *token*, depois a assinatura e por último a expiração, nas linhas 60 a 72 de [`codigo/oda-07/credenciais.py`](https://github.com/aulas-marco/odas-arquitetura-software/blob/669d58e/codigo/oda-07/credenciais.py#L60-L72).

```python
def verificar_jwt(token, relogio, segredo=SEGREDO_JWT):
    """Devolve os claims (campos do token) ou levanta ErroCredencial."""
    try:
        cabecalho, corpo, assinatura = token.split(".")
        claims = json.loads(_desb64(corpo))
    except (ValueError, UnicodeDecodeError):
        raise ErroCredencial("jwt_malformado")
    esperada = _assinar(f"{cabecalho}.{corpo}", segredo)
    if not hmac.compare_digest(assinatura, esperada):
        raise ErroCredencial("assinatura_invalida")
    if claims["exp"] <= relogio():
        raise ErroCredencial("jwt_expirado")
    return claims
```

A comparação por `hmac.compare_digest` leva o mesmo tempo para qualquer assinatura errada, o que impede que o tempo de resposta revele quantos caracteres da assinatura estavam corretos. O programa usa o algoritmo HS256, em que o emissor e o *gateway* compartilham o mesmo segredo, de modo que quem verifica o *token* também é capaz de emitir um *token* válido. Com assinatura assimétrica, como o RS256 descrito na [RFC 7518](https://www.rfc-editor.org/rfc/rfc7518), o *gateway* verifica o *token* com a chave pública do emissor e não guarda o segredo de emissão.

### Escopo exigido pela rota {#escopo-exigido-pela-rota}

O [escopo](conceitos.md#escopo) é a permissão que o *token* de acesso concede, expressa pelo parâmetro `scope` da RFC 6749. O *gateway* exige o escopo `elegibilidade:ler` para a rota de consulta, como mostra o método `_autenticar` nas linhas 92 a 101 de [`codigo/oda-07/gateway.py`](https://github.com/aulas-marco/odas-arquitetura-software/blob/669d58e/codigo/oda-07/gateway.py#L92-L101).

```python
    def _autenticar(self, cabecalhos):
        if "apikey" in cabecalhos:
            return consumidor_da_chave(cabecalhos["apikey"])
        autorizacao = cabecalhos.get("authorization", "")
        if autorizacao.startswith("Bearer "):
            claims = verificar_jwt(autorizacao[len("Bearer "):], self.relogio)
            if ESCOPO_EXIGIDO not in claims["escopos"]:
                raise PermissionError("escopo_insuficiente")
            return claims["sub"]
        raise ErroCredencial("credencial_ausente")
```

O programa guarda os escopos num campo chamado `escopos`, nome escolhido para o curso. O perfil de JWT para *tokens* de acesso da [RFC 9068](https://www.rfc-editor.org/rfc/rfc9068) usa o campo `scope` para a mesma informação. Um *token* válido sem o escopo exigido recebe `403`, porque o *gateway* sabe quem chamou e recusa a operação pedida. O escopo autoriza a operação sobre a API inteira, enquanto a decisão sobre um beneficiário específico continua sendo autorização de domínio feita por Elegibilidade.

### Códigos 401, 403 e 429 {#codigos-401-403-e-429}

| Status | Situação | Norma | Ação esperada do consumidor |
| --- | --- | --- | --- |
| `401 Unauthorized` | Credencial ausente, inválida ou expirada | [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) | Obter ou renovar a credencial antes de repetir a chamada |
| `403 Forbidden` | Credencial válida sem permissão para a operação | [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) | Pedir a permissão ao responsável pela API, porque a repetição recebe a mesma resposta |
| `429 Too Many Requests` | Cota do consumidor esgotada na janela de contagem | [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585) | Esperar o tempo indicado no cabeçalho `Retry-After` antes de repetir a chamada |

O comando `python demo_autenticacao.py` envia ao *gateway* sete chamadas com credenciais diferentes e imprime a saída abaixo, obtida em execução local na pasta `codigo/oda-07`.

```text
GET /hospital/elegibilidades/{id} pelo gateway
  sem credencial         -> 401 credencial_ausente   X-Correlation-ID=corr-001
  apikey inválida        -> 401 apikey_invalida      X-Correlation-ID=corr-002
  apikey válida, B-001   -> 200 elegível             X-Correlation-ID=corr-003
  apikey válida, B-002   -> 200 plano_vencido        X-Correlation-ID=corr-004
  JWT expirado           -> 401 jwt_expirado         X-Correlation-ID=corr-005
  JWT sem escopo         -> 403 escopo_insuficiente  X-Correlation-ID=corr-006
  JWT válido             -> 200 elegível             X-Correlation-ID=corr-007

chamadas que chegaram a Elegibilidade: 3 de 7
```

Das sete chamadas, apenas três chegaram a Elegibilidade, porque as recusas `401` e `403` acontecem no *gateway*. A chamada com chave válida para o beneficiário B-002 recebe `200` com o motivo `plano_vencido`, que o *gateway* repassa sem conhecer a regra. Cada resposta traz um `X-Correlation-ID` próprio, inclusive as recusas, de modo que uma recusa também pode ser localizada no log do *gateway*.

### TLS mútuo entre serviços {#tls-mutuo-entre-servicos}

As credenciais descritas acima identificam consumidores que chegam pela borda. Nas chamadas entre serviços internos, a identidade de quem chama precisa ser verificada quando a rede interna é compartilhada com outros sistemas ou quando uma auditoria exige provar qual serviço fez cada chamada. O TLS mútuo, conhecido pela sigla [mTLS](conceitos.md#mtls), exige certificado dos dois lados da conexão. A [RFC 8705](https://www.rfc-editor.org/rfc/rfc8705) define o uso do mTLS para autenticar clientes OAuth 2.0 e para vincular o *token* de acesso ao certificado do cliente, de modo que um *token* copiado não é aceito em outra conexão.

O custo do mTLS está na emissão, na rotação e na revogação de certificados para cada instância de serviço. A malha de serviços, conhecida como *service mesh*, automatiza essas tarefas com um *sidecar* ao lado de cada instância e é comparada aos demais locais de política na seção [Local da política](#local-da-politica). Os laboratórios do módulo não usam mTLS, porque os serviços rodam num único computador controlado por uma única equipe e o custo de operar certificados supera o risco tratado nessa situação.

## Limites de tráfego e custo operacional {#limites-seguranca-e-custo-operacional}

O limite de tráfego, conhecido como [*rate limiting*](conceitos.md#limitacao-de-taxa), protege a capacidade do serviço contra um consumidor que envia mais chamadas do que o serviço atende. O limite não decide se o consumidor tem direito ao recurso. A recusa precisa ser explícita, com o status `429` da RFC 6585 e o cabeçalho `Retry-After`, para que o consumidor saiba quanto tempo esperar antes de repetir a chamada.

| Aspecto | Descrição |
| --- | --- |
| Problema tratado | Um consumidor que ocupa a capacidade compartilhada e degrada o atendimento dos demais |
| Mecanismo | Contagem de chamadas por chave de limite numa janela de tempo, com recusa `429` acima da cota |
| Custo principal | Escolha da chave, da janela e do armazenamento dos contadores, além de recusas a chamadas legítimas quando a cota é baixa |
| Quando usar | Quando a capacidade é compartilhada por consumidores com volumes ou contratos diferentes |

### Limite por endereço de origem e limite por consumidor {#limite-por-origem-e-por-consumidor}

A chave do limite define quais chamadas dividem a mesma cota. O limite por endereço de origem conta as chamadas pelo endereço IP que o *gateway* enxerga e funciona sem autenticação. A [Oficina de ferramentas](oficina-de-ferramentas.md) usa essa chave no Kong do laboratório. Quando vários hospitais da rede chegam à internet pelo mesmo *proxy*, o *gateway* enxerga um único endereço para todos eles. Nesse caso, a cota de um hospital é consumida pelas chamadas dos outros hospitais. A [documentação do plugin rate-limiting do Kong](https://developer.konghq.com/plugins/rate-limiting/) registra que o endereço considerado é extraído de cabeçalhos como `X-Real-IP` e `X-Forwarded-For`, conforme a configuração do *gateway*.

O limite por consumidor conta as chamadas pela credencial autenticada. Ele exige que a autenticação aconteça antes da contagem e permite cotas separadas para o portal parceiro e para o atendimento presencial. O capítulo [Handling Overload](https://sre.google/sre-book/handling-overload/) do Google SRE Book descreve cotas por cliente definidas a partir do uso negociado com cada cliente, de modo que o cliente que excede a própria cota não prejudica os demais. A [Política B](exercicios.md#politica-b) do exercício Escolher uma política de limite usa essa chave. Os consumidores que chamam sem credencial ficam fora da cota por consumidor, de modo que a política precisa declarar o tratamento dado a essas chamadas.

O método `_reservar_cota` conta as chamadas de cada consumidor numa janela fixa de um segundo, nas linhas 103 a 112 de [`codigo/oda-07/gateway.py`](https://github.com/aulas-marco/odas-arquitetura-software/blob/669d58e/codigo/oda-07/gateway.py#L103-L112).

```python
    def _reservar_cota(self, consumidor):
        """Janela fixa de 1 s por consumidor. Devolve None se passou, ou os segundos de espera."""
        agora = self.relogio()
        segundo = math.floor(agora)
        with self._trava:
            usadas = self._contagem.get((consumidor, segundo), 0)
            if usadas >= self.limite:
                return max(1, math.ceil(segundo + 1 - agora))
            self._contagem[(consumidor, segundo)] = usadas + 1
        return None
```

O comando `python demo_limite.py` usa um relógio simulado, de modo que as cinco primeiras chamadas acontecem no mesmo segundo sem espera real. A saída abaixo vem de execução local com Python 3.13 em 28/11/2026.

```text
Limite de 3 chamadas por segundo por consumidor
segundo 100, portal-parceiro
  chamada 1                    -> 200
  chamada 2                    -> 200
  chamada 3                    -> 200
  chamada 4                    -> 429  Retry-After=1 s
  chamada 5                    -> 429  Retry-After=1 s
segundo 100, atendimento-presencial
  chamada 1 (cota separada)    -> 200
segundo 101, portal-parceiro
  chamada 1 (cota renovada)    -> 200

chamadas que chegaram a Elegibilidade: 5 de 7
```

O portal parceiro recebe `429` na quarta e na quinta chamada do segundo 100, com `Retry-After` de um segundo. A primeira chamada do atendimento presencial no mesmo segundo recebe `200`, porque a cota dele é separada da cota do portal. No segundo 101, a cota do portal é renovada e a chamada seguinte recebe `200`, de modo que cinco das sete chamadas chegam a Elegibilidade.

A janela fixa admite até seis chamadas num intervalo menor que um segundo quando três delas acontecem no fim de um segundo e as outras três no início do segundo seguinte. O plugin Rate Limiting Advanced do Kong oferece janela deslizante como alternativa à janela fixa. No Kong usado no módulo, a cota por consumidor é declarada nas linhas 38 a 60 de [`codigo/oda-08/kong/kong.yml`](https://github.com/aulas-marco/odas-arquitetura-software/blob/669d58e/codigo/oda-08/kong/kong.yml#L38-L60).

```yaml
# Dois consumidores, cada um com a própria chave (chaves didáticas, não usar fora da ODA).
consumers:
  - username: portal-parceiro
    keyauth_credentials:
      - key: chave-portal-parceiro
  - username: atendimento-presencial
    keyauth_credentials:
      - key: chave-atendimento-presencial

plugins:
  # Autenticação: sem chave válida no cabeçalho apikey, resposta 401.
  - name: key-auth
    config:
      key_names: [apikey]
      hide_credentials: true
  # Cota: 3 requisições por segundo para cada consumidor, contadas localmente no nó.
  - name: rate-limiting
    config:
      second: 3
      policy: local
      limit_by: consumer
      fault_tolerant: false
      hide_client_headers: false
```

O plugin [key-auth](https://developer.konghq.com/plugins/key-auth/) identifica o consumidor pela chave do cabeçalho `apikey` e retira a chave da requisição encaminhada ao serviço quando a opção `hide_credentials` está ativa. O plugin `rate-limiting` usa `limit_by: consumer`, que conta as chamadas por consumidor autenticado. A opção `policy: local` guarda os contadores na memória de cada nó do Kong. A documentação do plugin registra que essa contagem diverge quando o número de nós aumenta sem um balanceador com *hash* consistente na frente deles. Para os casos em que cada transação precisa ser contada com exatidão, a mesma documentação indica as políticas `cluster` e `redis`.

A seção [4] da execução capturada com Docker em 28/11/2026 mostra o efeito dessa configuração no Kong 3.9.1.

```text
[4] Cota de 3 por segundo por consumidor
  portal-parceiro, 6 chamadas: 3 com 200, 3 com 429
  429 traz Retry-After=1, X-RateLimit-Limit-Second=3
  atendimento-presencial em seguida: status 200 (cota separada)
```

Das seis chamadas do portal parceiro, três receberam `429` com `Retry-After` igual a um segundo e com o cabeçalho `X-RateLimit-Limit-Second` informando a cota. A chamada seguinte do atendimento presencial recebeu `200`, com o mesmo comportamento do programa em Python. O script de verificação espera 1,1 segundo antes de cada seção para que a cota por segundo seja renovada, porque um teste de limite precisa declarar a janela e enviar mais chamadas que a cota dentro dela.

A recusa por cota com status `500` impede o consumidor de distinguir excesso de chamadas de falha do serviço. Uma cota abaixo do volume normal do atendimento presencial produz recusas que a recepção percebe como falhas aleatórias da consulta de elegibilidade.

### Custo e risco da telemetria {#custo-e-risco-da-telemetria}

Logs, métricas e *traces* também têm custo de armazenamento e risco de exposição de dados. A política de telemetria define por isso a retenção, a amostragem, o acesso e os campos permitidos em cada sinal. Os programas da pasta `codigo/oda-07` gravam o caminho da requisição com o identificador do beneficiário substituído por `{id}`, de modo que o log não guarda dado de paciente. O laboratório usa `sampling_rate: 1` no plugin `opentelemetry` do Kong, valor que envia ao Collector um *trace* para cada requisição. Em produção, a taxa de amostragem é uma decisão de custo registrada junto com a política de telemetria.

Uma investigação começa pelo `X-Correlation-ID` no log, verifica o aumento de respostas `429` na métrica e abre o *trace* da mesma operação. Esse encadeamento é avaliado junto com o [SLO](conceitos.md#slo-e-orcamento-de-erro) da rota, porque uma rota que cumpre a meta de latência enquanto recusa consumidores legítimos com `429` não atende o objetivo do recurso. O capítulo [Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) do Google SRE Book recomenda escolher indicadores a partir do que os usuários do serviço percebem, o que na consulta de elegibilidade inclui sucesso, disponibilidade e recusas por cota.

## Local da política {#local-da-politica}

A mesma política de correlação e log estruturado pode ser aplicada em lugares diferentes da arquitetura. O [BFF](conceitos.md#backend-for-frontend) é um *gateway* dedicado a um único tipo de cliente, padrão conhecido como *backend for frontend* que Sam Newman discute em *Building Microservices*. O [chassi](conceitos.md#chassi-de-microsservicos) é a biblioteca que o serviço importa para receber prontos os aspectos transversais, padrão que Chris Richardson cataloga como [Microservice Chassis](https://microservices.io/patterns/microservice-chassis.html). O [*sidecar*](conceitos.md#sidecar) é um processo implantado ao lado de cada instância do serviço que intercepta as chamadas sem alterar o código, padrão catalogado como [Sidecar](https://microservices.io/patterns/deployment/sidecar.html) no mesmo catálogo. A [malha de serviços](conceitos.md#service-mesh) é o conjunto desses *sidecars* governado por um plano de controle comum.

| Local | Onde roda | Quem mantém | Como evolui | Risco principal |
| --- | --- | --- | --- | --- |
| *Gateway* | Processo na borda, antes de qualquer serviço | Equipe de plataforma | Uma alteração na configuração vale para todas as rotas na implantação seguinte do *gateway* | Não alcança as chamadas internas que não passam pela borda e acumula regra de domínio quando a fronteira não está declarada |
| BFF | Processo próprio para cada tipo de cliente, como o portal parceiro ou o atendimento presencial | Equipe responsável pelo canal | Acompanha o ritmo de mudança do canal | A mesma política é reimplementada em cada BFF com diferenças entre as implementações |
| Chassi | Dentro do processo de cada serviço, como biblioteca | A equipe de plataforma publica a biblioteca e cada equipe de serviço a atualiza | Cada serviço adota a versão nova no próprio ritmo | Versões diferentes convivem em produção e cada linguagem exige uma biblioteca própria |
| *Sidecar* ou malha de serviços | Processo ao lado de cada instância, fora do código da aplicação | Equipe de plataforma | A configuração muda no plano de controle sem recompilar os serviços | Um processo a mais por instância, latência adicional e instalação que exige janela de manutenção nos serviços |

O exercício [Recomendar onde aplicar a política de limite e correlação](exercicios.md#recomendar-onde-aplicar-a-politica-de-limite-e-correlacao) usa os mesmos quatro locais como alternativas e pede uma recomendação a partir dos fatos da plataforma descrita nele.

### Configuração externalizada e segredos {#configuracao-externalizada-e-segredos}

A [configuração externalizada](conceitos.md#configuracao-externalizada-e-segredo) mantém fora do código os valores que mudam por ambiente, como endereços, limites e taxa de amostragem. No Kong em modo DB-less, a política de borda fica no arquivo `kong.yml`, que é revisado no repositório como os demais artefatos do serviço. Os segredos exigem tratamento adicional, porque o arquivo de configuração é lido por mais pessoas do que as que podem conhecer uma credencial.

Os programas do módulo guardam as chaves de API e o segredo do JWT no próprio código e no `kong.yml`, o que só é aceitável porque os valores são sintéticos e marcados como didáticos. Em produção, esses valores ficam num cofre de segredos ou em variáveis injetadas pela plataforma de implantação, de modo que a configuração versionada guarda apenas a referência a cada segredo.

### Versões diferentes do chassi {#versoes-diferentes-do-chassi}

O chassi escrito em Python tem duas versões. Na versão v2, o campo `correlation_id` do log foi renomeado para `correlacao` e o campo `versao_chassi` foi acrescentado. A função `com_chassi`, nas linhas 37 a 52 de [`codigo/oda-07/chassi.py`](https://github.com/aulas-marco/odas-arquitetura-software/blob/669d58e/codigo/oda-07/chassi.py#L37-L52), envolve o tratamento da requisição do serviço e grava o log conforme a versão.

```python
def com_chassi(versao, servico, gerador, registro):
    """Decorador do tratamento de requisição: tratar(caminho, cabecalhos) -> (status, corpo, cabeçalhos)."""

    def decorador(tratar):
        def envolvido(caminho, cabecalhos):
            correlacao = obter_correlacao(cabecalhos, gerador)
            status, corpo, saida = tratar(caminho, {**cabecalhos, CABECALHO: correlacao})
            base = {"servico": servico, "caminho": caminho_sem_dado_pessoal(caminho), "status": status}
            if versao == CHASSI_V1:
                campos = {**base, "correlation_id": correlacao}
            else:
                campos = {**base, "correlacao": correlacao, "versao_chassi": CHASSI_V2}
            registro.append(linha_de_log(campos))
            return status, corpo, {**saida, CABECALHO: correlacao}
        return envolvido
    return decorador
```

O comando `python demo_local_da_politica.py` envia a requisição com `X-Correlation-ID` igual a `req-42` a quatro locais de aplicação da política. Os locais são o *gateway*, um serviço com o chassi v1, outro serviço com o chassi v2 e um serviço sem biblioteca protegido por *sidecar*. A saída abaixo vem de execução local com Python 3.13 em 28/11/2026.

```text
Mesma requisição, X-Correlation-ID=req-42, uma linha de log por local
  gateway     {"local": "gateway", "correlacao": "req-42", "consumidor": "portal-parceiro", "caminho": "/hospital/elegibilidades/{id}", "status": 200}
  chassi v1   {"servico": "elegibilidade", "caminho": "/elegibilidades/{id}", "status": 200, "correlation_id": "req-42"}
  chassi v2   {"servico": "beneficios", "caminho": "/elegibilidades/{id}", "status": 200, "correlacao": "req-42", "versao_chassi": "v2"}
  sidecar     {"local": "sidecar", "correlacao": "req-42", "caminho": "/elegibilidades/{id}", "status": 200}

Divergência: o chassi v1 grava `correlation_id` e o v2 grava `correlacao`.
Uma busca por um dos nomes encontra só metade dos serviços.
```

As quatro linhas preservam o identificador `req-42`. O chassi v1 grava o identificador no campo `correlation_id` e o chassi v2 grava no campo `correlacao`, de modo que uma consulta ao log por um dos nomes encontra só os serviços que usam aquela versão. O *gateway* e o *sidecar* obtêm o identificador pela função `obter_correlacao` do chassi, nas linhas 19 a 24 de `chassi.py`. Os dois gravam o campo `correlacao` com código próprio. Uma política aplicada por biblioteca exige, portanto, um prazo para que os serviços adotem a versão nova e uma verificação que detecte os serviços que continuam na versão antiga.

## Resiliência na borda {#resiliencia-na-borda}

O *gateway* também aplica [mecanismos de resiliência](conceitos.md#resiliencia-na-borda) entre o consumidor e as instâncias de um serviço. A execução capturada com Docker usa duas instâncias de Elegibilidade, chamadas `a` e `b`, atrás do Kong. A instância que responde informa o próprio nome no cabeçalho `X-Instancia`, definido no arquivo `codigo/oda-08/elegibilidade/app.py`.

### Balanceamento entre instâncias {#balanceamento-entre-instancias}

No Kong, o conjunto de instâncias de um serviço é declarado como *upstream*, entidade que agrupa os destinos possíveis das chamadas. O algoritmo *round-robin* distribui as chamadas entre os *targets*, nome dado a cada instância do *upstream*, em ordem circular. A declaração está nas linhas 4 a 22 de [`codigo/oda-08/kong/kong.yml`](https://github.com/aulas-marco/odas-arquitetura-software/blob/669d58e/codigo/oda-08/kong/kong.yml#L4-L22).

```yaml
# Balanceamento: round-robin entre as duas instâncias de Elegibilidade.
# Healthcheck passivo: o Kong observa as respostas reais e retira o target
# depois de 3 respostas 500 (não há sondagem ativa).
upstreams:
  - name: elegibilidade-upstream
    algorithm: round-robin
    healthchecks:
      passive:
        type: http
        healthy:
          successes: 1
          http_statuses: [200, 404]
        unhealthy:
          http_failures: 3
          http_statuses: [500, 502, 503]
          timeouts: 3
    targets:
      - target: elegibilidade-a:8000
      - target: elegibilidade-b:8000
```

A seção [5] da execução capturada com Docker em 28/11/2026 registra as instâncias que responderam a seis chamadas seguidas do portal parceiro.

```text
[5] Balanceamento round-robin
  instâncias que responderam: ['a', 'b']
```

### Verificação de saúde passiva como disjuntor {#verificacao-de-saude-passiva-como-disjuntor}

A verificação de saúde passiva conta as falhas nas respostas reais que o Kong encaminha e retira o *target* do balanceamento quando a contagem atinge o limite configurado. A [documentação do Kong sobre verificações de saúde e disjuntores](https://developer.konghq.com/gateway/traffic-control/health-checks-circuit-breakers/) chama essa verificação de *circuit breaker*, nome do padrão [disjuntor](conceitos.md#disjuntor-na-borda) descrito por Michael Nygard em *Release It!* e por Martin Fowler no artigo [CircuitBreaker](https://martinfowler.com/bliki/CircuitBreaker.html). A verificação ativa é o mecanismo complementar, que envia requisições periódicas a um endereço de saúde do *target* e gera tráfego próprio para isso.

No trecho do `kong.yml`, três respostas com status `500`, `502` ou `503` marcam o *target* como não saudável. A lista de status saudáveis inclui `404`, porque a resposta para um beneficiário não encontrado é uma resposta válida do domínio, que a instância só produz quando está em funcionamento. A documentação do Kong inclui `429` na lista padrão de status não saudáveis. A lista do laboratório não inclui esse status, porque uma recusa por cota não indica defeito da instância. A Figura 2 mostra a sequência observada quando a instância `b` passa a responder `500`.

```mermaid
sequenceDiagram
    participant C as Consumidor
    participant K as Kong
    participant A as Instância a
    participant B as Instância b
    Note over B: passa a responder 500
    C->>K: chamada encaminhada para b
    K->>B: GET /elegibilidades/B-001
    B-->>K: 500
    K-->>C: 500
    Note over K: falha 1 de 3 registrada para b
    Note over C,B: a sequência se repete até a falha 3 de 3
    Note over K: b retirado do balanceamento
    C->>K: chamadas seguintes
    K->>A: GET /elegibilidades/B-001
    A-->>K: 200
    K-->>C: 200 com X-Instancia a
```

**Texto alternativo:** diagrama de sequência em que a instância b responde 500 a três chamadas encaminhadas pelo Kong, que retira b do balanceamento e passa a encaminhar as chamadas seguintes somente à instância a.

*Figura 2 — Verificação de saúde passiva no Kong com a instância b em falha. Fonte: curso.*

**Leitura textual:** a instância b passa a responder 500. Cada chamada que o Kong encaminha para b volta ao consumidor com status 500 e incrementa o contador de falhas de b, enquanto as chamadas encaminhadas para a continuam respondendo 200. Na terceira falha, o Kong retira b do balanceamento. As chamadas seguintes vão somente para a instância a e recebem 200 com o cabeçalho X-Instancia igual a a.

A seção [6] da execução capturada registra o efeito da falha da instância `b`, que o script provoca pela rota administrativa `POST /falhar` do serviço.

```text
[6] Healthcheck passivo com a instância b falhando
  respostas 500 recebidas até a retirada: 3
  6 chamadas seguintes: status [200], instâncias ['a']
```

O log do Kong na mesma execução, filtrado no arquivo `capturas/08-kong-healthcheck-passivo-log.txt`, registra cada incremento do contador para o *target* `elegibilidade-b`.

```text
kong-1  | 2026/11/28 19:20:21 [warn] 1405#0: *671 [lua] healthcheck.lua:1375: log(): [healthcheck] (0dc6f45b-8f8d-40d2-a504-473544ee190b:elegibilidade-upstream) unhealthy HTTP increment (1/3) for 'elegibilidade-b(172.18.0.5:8000)' while logging request
kong-1  | 2026/11/28 19:20:22 [warn] 1405#0: *673 [lua] healthcheck.lua:1375: log(): [healthcheck] (0dc6f45b-8f8d-40d2-a504-473544ee190b:elegibilidade-upstream) unhealthy HTTP increment (2/3) for 'elegibilidade-b(172.18.0.5:8000)' while logging request
kong-1  | 2026/11/28 19:20:23 [warn] 1405#0: *675 [lua] healthcheck.lua:1375: log(): [healthcheck] (0dc6f45b-8f8d-40d2-a504-473544ee190b:elegibilidade-upstream) unhealthy HTTP increment (3/3) for 'elegibilidade-b(172.18.0.5:8000)' while logging request
```

O consumidor recebeu as três respostas `500` que alimentaram a contagem, de modo que o limite de falhas configurado é também o número de falhas que chegam ao consumidor antes da retirada. Os incrementos `(1/3)`, `(2/3)` e `(3/3)` aparecem no log às 19:20:21, às 19:20:22 e às 19:20:23. Depois da terceira falha, as seis chamadas seguintes foram atendidas apenas pela instância `a`, sempre com status `200`.

A verificação passiva difere do disjuntor de três estados apresentado no [Módulo 3](../modulo-3-servicos/padroes-e-decisoes.md#disjuntor) porque não tem estado meio-aberto. Segundo a documentação do Kong, a verificação passiva só retira *targets* do balanceamento e nunca os devolve automaticamente, de modo que a volta da instância exige a verificação ativa ou uma ação manual. No laboratório, a pilha é derrubada e iniciada de novo antes de cada nova execução do script de verificação.

### Resposta alternativa e cache no gateway {#resposta-alternativa-e-cache-no-gateway}

O *gateway* também é capaz de responder sem consultar o serviço. A resposta alternativa, conhecida como *fallback*, devolve um corpo fixo quando o *upstream* não responde. O [*cache*](conceitos.md#cache-no-gateway) devolve a resposta guardada de uma consulta anterior enquanto o tempo de vida dessa resposta não termina.

Na consulta de elegibilidade, as duas formas têm limites definidos pelo domínio. Uma resposta alternativa que declare o beneficiário elegível permite um exame que o plano depois se recusa a pagar, situação discutida na seção [Resposta alternativa](../modulo-3-servicos/padroes-e-decisoes.md#resposta-alternativa) do Módulo 3. Uma resposta guardada em *cache* por uma hora pode declarar elegível um beneficiário cujo plano venceu nesse intervalo.

Por isso, servir uma elegibilidade guardada exige decisão do dono de Elegibilidade, que define o tempo de vida máximo aceito pelo domínio e a marcação que avisa a recepção de que a resposta não é atual. Sem essa decisão, a resposta da borda à indisponibilidade de Elegibilidade é um `503` explícito, como o serviço de Exames faz no Módulo 3. A configuração do Kong usada no módulo não declara *cache* nem resposta alternativa.

## Correlação e rastreamento distribuído {#correlacao-rastreabilidade-e-rastreamento-distribuido}

O *correlation ID*, ou identificador de correlação usado na [rastreabilidade](conceitos.md#rastreabilidade), é um valor estável da operação usado por pessoas e por ferramentas de log. O consumidor pode enviar o identificador no cabeçalho `X-Correlation-ID`. Quando o consumidor não envia o cabeçalho, a borda gera um UUID, devolve o valor na resposta e propaga o mesmo valor ao serviço. O identificador do paciente não serve como *correlation ID*, porque expõe um dado pessoal em cada log e aumenta a cardinalidade das métricas que usam o identificador como rótulo.

A recomendação [W3C Trace Context](https://www.w3.org/TR/trace-context/) define o cabeçalho `traceparent`, que transporta o [contexto de rastreamento](conceitos.md#traces-e-contexto-de-rastreamento) com o identificador do *trace*, o identificador do *span* pai e os sinalizadores de amostragem. O `traceparent` liga os *spans* de uma execução, enquanto o *correlation ID* serve à busca em log e ao atendimento ao consumidor, por isso os dois identificadores são usados juntos. O Kong propaga o contexto e a aplicação cria um *span* filho. Os dois enviam os *spans* ao OpenTelemetry Collector, que os exporta ao Jaeger, como mostra a Figura 3.

```mermaid
sequenceDiagram
    participant C as Consumidor
    participant K as Kong
    participant E as Elegibilidade
    participant O as OTEL Collector
    participant J as Jaeger
    C->>K: GET + correlation ID + traceparent
    K->>E: rota, cabeçalhos e contexto
    E-->>K: resultado e span filho
    K-->>C: resultado + correlation ID
    K->>O: span do gateway
    E->>O: span do serviço
    O->>J: trace relacionado
```

**Texto alternativo:** diagrama de sequência de uma requisição em que o Kong propaga a correlação e o contexto do trace ao serviço. O Kong e o serviço enviam spans ao Collector, que os exporta ao Jaeger.

*Figura 3 — Correlação e rastreabilidade por trace distribuído. Fonte: curso.*

**Leitura textual:** o consumidor envia ao Kong a chamada com o correlation ID e o traceparent. O Kong encaminha a rota, os cabeçalhos e o contexto a Elegibilidade, que responde e cria um span filho. O Kong devolve o resultado ao consumidor com o correlation ID. O Kong e Elegibilidade enviam os próprios spans ao Collector, que exporta ao Jaeger o trace formado pelos spans dos dois componentes.

O script `verificar_borda.py` gera um `traceparent` com identificador de *trace* aleatório, faz a chamada pelo Kong e consulta o Jaeger pela rota `GET /api/traces/{traceId}` até encontrar os *spans* dos dois serviços. O trecho está nas linhas 103 a 114 de [`codigo/oda-08/verificar_borda.py`](https://github.com/aulas-marco/odas-arquitetura-software/blob/669d58e/codigo/oda-08/verificar_borda.py#L103-L114).

```python
trace_id = secrets.token_hex(16)
traceparent = f"00-{trace_id}-{secrets.token_hex(8)}-01"
status, _, _ = chamar(chave=PORTAL, extra={"traceparent": traceparent})
print(f"  chamada com traceparent: status {status}")
spans = set()
limite = time.time() + 15
while time.time() < limite:
    try:
        with urllib.request.urlopen(JAEGER + trace_id, timeout=5) as r:
            dados = json.loads(r.read())["data"][0]
        spans = {(dados["processes"][s["processID"]]["serviceName"], s["operationName"])
                 for s in dados["spans"]}
```

A seção [7] da execução capturada com Docker em 28/11/2026 lista os *spans* encontrados no Jaeger para o *trace* gerado pelo script.

```text
[7] Rastro distribuído no Jaeger
  chamada com traceparent: status 200
  elegibilidade: GET /elegibilidades/{beneficiario_id}
  elegibilidade: fastapi.dependencies
  elegibilidade: fastapi.endpoint
  elegibilidade: fastapi.serialization
  kong-gateway: kong
```

O *trace* consultado contém um *span* do serviço `kong-gateway` e quatro *spans* do serviço `elegibilidade`. O nome da operação do serviço usa o modelo de rota `/elegibilidades/{beneficiario_id}`, definido nas linhas 45 e 46 de [`codigo/oda-08/elegibilidade/app.py`](https://github.com/aulas-marco/odas-arquitetura-software/blob/669d58e/codigo/oda-08/elegibilidade/app.py#L45-L46). Por isso, o *trace* não guarda o identificador do beneficiário e a mesma rota recebe sempre o mesmo nome de operação. A consulta pelo identificador do *trace* torna a evidência automatizável, porque um script confirma a cadeia entre a configuração declarada e a execução sem depender da interface gráfica do Jaeger.

## Registro de decisão enxuto {#registro-de-decisao-enxuto}

O registro de uma política de borda cabe numa tabela curta, que permite a outra pessoa avaliar a decisão e saber quando revê-la. O quadro abaixo registra a cota por consumidor declarada no Kong usado no módulo.

| Campo | Registro da cota por consumidor |
| --- | --- |
| Contexto | O portal parceiro e o atendimento presencial chamam Elegibilidade pelo mesmo Kong, cada um com chave própria |
| Alternativa considerada | Limite por endereço de origem, como na Oficina de ferramentas, que dá uma única cota a consumidores atrás do mesmo endereço |
| Decisão | Plugin `rate-limiting` com `limit_by: consumer` e `policy: local`, aplicado depois da autenticação pelo plugin `key-auth` |
| Consequência aceita | Os contadores ficam na memória de cada nó do Kong, de modo que a cota só é exata com um único nó |
| Gatilho de revisão | Implantação de um segundo nó do Kong, que exige avaliar as políticas `cluster` e `redis` do plugin |
| Evidência | Seção [4] do script de verificação, com três respostas `429` em seis chamadas seguidas do portal parceiro |

O laboratório da Oficina de ferramentas registra no mesmo formato a decisão de usar o Kong em modo DB-less. A alternativa de configurar o Kong pela API administrativa foi rejeitada porque manteria o estado da política fora do repositório. A consequência aceita é reconstruir e reiniciar o contêiner do Kong depois de cada alteração no `kong.yml`. O gatilho de revisão é a necessidade de alterar a política em várias instâncias do Kong de forma coordenada.
