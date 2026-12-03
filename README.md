Banco de Dados II — Loja de Eletrônicos (Equipe 7) — projeto integrado
Sistema OLTP em JPA/Hibernate → ETL → Data Warehouse (estrela e floco de neve) → OLAP → mineração (K-means).
Domínio: loja de eletrônicos (e-commerce). Fato: item de pedido (granularidade: um item vendido por pedido).
Estrutura
```text
java/                    Etapa 1: projeto Maven (JPA/Hibernate), console, carga de dados
origem/                  oltp\_dados\_iniciais.sql: esquema OLTP + dados (alternativa à carga pelo Java)
sql/                     DDL do DW: modelo\_estrela.sql, modelo\_floco\_neve.sql, staging.sql
etl/                     processo\_etl.sql, scd\_tipo2.sql, carga\_inicial.sql, carga\_incremental.sql
instalar\_pgadmin.sql     Instala tudo do DW (DDL + staging + ETL) e roda a carga inicial
testes/                  validacao.sql, cenarios.sql, contagens.sql
olap/                    consultas\_olap.sql (5 operações x 2 consultas) + scripts Python de execução/tempos
mineracao/               kmeans\_clientes.py, base\_clientes\_kmeans.sql, requirements.txt
diagramas/               01 UML, 02 relacional OLTP, 03 estrela, 04 floco (PNG + SVG) e o gerador
resultados/              Saídas reais das execuções (veja resultados/LEIA-ME.md)
docs/                    Checklist do PDF, roteiro da demonstração, modelos (ata, IA, e-mail ao professor)
```
Como executar (PostgreSQL, banco `ecommerce\_bd2`)
Use um único banco para OLTP e DW: o ETL lê `public.\*` e cria `dw\_estrela`, `dw\_floco` e `staging` ao lado.
```bash
createdb ecommerce\_bd2
```
1. Popular o OLTP — escolha UM caminho (o banco precisa estar vazio):
A (SQL): `psql -d ecommerce\_bd2 -f origem/oltp\_dados\_iniciais.sql`
B (Java): `cd java`, defina `DB\_PASSWORD`, rode `mvn clean compile \&\& mvn exec:java` e use o menu 1.
Os dois geram a mesma massa (mesmo `GeradorDados`, semente fixa): 220 clientes, 100 produtos, 10 categorias,
5 lojas (+5 funcionários), 2.300 pedidos de 01/01/2024 a 31/10/2026.
2. Data Warehouse + ETL inicial: `psql -d ecommerce\_bd2 -f instalar\_pgadmin.sql`
Para atualizar uma instalação anterior, execute apenas `psql -X -v ON\_ERROR\_STOP=1 -d ecommerce\_bd2 -f instalar\_pgadmin.sql` no banco já carregado. O instalador atualiza as funções, normaliza o histórico existente, reconcilia os fatos e valida os dois modelos na mesma transação.
3. Validação: `psql -d ecommerce\_bd2 -f testes/validacao.sql` e `-f testes/cenarios.sql`
(os cenários rodam dentro de uma transação e terminam com ROLLBACK, sem sujar o banco).
4. OLAP:
```bash
pip install -r mineracao/requirements.txt
psql -d ecommerce\_bd2 -f olap/consultas\_olap.sql   # ou abra no pgAdmin
python olap/executar\_olap.py                        # roda tudo e confere estrela x floco
python olap/comparar\_tempos.py 30                   # OLTP x estrela x floco, 30 repetições
```
5. Mineração: `python mineracao/kmeans\_clientes.py` (testa k=2..6 por silhueta; `K=3` força 3 grupos).
6. Demonstração ao vivo: siga `docs/ROTEIRO\_DEMONSTRACAO.md`.
Regras de negócio do ETL (cite no relatório)
Entram na fato os itens de pedidos com status diferente de CANCELADO (venda efetiva ou em andamento).
Textos são padronizados em MAIÚSCULAS sem acento (ex.: `COMPUTACAO`, não `Computacao`).
A dimensão de cliente abre uma versão quando o ETL observa mudança de logradouro, cidade ou UF. Cada fato usa o endereço vigente na data e hora da compra, inclusive em vendas recebidas com atraso.
Carga incremental por assinatura MD5 do item: insere novos, atualiza alterados, remove cancelados/excluídos.
Verificação da entrega
Os menus Java foram executados com Hibernate e PostgreSQL 18.3, usando JDK 25.0.5.1 LTS e Apache Maven 3.9.16. As cargas iniciais por Java e SQL produziram o mesmo conteúdo nas dez tabelas do OLTP. Os resultados e as correções estão no registro de verificação.
Versões: o projeto usa JDK 25, Jakarta Persistence 3.2 e Hibernate 7.4.16 (existe no Maven Central), e não
JPA 2.1 / Hibernate 5.2.10 / JDK 8 do PDF. Confirme com o professor (modelo de mensagem em `docs/MODELOS.md`).
