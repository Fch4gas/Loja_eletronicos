# Checklist do PDF × estado do projeto

Legenda: ✅ pronto no pacote · 🔧 a equipe precisa executar/decidir · ✍️ a equipe precisa produzir

## Etapa 1 — OLTP (JPA/Hibernate)
| Requisito | Estado |
|---|---|
| Maven + `persistence.xml` | ✅ (versões diferentes do PDF: 🔧 confirmar com o professor) |
| ≥ 8 entidades; OneToOne, bidirecional, N:N (ItemPedido) | ✅ 10 entidades |
| Herança, `@Embeddable`, `@Enumerated`, `java.time` | ✅ Pessoa→Cliente/Funcionario (JOINED), Endereco, 3 enums, LocalDateTime |
| `GenericDAO<T, ID>` com transação | ✅ |
| 10 JPQL (join, JOIN FETCH, GROUP BY/HAVING, subconsulta, nomeados, paginação) + 2 `@NamedQuery` | ✅ 11 JPQL |
| 3 Criteria (1 com filtros dinâmicos) | ✅ |
| Carga: ≥200 clientes, ≥100 itens, 5 lojas, ≥2.000 vendas, ≥2 anos | ✅ 220 / 100 / 5 / 2.300 / 2024–2026 |
| Interface com CRUD de ≥ 2 entidades | ✅ console: clientes, produtos (+ pedidos) |
| **Execução integrada** (`mvn clean compile`, menus 1–5) | ✅ Verificada com Hibernate e PostgreSQL 18.3. [Registro da execução](../CORRECOES_REALIZADAS.md) |

## Etapa 2 — DW, ETL, OLAP, mineração
| Requisito | Estado |
|---|---|
| Granularidade definida; estrela (≥3 medidas, ≥4 dimensões, Tempo completa) | ✅ item de pedido; 4 medidas; 4 dimensões |
| Floco de neve normalizando ≥ 2 dimensões; esquemas separados do OLTP | ✅ Produto→Categoria→Departamento, Loja→Cidade→Estado |
| DDL de cada modelo | ✅ `sql/` |
| Diagramas: UML, relacional, estrela, floco | ✅ `diagramas/` |
| ETL: staging, dim. Tempo, SK, nulos, padronização, medidas derivadas, incremental, SCD2 | ✅ |
| Contagens antes/depois para provar a carga | ✅ `resultados/etl_execucoes_e_contagens.txt` (🔧 regerar na sua máquina) |
| OLAP: 2 consultas × 5 operações; `GROUP BY ROLLUP` (CUBE é opcional no PDF) | ✅ (a consulta 4.1 estava retornando 0 linhas; corrigida) |
| Comparar tempo OLTP × estrela × floco | ✅ script com 30 repetições (🔧 rodar na máquina da equipe) |
| Mineração: preparação, parâmetros, resultado, ≥ 3 conclusões de negócio | ✅ script e saídas · ✍️ escrever as conclusões (relatório) |

## Entregáveis administrativos
| Item | Estado |
|---|---|
| Relatório técnico PDF (12–20 págs, ABNT, ≥ 6 refs, 13 questões respondidas) | ✍️ (a ser redigido a partir deste pacote) |
| Declaração de uso de IA no relatório | ✍️ modelo em `docs/MODELOS.md` |
| Slides (20 min: 15 + 5 de arguição) | ✍️ |
| Ata de participação assinada pelos 5 | ✍️ modelo em `docs/MODELOS.md` |
| Repositório Git com commits de **todos** os integrantes | 🔧 (o histórico é evidência de participação individual) |
| Aprovação do professor para JPA 3.2 / Hibernate 7.4 / JDK 25 | 🔧 modelo de mensagem em `docs/MODELOS.md` |
