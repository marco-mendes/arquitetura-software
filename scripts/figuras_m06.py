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

if __name__ == "__main__":
    for nome, fig in FIGURAS.items():
        (DESTINO / f"{nome}.svg").write_text(fig.svg(), encoding="utf-8")
    print(f"{len(FIGURAS)} figuras gravadas em {DESTINO}")
