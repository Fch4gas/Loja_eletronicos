# O que foi corrigido, o que foi criado e o que ainda é com a equipe

## Retificação
Na análise anterior apontei um "erro grave" na tag `<n>` do `pom.xml`. **Isso estava errado**: o `pom.xml` original
usa `<name>` e é um XML válido (confirmei). Foi leitura equivocada minha; nada precisou ser corrigido ali.

## Bugs reais encontrados (executando o SQL num PostgreSQL 16) e corrigidos
| # | Problema | Correção |
|---|---|---|
| 1 | **OLAP 4.1 (dice) retornava 0 linhas**: o ETL grava departamentos em MAIÚSCULAS sem acento, e o filtro usava `'Informatica'`, `'Eletronicos'`… | Filtro passou a usar `'COMPUTACAO'`, `'TELEFONIA'` (estrela e floco), com comentário explicando |
| 2 | **Nome do banco inconsistente**: Java usava `ecommerce_bd2`; SQL/Python usavam `ecommerce_bd2_entrega2`; o ETL lê `public.*`, então os dois precisam estar no mesmo banco | Tudo unificado em `ecommerce_bd2`; `JpaUtil` agora tem esse banco como padrão |
| 3 | `JpaUtil` usava chaves específicas do Hibernate (`hibernate.connection.*`) | Passou a usar as chaves padrão JPA `jakarta.persistence.jdbc.*` (valem em qualquer provedor) |
| 4 | Pasta `olap/` citada nos READMEs mas inexistente; README integrado dizia que o Java não estava incluso | Estrutura única e README novo na raiz |
| 5 | Medição de tempo com um único `EXPLAIN ANALYZE` (ruidoso) e sem checar se os 3 modelos respondem o mesmo | `olap/comparar_tempos.py`: aquecimento + 30 repetições + verificação de equivalência |
| 6 | K-means com k=3 fixo e sem justificativa | Silhueta para k=2..6; resultado: **k=2 é o melhor estatisticamente (0,636)** e k=3 (0,420) é usado para segmentação de negócio. Os dois ficam salvos |

## Melhorias de qualidade dos dados (preocupação "dados realistas")
Novo `GeradorDados` (Java puro, semente fixa): nomes/endereços/e-mails brasileiros (domínios `example.*`), CPFs sintéticos
com dígito válido, marcas fictícias, preços terminando em ,90, sazonalidade (Dia das Mães, Black Friday, Natal),
crescimento anual, 3 perfis de cliente, descontos (PIX 3%, Black Friday 10%), status coerentes com a idade do pedido
e 4 produtos sem venda. Efeito na mineração: 30 clientes "alto valor" (14%) respondem por **48% do faturamento**, sinal
que a carga uniforme anterior não tinha. `CargaDadosService` agora persiste essa massa; `ExportadorSql` gera o mesmo
conteúdo como INSERTs (`origem/oltp_dados_iniciais.sql`, que substitui o dump anterior).

## Criado
Diagramas (UML, relacional, estrela, floco; PNG+SVG), `resultados/` com saídas reais, `olap/executar_olap.py`,
roteiro da demonstração, checklist do PDF, modelos (ata, declaração de IA, e-mail ao professor).

## Verificação integrada de 30/11/2026

O projeto compilou com **JDK 25.0.5.1 LTS** e **Apache Maven 3.9.16**. Os testes usaram Hibernate ORM 7.4.16.Final, Jakarta Persistence 3.2 e PostgreSQL 18.3 no Windows. A instalação por SQL e a carga pelo menu 1 do Java produziram as mesmas linhas e valores nas dez tabelas do OLTP.

| Correção nos arquivos originais | Resultado verificado |
|---|---|
| Contagem de pedidos no menu 5 | A Criteria 03 mostrou **836 pedidos entregues** entre 884 pedidos de 2025, igual à contagem do PostgreSQL. Uma entrega inserida no último microssegundo de 31/12 entrou na contagem. Outra, à meia-noite de 01/01/2026, ficou no ano seguinte. |
| Desconto PIX no menu 4 | Duas unidades de R$ 3.189,90 geraram R$ 6.379,80 de bruto, **R$ 191,39 de desconto** e **R$ 6.188,41** no pagamento e nos dois DWs. O desconto de 3% é arredondado por item do pedido. A mesma compra no cartão totalizou R$ 6.379,80. |
| Endereço na data da venda | A carga passou a consultar a vigência do endereço pelo instante da compra. Uma venda de 21/05/2025 que a versão anterior tinha vinculado a Recife voltou a **Lauro de Freitas** nos dois modelos durante a atualização. Também passaram os casos de mudança só do logradouro e de venda no instante exato em que começa a nova vigência. |
| Departamentos com acentos | Após trocar a grafia de `Computacao` para `Computação`, a consulta OLAP 4.1 continuou somando **R$ 3.524.168,56** para o departamento nos dois modelos. Grafias equivalentes de um endereço não criaram uma versão extra do cliente. |

No teste da instalação anterior, o instalador reparou o fato incorreto durante a primeira execução. Na segunda, a auditoria registrou zero inserções, atualizações, remoções e clientes versionados. A validação e os cenários também passaram em bases UTF8, WIN1252 e LATIN1. Para atualizar um banco já carregado, execute somente `psql -X -v ON_ERROR_STOP=1 -d ecommerce_bd2 -f instalar_pgadmin.sql`.

### Carga, demonstração e análises

| Momento | Pedidos no OLTP | Itens de origem | Itens em cada DW | Unidades em cada DW | Líquido no OLTP e em cada DW |
|---|---:|---:|---:|---:|---:|
| Carga inicial | 2.300 | 4.039 | 3.774 | 4.616 | R$ 11.335.248,28 |
| Após o pedido PIX do menu 4 | 2.301 | 4.040 | 3.775 | 4.618 | R$ 11.341.436,69 |

- A carga inicial contém 220 clientes, 100 produtos, dez categorias, cinco lojas e cinco funcionários. As consultas de validação reconciliaram itens, chaves e medidas entre a origem e os DWs. Os testes incrementais também passaram para alteração de quantidade, cancelamento, exclusão e reexecução sem mudanças.
- O cadastro, a consulta, a edição e a exclusão de cliente e produto funcionaram nos menus. No roteiro atualizado, o primeiro ETL registrou a mudança do cliente para Recife. O segundo recebeu a venda PIX. O arquivo original da demonstração contém os comandos SQL, a saída de referência e o `ROLLBACK` para repetir o ensaio. [Roteiro de demonstração](docs/ROTEIRO_DEMONSTRACAO.md)
- As 11 consultas JPQL e as três Criteria executaram. As dez comparações OLAP entre estrela e floco retornaram resultados iguais. A comparação de desempenho confirmou os mesmos 30 totais anuais por categoria nos três modelos antes de medir 30 execuções por modelo.
- O K-means classificou 219 clientes com compras elegíveis nos dois modos. A carga inicial reproduziu os grupos de referência e escolheu k=2 com silhueta 0,6362. Após a venda PIX, o gasto dos clientes classificados somou R$ 11.341.436,69, igual ao DW.
- Os quatro diagramas foram regenerados na verificação. Nós, rótulos e relações dos SVG coincidiram com os arquivos entregues.

## Não resolvido (decisão ou trabalho da equipe)
1. **Versões do PDF** (JPA 2.1 / Hibernate 5.2.10 / JDK 8 / Eclipse Neon) × versões modernas do projeto: peçam aprovação (modelo em `docs/MODELOS.md`) ou me peçam o *port*, que é trabalho considerável (records, `toList()`, `isBlank()`, `javax`).
2. Git com commits de todos, slides, ata assinada, nomes/IA no relatório.
3. O relatório teórico (posso redigir a partir deste pacote).
4. Regra do ETL a justificar: pedidos CRIADO/PAGO/ENVIADO (ainda não entregues) entram como venda; só CANCELADO fica de fora.
