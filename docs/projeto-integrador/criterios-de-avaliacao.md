# Critérios de avaliação

O projeto integrador é avaliado pelo conteúdo do repositório no commit marcado com a tag `entrega-final`. As seis entregas têm o mesmo peso na avaliação. O histórico do repositório tem um peso próprio porque mostra a evolução das decisões ao longo das aulas.

| Critério | Peso |
| --- | ---: |
| Entrega 1 · Estilos arquiteturais | 15% |
| Entrega 2 · APIs | 15% |
| Entrega 3 · Serviços | 15% |
| Entrega 4 · Governança | 15% |
| Entrega 5 · Eventos | 15% |
| Entrega 6 · Nuvem | 15% |
| Repositório e histórico de commits | 10% |

## Julgamento de cada entrega

Cada entrega é julgada pelos quatro aspectos da lista abaixo, aplicados aos arquivos descritos em [Entregas por aula](incrementos.md).

- **Artefatos:** todos os arquivos da entrega existem e respondem à pergunta da aula com os dados do [contexto de comércio eletrônico](contexto-comercio-eletronico.md).
- **Decisão:** o ADR compara alternativas reais pelas mesmas forças e registra consequências favoráveis e desfavoráveis. O ADR também cita o caso real do módulo e define o gatilho de revisão.
- **Prova de conceito:** a POC executa com os comandos do README e a saída registrada em `evidencia.md` corresponde ao cenário pedido.
- **Coerência:** os nomes de capacidades, serviços e eventos são os mesmos das entregas anteriores. As decisões revistas aparecem como ADR novo.

## Julgamento do repositório

O histórico do repositório é julgado pelos quatro aspectos da lista abaixo.

- Cada artefato listado nas entregas tem pelo menos um commit próprio com mensagem no formato da página [Repositório e commits no GitHub](repositorio-github.md).
- As tags `entrega-1` a `entrega-6` e a tag `entrega-final` existem no GitHub.
- O `README.md` da raiz e o índice `adr/README.md` estão atualizados com as seis entregas.
- O repositório é público e não contém segredos, dependências instaladas nem arquivos de compilação.

## Escala de julgamento

- **Atende plenamente:** a ligação entre contexto, decisão, consequência e evidência está explícita e consistente.
- **Atende parcialmente:** a decisão aparece sem a ligação com o contexto, sem a consequência ou sem verificação suficiente.
- **Ainda não atende:** o artefato está ausente, isolado ou contradiz outra entrega sem um ADR que explique a mudança.

A qualidade visual dos diagramas ajuda a leitura do repositório. O julgamento é definido pelo conteúdo arquitetural e pela evidência que o sustenta.
