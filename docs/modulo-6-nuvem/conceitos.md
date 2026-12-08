# Conceitos: serviço, responsabilidade e execução

## Nuvem como modelo operacional

Nuvem oferece recursos de computação que podem ser provisionados e medidos como serviço. O benefício arquitetural está em diminuir o tempo e o custo de obter capacidade, desde que a equipe consiga descrevê-la, controlá-la e recuperá-la. Uma máquina virtual criada em minutos ainda exige imagem, acesso, atualização e monitoramento. Um banco gerenciado reduz tarefas de operação do motor, mas não decide retenção, modelo de dados ou quem pode consultar um resultado.

A maneira mais direta de enxergar a diferença entre os modelos é empilhar as camadas de um sistema e perguntar, para cada uma, quem a opera.

![Pilha de nove camadas, da rede à aplicação, com as faixas de responsabilidade de IaaS, PaaS, SaaS e on-premise marcadas à esquerda e à direita.](https://github.com/user-attachments/assets/5cc37b22-7a21-450d-bddc-4a95e6202a10)

*Figura 11 — Onde termina a responsabilidade do provedor em cada modelo de serviço. Fonte: curso.*

**Leitura textual da figura:** nove camadas aparecem empilhadas, de baixo para cima: rede, armazenamento, servidores, virtualização, sistemas operacionais, middleware, ambiente de execução de aplicações, dados e aplicação. Três colchetes marcam até onde vai a gestão do provedor em cada modelo. A infraestrutura gerida em nuvem cobre as quatro camadas de baixo, da rede à virtualização, que é o alcance de IaaS. A plataforma gerida em nuvem sobe até o ambiente de execução, incorporando sistemas operacionais e middleware, que é o alcance de PaaS. O software gerido em nuvem cobre a pilha inteira, incluindo dados e aplicação, que é o alcance de SaaS. Um quarto colchete, à direita, marca o auto-hospedado, ou on-premise, em que a organização responde por todas as nove camadas.

### Os quatro modelos de serviço

**On-premise (auto-hospedado).** A organização mantém a infraestrutura em instalações próprias ou sob contrato dedicado e assume, em maior grau, espaço, hardware, capacidade e operação.

- *O que a organização opera:* as nove camadas da figura, da rede à aplicação.
- *Exemplos gerais:* um servidor de arquivos num data center próprio, um ERP instalado em máquinas da empresa, um banco relacional mantido pela equipe de infraestrutura.
- *Quando faz sentido:* restrição de residência de dados, exigência de latência muito baixa até um equipamento local, ou investimento em hardware que ainda não se pagou.
- *O que não desaparece:* automação, observabilidade e recuperação continuam sendo trabalho da equipe.

**IaaS (Infrastructure as a Service).** O provedor opera os elementos básicos e entrega capacidade virtualizada sob demanda.

- *O que o provedor opera:* rede, armazenamento, servidores e virtualização.
- *O que a organização opera:* sistema operacional, middleware, ambiente de execução, aplicação e dados.
- *Exemplos gerais:* Amazon EC2, Google Compute Engine, máquinas virtuais do Azure.
- *Quando faz sentido:* a equipe precisa escolher a versão do sistema operacional, instalar agentes próprios ou controlar regras de rede.

**PaaS (Platform as a Service).** O provedor sobe mais um degrau e passa a operar também o ambiente onde a aplicação executa.

- *O que o provedor opera:* tudo de IaaS mais sistema operacional, middleware e ambiente de execução.
- *O que a organização opera:* aplicação e dados.
- *Exemplos gerais:* Google App Engine, AWS Elastic Beanstalk, Azure App Services.
- *Quando faz sentido:* o contrato de implantação da aplicação cabe no que a plataforma aceita, e a equipe quer deixar de cuidar de host.

**SaaS (Software as a Service).** O produto chega pronto e é consumido por configuração e integração.

- *O que o provedor opera:* a pilha inteira, incluindo a própria aplicação.
- *O que a organização opera:* configuração, integração e a classificação dos dados que envia.
- *Exemplos gerais:* Google Workspace, Microsoft 365, Salesforce.
- *Quando faz sentido:* a capacidade não é diferencial competitivo e um contrato bem lido resolve.

Nomear o produto não classifica a solução, porque o mesmo fornecedor costuma vender ofertas nas três faixas. Os modelos também coexistem: uma organização pode comprar uma agenda como SaaS, executar sua própria aplicação em PaaS e manter um banco legado em IaaS.

| Camada | IaaS | PaaS | SaaS | Decisão que continua interna |
| --- | --- | --- | --- | --- |
| Hardware e rede física | provedor | provedor | provedor | critérios de uso e conectividade |
| Sistema operacional e runtime | equipe, em geral | provedor | provedor | versão suportada e exposição |
| Aplicação e configuração | equipe | equipe | configuração do cliente | contrato, testes e acesso |
| Dados e classificação | equipe | equipe | equipe usuária | finalidade, retenção e autorização |

Esta tabela é uma simplificação intencional: contratos variam. **Responsabilidade compartilhada** significa ler limites concretos. O provedor pode responder por uma zona física. A organização responde por credenciais, configuração pública acidental, dados enviados ao SaaS e requisitos de continuidade. Delegar uma tarefa não elimina a obrigação de verificar que ela é executada.

A mesma pilha, lida pelos atributos que costumam decidir a escolha, mostra por que nenhum modelo domina os demais.

| Característica | IaaS | PaaS | SaaS | On-premise |
| --- | --- | --- | --- | --- |
| Gestão pelo usuário | sistema operacional, middleware e aplicações | aplicação e dados | apenas uso do software | a pilha inteira |
| Flexibilidade | alta | média | baixa | muito alta |
| Manutenção | média | baixa | nenhuma | alta |
| Custo inicial | médio | baixo | nenhum | alto |
| Controle | alto | médio | baixo | total |

A nuvem oferece escala e custo inicial menor com menos manutenção. O on-premise oferece controle e personalização maiores, ao preço de equipe especializada e investimento em data center próprio. Modelos híbridos combinam os dois, e a escolha depende das restrições concretas de dados, latência e capacidade da organização.

### Serviços gerenciados e funções {#servicos-gerenciados-e-funcoes}

Entre o PaaS e o SaaS fica a forma de consumo mais comum numa nuvem pública: o **serviço gerenciado**. A equipe não instala o banco, a fila nem o armazenamento de arquivos. Ela cria um recurso pela API do provedor, como um bucket do Amazon S3, uma tabela do Amazon DynamoDB ou uma fila do Amazon SQS, e passa a usá-lo pela mesma API. O provedor responde pelo disco, pela réplica, pela atualização do software e pela capacidade. A equipe continua respondendo pela configuração de acesso, pela classificação dos dados, pela política de retenção e pelo custo de cada chamada.

Uma **função** é a unidade de execução desse modelo, chamada em inglês de *Function as a Service*. A equipe entrega só o código de um tratador, como `lambda_handler(event, context)` no AWS Lambda, e declara qual evento o aciona: um arquivo novo no bucket, uma mensagem na fila ou uma mensagem num tópico do Amazon SNS. O provedor cria a execução quando o evento chega e cobra pelo tempo usado. Não existe réplica ociosa para pagar, e também não existe processo vivo para guardar estado entre duas chamadas, o que leva o estado para um serviço gerenciado.

![Cinco cartões ligados por setas: Resultados, bucket S3, fila SQS, função registrar_laudo e tabela DynamoDB, com chaves que separam o que a equipe opera do que o provedor opera.](../assets/images/m06-funcao-disparada-por-laudo.svg)

*Figura 21 — Um laudo enviado aciona uma função sem chamada direta. Fonte: curso.*

**Leitura textual da figura:** Resultados envia o laudo E-101 ao bucket `hospital-laudos` do S3, que publica um aviso de objeto criado na fila `laudos-recebidos` do SQS. O gatilho do serviço de funções entrega o aviso à função `registrar_laudo`, que grava o laudo na tabela `controle-laudos` do DynamoDB. Uma chave sob bucket, fila, função e tabela indica que o provedor opera disco, réplica, atualização e capacidade, e as chaves acima marcam Resultados e o código da função como responsabilidade da equipe.

As ODAs 11 e 12 exercitam esses serviços com o [Moto](https://docs.getmoto.org/), uma biblioteca Python de código aberto que simula as APIs da AWS dentro do próprio processo. O código usa a biblioteca `boto3` como faria na AWS, sem conta na nuvem e sem Docker. A simulação reproduz o contrato das APIs e não reproduz latência, limites de cota nem o custo de cada chamada.

## Região, zona e fronteiras de falha

Uma **região** é uma área geográfica ou administrativa onde um provedor oferece recursos. Uma **zona** é uma unidade de isolamento dentro dela. Os nomes e garantias dependem do provedor, portanto não se deve inferir que “duas zonas” resolvem qualquer indisponibilidade. Separar réplicas entre zonas pode reduzir impacto de uma falha local, mas banco, fila, DNS, identidade e operação de deploy continuam sendo dependências a analisar.

Escolher uma região é decidir sobre latência, residência de dados, contratos e caminho de recuperação. Escolher uma zona é decidir sobre domínio de falha. Uma réplica extra no mesmo nó protege contra a queda de um processo e deixa o serviço exposto à perda do nó. Um plano honesto declara o cenário: duas réplicas em nós distintos, com anti-affinity se necessário, dados replicados com recuperação testada e procedimentos escritos para indisponibilidade regional. A arquitetura não deveria esconder essas condições atrás de “multi-AZ”.

![Uma região tracejada contém as zonas A e B, cada uma com um nó e uma réplica da API, ligadas por linhas tracejadas a um cartão de dados com política própria.](../assets/images/m06-regiao-zonas-dados.svg)

*Figura 6 — Réplicas entre domínios de falha e dados com política independente. Fonte: curso.*

**Leitura textual da figura:** uma região, escolhida por latência, residência de dados e contrato, contém duas zonas. Cada zona é um domínio de falha isolado, com um nó próprio e uma réplica da API `hospital-api`. As duas réplicas usam um cartão de dados com replicação e restauração de política própria. A nota final lembra que colocar réplicas em zonas diferentes reduz um domínio de falha da execução e não torna os dados resilientes, porque o banco tem testes próprios.

## Contêiner, imagem e orquestração

Os modelos de serviço respondem quem opera cada camada. Falta responder como a camada de aplicação, que fica com a equipe em IaaS e em PaaS, é empacotada e executada. É aí que entram contêiner e orquestração, e os dois resolvem problemas diferentes.

O contêiner resolve o empacotamento. Ele fixa, num artefato só, a fronteira entre a aplicação e as camadas de baixo da Figura 11. A orquestração resolve a operação. Ela automatiza, sobre um conjunto de máquinas, o trabalho manual que sobra para quem contrata IaaS, e é também o mecanismo que coloca réplicas em zonas diferentes, como a Figura 6 mostrou.

### Imagem e contêiner

Uma **imagem** de contêiner empacota filesystem, dependências e metadados imutáveis identificados por tag ou digest. Um **contêiner** é uma execução dessa imagem, isolada em processos e recursos do host. Ele não é uma máquina virtual completa e compartilha o kernel do host. Portabilidade significa que a imagem reduz diferenças de empacotamento. Diferença de CPU, política de rede, permissões e serviço externo continuam por conta de quem implanta.

Contêinerização é uma forma leve de virtualização. A comparação com a máquina virtual explica de onde vem essa leveza.

![Duas pilhas lado a lado: implantação baseada em máquinas virtuais, com um sistema operacional por VM sobre um hipervisor, e implantação baseada em contêineres, com um único sistema operacional sob o motor de contêineres.](https://github.com/user-attachments/assets/7603b818-4a70-42cb-8f24-73926590f0c0)

*Figura 12 — O que cada contêiner deixa de carregar em relação a uma máquina virtual. Fonte: curso.*

**Leitura textual da figura:** à esquerda, a implantação baseada em máquinas virtuais mostra três VMs sobre uma camada de virtualização com hipervisor, que por sua vez está sobre a infraestrutura de servidores, armazenamento e rede. Cada VM carrega sua própria aplicação, suas dependências de execução e um sistema operacional completo. À direita, a implantação baseada em contêineres mostra três contêineres sobre um motor de contêineres, um único sistema operacional e a mesma infraestrutura. Cada contêiner carrega aplicação e dependências de execução, sem sistema operacional próprio. A diferença entre as duas pilhas está nas três cópias de sistema operacional que desaparecem à direita.

As duas pilhas da Figura 12 são um recorte das camadas da Figura 11. A virtualização com hipervisor é a camada que o provedor opera em IaaS. O motor de contêineres fica acima dela, entre o sistema operacional e a aplicação.

O hipervisor aloca recursos de hardware para cada instância e entrega isolamento forte, ao custo de memória e processamento. O motor de contêineres, como o Docker, executa processos isolados sobre um kernel compartilhado. Daí vêm as propriedades que levam a arquitetura a preferir contêineres em muitos cenários: consumo menor de recursos, inicialização em segundos, replicação barata e execução de várias aplicações na mesma máquina sem interferência. A portabilidade entra na mesma lista, com a ressalva já registrada acima.

Essas propriedades explicam a adoção da tecnologia em três contextos. No desenvolvimento, replicar um ambiente de teste passa a exigir apenas o download de uma imagem. Na nuvem, microsserviços precisam de unidades de implantação independentes e substituíveis. Na computação de borda, o recurso disponível no dispositivo raramente comporta uma VM.

### Docker em três comandos

**Docker** é o motor de contêineres mais difundido. Três comandos bastam para ver a distinção entre imagem e contêiner funcionando. O exemplo usa o servidor web Nginx, que é a imagem pública mais comum em demonstrações.

```sh
docker pull nginx:1.27
docker run --name web -d -p 8080:80 nginx:1.27
docker ps
```

O primeiro comando baixa a imagem e a guarda na máquina. Ele não executa nada. O segundo cria um contêiner a partir dessa imagem, com o nome `web`, em segundo plano, e liga a porta 8080 da máquina à porta 80 de dentro do contêiner. O terceiro lista o que está em execução. Executar `docker run` de novo, com outro nome, cria um segundo contêiner a partir da mesma imagem, o que torna visível a relação de um para muitos entre as duas coisas.

### Da execução isolada à orquestração

O Docker sozinho executa contêineres numa máquina. Ele não decide em qual máquina de um conjunto o contêiner deve rodar, não recria o que morreu e não reparte tráfego entre réplicas. Esse é o trabalho do orquestrador.

**Orquestração** é a automação de cinco responsabilidades que não se sustentam à mão quando há muitos contêineres: distribuir os contêineres entre máquinas, aumentar ou reduzir instâncias conforme a demanda, repartir a carga entre as réplicas, monitorar e reiniciar o que falhou e repartir recursos entre os nós de um cluster. **Kubernetes** é o orquestrador dominante. Ele declara o estado desejado, e seus controladores trabalham para aproximar o estado atual. Um Deployment cria ReplicaSets e permite atualização gradual. Um Service oferece um nome estável e seleciona Pods por rótulo. O orquestrador pode reiniciar um processo, mas não corrige uma regra de negócio nem descobre por conta própria uma imagem inadequada.

A divisão de trabalho é essa. Docker constrói, envia e executa contêineres individuais. Kubernetes gerencia escala e disponibilidade de muitos contêineres em um ambiente distribuído. Usar Docker sem orquestrador é comum em desenvolvimento. Usar Kubernetes sem entender a imagem que ele executa costuma terminar em incidente.

### Kubernetes em um manifesto

O equivalente ao `docker run` acima, em Kubernetes, é declarar o estado desejado num arquivo e entregá-lo ao cluster. O manifesto abaixo pede três réplicas do mesmo Nginx.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: web
          image: nginx:1.27
          ports:
            - containerPort: 80
```

```sh
kubectl apply -f web.yaml
kubectl get pods
kubectl scale deployment web --replicas=5
```

### O estado futuro desejado

A diferença de natureza está no verbo. `docker run` é uma ordem, executada uma vez. `kubectl apply` registra uma intenção, e o cluster passa a persegui-la. Apagar um Pod à mão faz o controlador criar outro, porque o estado declarado continua pedindo três. Mudar `--replicas` para cinco altera o número desejado, e o controlador cria os dois contêineres que faltam.

Essa intenção declarada tem nome: **estado futuro desejado**. Em vez de descrever a sequência de passos que leva o sistema de onde ele está para onde se quer que ele fique, descreve-se apenas o destino. Um agente compara continuamente o destino declarado com o estado observado e executa o que faltar para fechar a diferença. O nome desse laço é **reconciliação**. Com ele, a tarefa de operação consiste em manter correto o arquivo que declara o destino, e o agente executa os procedimentos necessários.

Três consequências arquiteturais decorrem disso. O estado desejado vira artefato versionado, revisável em pull request como qualquer código. A diferença entre o que foi declarado e o que existe passa a ser mensurável, e ganha o nome de desvio, ou *drift*. E a recuperação de uma alteração manual deixa de depender de alguém lembrar do que fez, porque o agente a desfaz sozinho na próxima comparação.

![O estado desejado e o estado atual são lidos por um controlador, que cria ou remove réplicas, e as duas ações voltam a alterar o estado atual.](../assets/images/m06-reconciliacao.svg)

*Figura 17 — O laço de reconciliação que sustenta a orquestração. Fonte: curso.*

**Leitura textual da figura:** o estado desejado, declarado em arquivo, e o estado atual, observado no cluster, chegam a um controlador que os compara. Quando falta réplica, o controlador cria uma. Quando sobra, remove uma. Os dois resultados voltam a alimentar o estado atual, fechando um laço que se repete continuamente. Nenhuma seta parte do controlador para o estado desejado, porque ele nunca altera a intenção declarada.

### Prontidão e vitalidade

Duas verificações diferentes decidem o que o orquestrador faz com uma réplica. Readiness pergunta “esta instância deve receber tráfego agora?”. Liveness pergunta “o processo continua vivo o bastante para ser reiniciado se travar?”. Separar os dois endpoints, por convenção `/health/ready` e `/health/live`, preserva essa semântica.

A separação tem consequência prática. Uma liveness que dependa de banco ou serviço remoto transforma uma falha compartilhada em reinício coletivo, justamente quando a dependência precisa estabilizar. A dependência externa pertence à readiness, ou a uma resposta degradada, conforme o contrato do serviço.

## Entrega contínua de contêineres {#entrega-continua-de-conteineres}

Entre a alteração de uma linha de código e a réplica nova atendendo pacientes há uma sequência de passos: compilar, testar, empacotar, publicar, declarar a versão nova e trocar as réplicas. Feita à mão, essa sequência produz o incidente do [estudo de caso](estudo-de-caso.md#incidente-de-atualizacao), em que uma tag inexistente chegou ao cluster. Três práticas automatizam trechos diferentes dela.

A **integração contínua** compila e testa cada mudança assim que ela entra no repositório e termina num artefato testado. A **entrega contínua** mantém cada artefato aprovado pronto para chegar à produção por um caminho automatizado e repetível, com a última aprovação ainda feita por uma pessoa. A **implantação contínua** retira essa aprovação, e toda mudança que passa nas verificações chega à produção.

Com contêineres, o artefato é a imagem, e quatro propriedades sustentam o processo. A imagem é construída uma vez e promovida sem nova compilação de homologação para produção, como pede o fator 5 dos [doze fatores](padroes-e-decisoes.md#os-doze-fatores). Ela fica guardada num **registro de imagens**, como o Amazon ECR ou o GitHub Container Registry, e é identificada pelo **digest**, o resumo criptográfico do conteúdo, porque uma tag como `1.0.0` pode passar a apontar para outra imagem e o digest não. O estado desejado, com o digest em uso, fica versionado num repositório de manifestos. Cada troca termina com verificação, em que o rollout espera a readiness das réplicas novas e a equipe confere os indicadores do serviço.

![Sete etapas em duas fileiras: commit, esteira de CI, registro de imagens e repositório de manifestos em cima, e sincronização, cluster e verificação embaixo, com uma seta vermelha tracejada de rollback voltando ao repositório.](../assets/images/m06-entrega-continua-conteineres.svg)

*Figura 22 — Entrega contínua de contêineres do commit ao cluster. Fonte: curso.*

**Leitura textual da figura:** na fileira de cima, um commit com código e `Dockerfile` dispara a esteira de CI, que testa e compila a imagem e a publica uma única vez no registro de imagens, identificada por digest. A chave sobre essas três etapas marca a integração contínua. O repositório de manifestos recebe o `deployment.yaml` com o novo digest. Na fileira de baixo, da direita para a esquerda, o agente de sincronização compara e aplica o manifesto, o cluster faz o rollout gradual com readiness e a verificação confere o rollout e o SLO. Uma seta vermelha tracejada volta da verificação ao repositório e indica que o rollback reverte o commit do manifesto para o digest anterior.

A aplicação no cluster admite dois modelos. No modelo **push**, a própria esteira de CI aplica o manifesto no cluster com uma credencial de escrita. No modelo **pull**, também chamado de **GitOps**, um agente dentro do cluster, como o Argo CD, lê o repositório e aplica o que mudou, o que repete o laço da Figura 17 com o estado desejado guardado fora do cluster. Nos dois modelos o rollback deixa de ser um comando digitado no terminal e passa a ser uma mudança registrada no repositório, revisável como qualquer outra. A [ODA 13](https://aulas-marco.github.io/odas-arquitetura-software/oda-13/) executa à mão as etapas da figura, com `docker build`, `kind load`, `kubectl set image` e `kubectl rollout undo`, para que fique visível o que a esteira automatiza.

## Infraestrutura como código {#infraestrutura-como-codigo}

O Kubernetes reconcilia o que executa dentro do cluster e não cria a rede, as sub-redes, o banco gerenciado nem as máquinas virtuais onde o cluster vive. A **infraestrutura como código** estende o estado desejado a essas camadas: a infraestrutura é descrita em arquivos versionados, e uma ferramenta lê os arquivos e cria, altera ou remove os recursos. Três distinções organizam o assunto, e as ferramentas mais citadas servem de exemplo para cada uma.

### Declarativo e procedural {#declarativo-e-procedural}

Uma descrição **declarativa** informa o destino, e a ferramenta deduz os passos e a ordem. Uma descrição **procedural** informa os passos na ordem em que serão executados. O Terraform é declarativo. O arquivo abaixo, escrito na linguagem HCL, declara a máquina antes do grupo de segurança que ela usa, e o grupo é criado primeiro porque a referência `aws_security_group.web.id` estabelece a dependência.

```terraform
resource "aws_instance" "web" {
  ami                    = var.ami_id
  instance_type          = "t3.micro"
  vpc_security_group_ids = [aws_security_group.web.id]
}

resource "aws_security_group" "web" {
  name = "web"
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
```

O Ansible combina os dois estilos. As tarefas de um playbook executam de cima para baixo, o que o torna procedural na ordem, e cada tarefa informa o estado a alcançar, como `state: present`, o que o torna declarativo na intenção. Rodar o playbook de novo não reinstala nada, propriedade chamada de idempotência.

```yaml
- name: Preparar os servidores web
  hosts: web
  become: true
  tasks:
    - name: Instalar o Nginx
      ansible.builtin.apt:
        name: nginx
        state: present
    - name: Garantir o serviço em execução
      ansible.builtin.service:
        name: nginx
        state: started
        enabled: true
```

### Estado registrado e desvio {#estado-registrado-e-desvio}

Para comparar o declarado com o existente, a ferramenta precisa saber o que já criou. O Terraform guarda esse mapa num **arquivo de estado**, de modo que `terraform plan` mostra a diferença antes de mudar qualquer recurso e `terraform destroy` remove os recursos na ordem inversa das dependências. A diferença entre o declarado e o existente se chama **desvio**, ou *drift*, e costuma nascer de uma alteração manual no console do provedor. O Ansible não guarda estado e a cada execução visita as máquinas do inventário, por isso retirar uma máquina do inventário só faz o Ansible deixar de visitá-la, sem desfazer o que instalou. No GitOps, o repositório faz o papel do estado registrado, e o Argo CD marca a aplicação como `OutOfSync` quando o cluster diverge dele.

### Momento do ciclo de vida {#momento-do-ciclo-de-vida}

A terceira distinção é o momento em que a ferramenta atua. O **provisionamento**, chamado de Day 0, cria a infraestrutura básica, como rede, banco gerenciado e cluster. A **configuração**, do Day 1 em diante, prepara o que roda dentro das máquinas: pacotes, arquivos e serviços. A **sincronização contínua** mantém as aplicações do cluster iguais ao repositório depois da implantação. O objeto abaixo informa ao Argo CD onde está o estado desejado da aplicação `web`, e as chaves de `syncPolicy` decidem se ele corrige o desvio sozinho.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: web
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/exemplo/manifestos.git
    targetRevision: main
    path: web
  destination:
    server: https://kubernetes.default.svc
    namespace: web
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

Com `selfHeal: true`, uma alteração feita direto no cluster dura até a próxima comparação. Com `prune: true`, apagar um manifesto do repositório apaga o recurso correspondente. A escolha da ferramenta para cada momento está em [Estratégia de entrega e infraestrutura como código](padroes-e-decisoes.md#estrategia-de-entrega-e-infraestrutura-como-codigo).

## Vocabulário de revisão

Ao ver uma proposta, pergunte: qual camada é IaaS, PaaS ou SaaS? Quem atualiza o runtime? Em qual região estão dados e recuperação? Que falha uma zona diferente reduz? A imagem tem versão reprodutível? Onde está escrito o estado futuro desejado, e quem o revisa antes de valer? Qual digest está em produção, e qual commit o colocou lá? Qual rótulo liga Service a Pod? O que readiness protege e o que liveness deve evitar? Se as respostas não aparecem em configuração, contrato e evidência, a nuvem ainda é apenas uma intenção.
