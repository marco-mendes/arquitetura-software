"""Figuras de arquitetura do Módulo 6 em SVG, no estilo da Figura 11.

Uso: python scripts/figuras_m06.py  (grava os SVGs em docs/assets/images)
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figuras_svg import Figura  # noqa: E402

DESTINO = Path(__file__).resolve().parents[1] / "docs" / "assets" / "images"
FIGURAS: dict[str, Figura] = {}


def figura(nome, *args):
    f = Figura(*args)
    FIGURAS[nome] = f
    return f


# Função disparada por evento
f = figura("m06-funcao-disparada-por-evento", 1500, 700, "Função disparada por evento com fila por consumidor",
           "Da esquerda para a direita, duas origens de evento, o aviso de objeto criado do S3 e o tópico do SNS, alimentam filas do SQS, "
           "uma por consumidor. Cada fila declara uma política de reenvio que leva a mensagem à DLQ depois do limite de recebimentos. "
           "O serviço de funções lê cada fila em lotes, chama a função e apaga a mensagem só quando a função termina sem erro. A função grava "
           "o resultado numa tabela do DynamoDB. Uma chave acima marca o que a equipe declara, como fila, função, lote e limite de "
           "recebimentos. Uma chave abaixo marca o que o provedor executa, como leitura, chamada, remoção e desvio para a DLQ.")
f.cartao(40, 150, 260, 96, "roxo", "bucket", "S3", ["aviso de objeto criado"])
f.cartao(40, 330, 260, 96, "violeta", "topico", "SNS", ["uma cópia por assinatura"])
f.cartao(370, 150, 280, 96, "ciano", "fila", "Fila SQS", ["uma por consumidor"])
f.cartao(370, 330, 280, 96, "ciano", "fila", "Fila SQS", ["política de reenvio"])
f.cartao(370, 480, 280, 80, "cinza", "fila", "DLQ", ["após o limite"])
f.cartao(720, 240, 290, 110, "azulesc", "ciclo", "Serviço de funções", ["lê o lote e chama", "apaga se não houver erro"])
f.cartao(1060, 240, 200, 110, "azul", "lambda", "Função", [])
f.cartao(1300, 240, 180, 110, "verde", "banco", "Tabela", [])
f.seta(304, 198, 366, 198)
f.seta(304, 378, 366, 378)
f.seta(654, 198, 716, 270)
f.seta(654, 378, 716, 320)
f.seta(1014, 295, 1056, 295)
f.seta(1264, 295, 1296, 295)
f.caminho("M510 430 L510 476", cor="#B3261E", tracejada=True)
f.chave(370, 1270, 120, "azul", "Declarado pela equipe: fila, função, tamanho do lote e limite de recebimentos", abaixo=False)
f.chave(370, 1270, 590, "verde", "Executado pelo provedor: leitura, chamada, remoção e desvio para a DLQ")

# Emulador local da AWS
f = figura("m06-emulador-local-da-aws", 1500, 600, "Três ambientes para o mesmo código boto3",
           "No alto, o mesmo código Python com boto3 pode falar com três ambientes. À esquerda, o Moto é uma biblioteca que simula as APIs "
           "dentro do processo, sem conta e sem Docker. Ao centro, o LocalStack roda como contêiner e exige conta registrada e token de "
           "autenticação desde março de 2026. À direita, a conta real da AWS exige credenciais e cobra pelo uso. Sob cada ambiente aparece o "
           "que o teste comprova nele. O Moto comprova o contrato das chamadas, o LocalStack comprova a integração entre serviços num "
           "contêiner e a conta real comprova latência, cotas e permissões.")
f.cartao(560, 40, 380, 96, "violeta", "codigo", "Código Python", ["boto3, as mesmas chamadas"])
cols = [(60, "verde", "codigo", "Moto", ["biblioteca no processo", "sem conta e sem Docker"], "contrato das chamadas"),
        (560, "ciano", "cubo", "LocalStack", ["contêiner Docker", "conta e token desde 2026"], "integração entre serviços"),
        (1060, "cinza", "nuvem", "Conta da AWS", ["credenciais reais", "cobrança pelo uso"], "latência, cotas e permissões")]
for x, cor, icone, nome, linhas, prova in cols:
    f.cartao(x, 250, 380, 110, cor, icone, nome, linhas)
    f.texto(x + 190, 410, "o teste comprova", "r", "middle")
    f.texto(x + 190, 440, prova, "lab", "middle", cor="azul")
f.seta(650, 140, 260, 246)
f.seta(750, 140, 750, 246)
f.seta(850, 140, 1240, 246)
f.texto(750, 540, "As ODAs 11 e 12 usam o Moto, que não exige cadastro em serviço externo.", "s", "middle")

# Elasticidade (Figura 8)
f = figura("m06-elasticidade-dependencias", 1500, 560, "Escala da API limitada por suas dependências",
           "Uma métrica disponível, a utilização de CPU, alimenta o HPA, que mantém entre duas e cinco réplicas com alvo de 70 por cento. "
           "O HPA ajusta o número de réplicas do Deployment, cujos Pods pedem 100m de CPU e 128Mi de memória e têm teto de 250m e 256Mi. "
           "Todas as réplicas usam as mesmas dependências, o banco, a API da operadora e a fila. Uma linha vermelha tracejada indica que, "
           "quando uma dependência satura, o gargalo migra da camada web para ela.")
f.cartao(40, 210, 260, 100, "ciano", "monitor", "Métrica", ["utilização de CPU"])
f.cartao(360, 210, 270, 100, "azulesc", "engrenagem", "HPA", ["2 a 5 réplicas", "alvo de 70%"])
f.cartao(690, 210, 270, 100, "azul", "documento", "Deployment", ["pede 100m e 128Mi", "teto de 250m e 256Mi"])
f.fronteira(1020, 60, 210, 420, "azul", "Réplicas", fundo="#F2F6FE")
for i in range(3):
    f.cartao(1040, 110 + i * 115, 170, 90, "azul", "cubo", "Pod", [])
f.seta(304, 260, 356, 260)
f.seta(634, 260, 686, 260)
f.seta(964, 260, 1016, 260)
f.cartao(1270, 120, 215, 90, "verde", "banco", "Banco", [])
f.cartao(1270, 235, 215, 90, "violeta", "nuvem", "Operadora", [])
f.cartao(1270, 350, 215, 90, "ciano", "fila", "Fila", [])
for y in (165, 280, 395):
    f.seta(1234, y, 1266, y)
f.caminho("M1375 444 C 1375 520, 1125 520, 1125 484", cor="#B3261E", tracejada=True)
f.texto(1250, 540, "uma dependência saturada vira o novo gargalo", "r", "middle", cor="vermelho")

# Resiliência, rollout e rollback
f = figura("m06-rollout-rollback", 1500, 600, "Atualização bloqueada e rollback para a revisão saudável",
           "Na revisão 1, dois Pods com a imagem hospital-api:1.0.0 atendem o Service. A troca de imagem para uma tag inexistente cria um "
           "Pod novo, que fica em ImagePullBackOff e nunca passa na readiness. Como maxUnavailable é zero, os dois Pods antigos continuam "
           "atendendo durante o incidente inteiro. O rollout status expira, e o rollout undo volta o Deployment à revisão 1. Um quadro abaixo "
           "lista o que o rollback não desfaz, como migrações de banco, mensagens publicadas e chamadas a integrações externas.")
f.fronteira(40, 40, 400, 380, "verde", "Revisão 1 · atendendo", fundo="#F3FBF9")
f.cartao(70, 100, 340, 92, "azul", "cubo", "Pod", ["hospital-api:1.0.0"], mono=True)
f.cartao(70, 220, 340, 92, "azul", "cubo", "Pod", ["hospital-api:1.0.0"], mono=True)
f.texto(240, 380, "maxUnavailable: 0 mantém os dois no ar", "r", "middle")
f.cartao(530, 100, 380, 110, "violeta", "codigo", "kubectl set image", ["tag inexistente"])
f.cartao(530, 260, 380, 110, "cinza", "cubo", "Pod novo", ["ImagePullBackOff", "readiness nunca passa"])
f.seta(720, 214, 720, 256)
f.cartao(1000, 100, 460, 110, "azulesc", "monitor", "rollout status", ["expira depois do prazo"])
f.cartao(1000, 260, 460, 110, "verde", "ciclo", "rollout undo", ["volta à revisão 1"])
f.seta(914, 155, 996, 155)
f.seta(1230, 214, 1230, 256)
f.caminho("M1230 374 L1230 410 L240 410 L240 424", cor="#2D6CDF")
f.fronteira(40, 470, 1420, 100, "vermelho", "O rollback não desfaz", fundo="#FDF4F3")
f.texto(60, 540, "migrações de banco já aplicadas, mensagens já publicadas e chamadas já feitas a integrações externas", "s")

# Estratégia de entrega e IaC
f = figura("m06-estrategia-de-entrega", 1500, 720, "Push e pull na entrega e a ferramenta de cada momento",
           "No alto, dois modelos de entrega. No push, a esteira de CI aplica o manifesto no cluster com uma credencial de escrita guardada "
           "na esteira. No pull, chamado de GitOps, a esteira grava o manifesto no repositório e um agente dentro do cluster lê o repositório "
           "e aplica a mudança. Embaixo, três momentos do ciclo de vida com a ferramenta típica de cada um. O Terraform provisiona rede, banco "
           "e cluster no Day 0. O Ansible prepara as máquinas fora do cluster do Day 1 em diante. O Argo CD mantém as aplicações iguais ao "
           "repositório de forma contínua.")
f.fronteira(30, 30, 700, 360, "azul", "Push · a esteira aplica", fundo="#F2F6FE")
f.cartao(60, 120, 280, 96, "azul", "ciclo", "Esteira de CI", ["credencial de escrita"])
f.cartao(420, 120, 280, 96, "ciano", "cubo", "Cluster", ["recebe o manifesto"])
f.seta(344, 168, 416, 168, "aplica", 380, 156)
f.texto(380, 300, "rollback: executar a esteira com o digest anterior", "r", "middle")
f.fronteira(770, 30, 700, 360, "verde", "Pull · GitOps", fundo="#F3FBF9")
f.cartao(800, 90, 280, 96, "azul", "ciclo", "Esteira de CI", ["grava o manifesto"])
f.cartao(1160, 90, 280, 96, "violeta", "documento", "Repositório", ["estado desejado"])
f.cartao(1160, 250, 280, 96, "ciano", "cubo", "Cluster", ["agente lê e aplica"])
f.seta(1084, 138, 1156, 138)
f.seta(1300, 246, 1300, 190, "lê", 1312, 222, "start")
f.texto(980, 300, "rollback: reverter o commit", "r", "middle")
f.texto(980, 320, "do manifesto", "r", "middle")
f.cartao(30, 470, 450, 110, "roxo", "servidor", "Terraform · Day 0", ["provisiona rede, banco e cluster"])
f.cartao(525, 470, 450, 110, "verde", "engrenagem", "Ansible · Day 1", ["prepara máquinas fora do cluster"])
f.cartao(1020, 470, 450, 110, "azulesc", "ciclo", "Argo CD · contínuo", ["mantém as aplicações iguais", "ao repositório"])
f.seta(484, 525, 521, 525)
f.seta(979, 525, 1016, 525)
f.chave(30, 1470, 610, "cinza", "Ferramenta de infraestrutura como código por momento do ciclo de vida")

# Os seis Rs
f = figura("m06-seis-rs", 1500, 600, "Os seis Rs da modernização ordenados pelo esforço",
           "Seis cartões em ordem crescente de esforço sobre a aplicação. Retain mantém como está e Retire desativa a aplicação, e os dois "
           "formam o grupo de quem decide não migrar. Rehost move sem alterar código e Replatform troca a plataforma com mudança mínima, e os "
           "dois formam o grupo de mover. Refactor altera o código sem mudar o comportamento externo e Rebuild recomeça a aplicação, e os dois "
           "formam o grupo de transformar. Uma seta na base indica que esforço e mudança crescem da esquerda para a direita.")
rs = [("cinza", "documento", "Retain", ["manter, por ora"]), ("cinza", "servidor", "Retire", ["desativar"]),
      ("ciano", "nuvem", "Rehost", ["mover sem alterar"]), ("azul", "engrenagem", "Replatform", ["trocar a plataforma"]),
      ("violeta", "codigo", "Refactor", ["alterar o código"]), ("roxo", "cubo", "Rebuild", ["recomeçar"])]
for i, (cor, icone, nome, linhas) in enumerate(rs):
    x = 40 + i * 240
    f.cartao(x, 230 - i * 22, 220, 100, cor, icone, nome, linhas)
f.chave(40, 500, 160, "cinza", "Não migrar", abaixo=False)
f.chave(520, 980, 116, "azul", "Mover", abaixo=False)
f.chave(1000, 1460, 72, "roxo", "Transformar", abaixo=False)
f.seta(40, 470, 1450, 470)
f.texto(745, 505, "esforço e mudança na aplicação crescem da esquerda para a direita", "r", "middle")

# Plataforma hospitalar na AWS (Exemplo arquitetural)
f = figura("m06-plataforma-hospitalar-aws", 1600, 900, "A plataforma hospitalar implantada na AWS",
           "Três consumidores, o portal do paciente, o sistema da recepção e o portal parceiro, chegam ao gateway de API, que aplica "
           "autenticação, limite e correlação como no Módulo 4. Numa região da AWS escolhida pela residência dos dados, um cluster "
           "Kubernetes gerenciado em duas zonas executa Elegibilidade, Exames e Resultados como contêineres. Elegibilidade consulta a "
           "operadora do plano com prazo e disjuntor, como no Módulo 3, e cada serviço tem o próprio banco PostgreSQL gerenciado, com "
           "réplica em outra zona. O laboratório entrega o resultado a Resultados, que guarda o laudo no S3 e publica o fato num tópico do "
           "SNS. O tópico copia o fato para as filas de Faturamento e de Notificação, cada uma ligada à própria função, que grava numa "
           "tabela do DynamoDB, como nos Módulos 5 e na ODA 12. Parâmetros e segredos ficam no Parameter Store e no Secrets Manager, "
           "como na ODA 11. Cada cartão indica o módulo ou a ODA em que a peça foi estudada.")
f.cartao(30, 150, 250, 86, "violeta", "monitor", "Paciente", ["portal"])
f.cartao(30, 260, 250, 86, "violeta", "monitor", "Recepção", ["atendimento"])
f.cartao(30, 370, 250, 86, "violeta", "monitor", "Parceiro", ["portal da empresa"])
f.fronteira(320, 30, 1000, 840, "roxo", "Região da AWS escolhida pela residência dos dados", fundo="#FBF8FE")
f.cartao(350, 90, 260, 110, "cinza", "chave", "Configuração", ["Parameter Store e", "Secrets Manager · ODA 11"])
f.cartao(350, 240, 260, 110, "azulesc", "engrenagem", "Gateway de API", ["autenticação e limite", "Módulo 4"])
f.cartao(350, 400, 260, 110, "roxo", "bucket", "S3", ["laudos", "ODA 11"])
for y in (193, 303, 413):
    f.seta(284, y, 346, 295)
f.fronteira(650, 80, 640, 440, "azul", "Cluster Kubernetes gerenciado · duas zonas", fundo="#F2F6FE")
f.cartao(675, 130, 280, 96, "azul", "cubo", "Elegibilidade", ["Módulos 2 a 4 · ODA 13"])
f.cartao(675, 250, 280, 96, "azul", "cubo", "Exames", ["Módulo 3"])
f.cartao(675, 390, 280, 96, "azul", "cubo", "Resultados", ["Módulo 5"])
f.cartao(985, 250, 280, 96, "verde", "banco", "PostgreSQL", ["um banco por serviço", "réplica em outra zona"])
f.seta(614, 280, 671, 178)
f.seta(614, 300, 671, 298)
f.seta(815, 254, 815, 230, "consulta", 827, 246, "start")
f.seta(959, 298, 981, 298)
f.seta(959, 205, 1000, 246)
f.seta(671, 438, 614, 455)
f.seta(959, 172, 1356, 185, "prazo e disjuntor", 1160, 166)
f.fronteira(350, 575, 940, 280, "verde", "", fundo="#F3FBF9")
f.texto(1268, 605, "Mensageria e dados gerenciados", "lab", "end", cor="verde")
f.cartao(370, 685, 220, 90, "violeta", "topico", "SNS", ["fato publicado"])
f.cartao(630, 625, 260, 90, "ciano", "fila", "SQS Faturamento", ["ODA 12"])
f.cartao(630, 745, 260, 90, "ciano", "fila", "SQS Notificação", ["ODA 12"])
f.cartao(925, 625, 150, 90, "azul", "lambda", "Função", [])
f.cartao(925, 745, 150, 90, "azul", "lambda", "Função", [])
f.cartao(1095, 675, 185, 110, "verde", "banco", "DynamoDB", [])
f.caminho("M780 490 L780 548 L480 548 L480 681")
f.texto(620, 540, "publica o fato", "r", "middle")
f.seta(594, 715, 626, 670)
f.seta(594, 745, 626, 790)
f.seta(894, 670, 921, 670)
f.seta(894, 790, 921, 790)
f.seta(1079, 670, 1091, 705)
f.seta(1079, 790, 1091, 755)
f.cartao(1360, 130, 220, 110, "cinza", "nuvem", "Operadora", ["externa"])
f.cartao(1360, 390, 220, 110, "cinza", "nuvem", "Laboratório", ["externo"])
f.seta(1356, 445, 959, 438, "entrega o resultado", 1160, 430)

# Elegibilidade no cluster (Figura 9)
f = figura("m06-elegibilidade-no-cluster", 1500, 560, "Encaminhamento local até as réplicas da API de elegibilidade",
           "O cliente usa apenas o endereço 127.0.0.1:18080 do computador. O kind liga essa porta à porta 30080 do nó, onde o Service "
           "hospital-api escuta e seleciona os Pods pelo rótulo app igual a hospital-api. Dois Pods atendem na porta 8000 e respondem às "
           "verificações /health/ready e /health/live. O Deployment mantém as duas réplicas, e o namespace hospital delimita os recursos "
           "da oficina.")
f.cartao(30, 220, 250, 100, "violeta", "monitor", "Cliente", ["127.0.0.1:18080"], mono=True)
f.fronteira(320, 40, 1150, 490, "ciano", "Nó do kind · porta 30080", fundo="#F4FAFC")
f.fronteira(360, 100, 1080, 400, "verde", "Namespace hospital", fundo="#F3FBF9")
f.cartao(400, 220, 290, 100, "verde", "topico", "Service", ["seleciona app=hospital-api"])
f.cartao(780, 150, 300, 100, "azul", "cubo", "Pod A", ["porta 8000"])
f.cartao(780, 300, 300, 100, "azul", "cubo", "Pod B", ["porta 8000"])
f.cartao(1140, 150, 270, 100, "cinza", "monitor", "/health/ready", ["recebe tráfego?"], mono=True)
f.cartao(1140, 300, 270, 100, "cinza", "monitor", "/health/live", ["processo vivo?"], mono=True)
f.cartao(780, 420, 300, 70, "azulesc", "documento", "Deployment", ["mantém 2 réplicas"])
f.seta(284, 270, 396, 270)
f.seta(694, 255, 776, 205)
f.seta(694, 285, 776, 345)
f.seta(1084, 200, 1136, 200)
f.seta(1084, 350, 1136, 350)
f.seta(930, 416, 930, 404, tracejada=True)

# Estado declarado (índice do módulo, Figura 5)
f = figura("m06-estado-declarado", 1500, 480, "Estado declarado da API de elegibilidade no laboratório local",
           "Clientes chegam ao Service hospital-api, que só encaminha tráfego aos Pods prontos. O Deployment mantém duas réplicas e "
           "conduz as atualizações. O HPA pode ajustar a quantidade de réplicas entre duas e cinco quando o cluster fornece a métrica "
           "de utilização, e a linha tracejada indica que essa métrica pode estar ausente num kind básico.")
f.cartao(30, 170, 260, 100, "violeta", "monitor", "Cliente", ["portal ou integração"])
f.cartao(370, 170, 290, 100, "verde", "topico", "Service", ["hospital-api"], mono=True)
f.cartao(760, 80, 290, 100, "azul", "cubo", "Pod pronto", ["réplica 1"])
f.cartao(760, 260, 290, 100, "azul", "cubo", "Pod pronto", ["réplica 2"])
f.cartao(1150, 80, 320, 100, "azulesc", "documento", "Deployment", ["2 réplicas e atualização"])
f.cartao(1150, 260, 320, 100, "cinza", "engrenagem", "HPA", ["2 a 5 réplicas"])
f.seta(294, 220, 366, 220)
f.seta(664, 205, 756, 135)
f.seta(664, 235, 756, 305)
f.seta(1146, 130, 1054, 130, "mantém", 1100, 118)
f.seta(1146, 280, 1054, 170, tracejada=True)
f.texto(1310, 400, "mede utilização, se houver métrica", "r", "middle")
f.caminho("M1310 364 L1310 384", tracejada=True)

# Diagnóstico do pico (Estudo de caso)
f = figura("m06-diagnostico-pico", 1500, 620, "Diagnóstico da lentidão na janela de agendamento",
           "Na segunda-feira às 7h, o pico de consultas de elegibilidade produz respostas lentas. Três sinais levam a três hipóteses. "
           "CPU dos Pods baixa com o tempo de resposta da operadora em alta aponta para a dependência externa, e a ação é proteger a "
           "chamada com prazo, disjuntor e fila. CPU dos Pods no limite com a operadora folgada aponta para falta de réplicas, e a ação é "
           "escalar horizontalmente com o HPA. Sessão perdida ao trocar de réplica aponta para estado na memória, e a ação é levar o estado "
           "para fora da réplica antes de escalar.")
f.cartao(560, 30, 380, 100, "violeta", "monitor", "Segunda-feira, 7h", ["respostas lentas na janela"])
hip = [(30, "ciano", "monitor", "CPU baixa", ["operadora lenta"], "azul", "engrenagem", "Proteger a chamada", ["prazo, disjuntor e fila"]),
       (530, "ciano", "monitor", "CPU no limite", ["operadora folgada"], "verde", "cubo", "Escalar réplicas", ["HPA com métrica verificada"]),
       (1030, "ciano", "monitor", "Sessão perdida", ["ao trocar de réplica"], "roxo", "banco", "Estado fora da réplica", ["antes de escalar"])]
for x, c1, i1, t1, l1, c2, i2, t2, l2 in hip:
    f.cartao(x, 220, 440, 100, c1, i1, t1, l1)
    f.cartao(x, 420, 440, 100, c2, i2, t2, l2)
    f.seta(x + 220, 324, x + 220, 416)
f.seta(650, 134, 250, 216)
f.seta(750, 134, 750, 216)
f.seta(850, 134, 1250, 216)
f.texto(750, 580, "Cada hipótese se confirma com carga sintética antes da mudança.", "r", "middle")

if __name__ == "__main__":
    for nome, fig in FIGURAS.items():
        (DESTINO / f"{nome}.svg").write_text(fig.svg(), encoding="utf-8")
    print(f"{len(FIGURAS)} figuras gravadas em {DESTINO}")
