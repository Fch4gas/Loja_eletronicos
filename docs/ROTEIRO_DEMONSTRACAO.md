# Roteiro da demonstração ao vivo (15 min de exposição + demo)

O objetivo é registrar uma venda pela aplicação JPA e mostrar como ela chega aos modelos estrela e floco com a versão do endereço que valia na hora da venda.

## Antes de começar

Use uma cópia de demonstração da carga inicial, com o OLTP e os dois DWs já carregados. O cliente 1 começa em Lauro de Freitas/BA. No terminal da aplicação, entre em `java`, configure `DB_URL`, `DB_USER` e `DB_PASSWORD` para essa cópia e execute `mvn compile exec:java`. Abra o pgAdmin ou o `psql` no mesmo banco. Para executar os arquivos SQL pelo terminal, use a raiz do projeto como diretório de trabalho.

Anote o nome, o e-mail e o logradouro do cliente para mantê-los ao alterar o endereço. Registre também as contagens antes da venda.

```sql
SELECT nome, email, logradouro, cidade, uf FROM public.pessoa WHERE id = 1;
SELECT (SELECT count(*) FROM public.pedido) AS pedidos_oltp,
       (SELECT count(*) FROM dw_estrela.fato_venda) AS fatos_estrela,
       (SELECT count(*) FROM dw_floco.fato_venda) AS fatos_floco;
```

Na carga inicial há 2.300 pedidos e 3.774 fatos em cada modelo.

## Demonstração pela aplicação

1. No **menu 2 → Atualizar**, selecione o cliente 1. Repita o nome, o e-mail e o logradouro consultados e informe **Recife** e **PE**.
2. **Antes de registrar o pedido**, execute `psql -X -v ON_ERROR_STOP=1 -d ecommerce_bd2 -f etl/carga_incremental.sql` ou abra esse arquivo no pgAdmin. Guarde o ID da execução. Na primeira auditoria, `clientes_versionados = 1` e `inseridos = 0`. A nova vigência começa no momento em que o ETL observa a mudança de endereço.
3. No **menu 4 → Registrar novo pedido**, informe cliente 1, loja 1, um produto diferente, ID do produto 1, quantidade 2 e forma PIX. Anote o ID devolvido pelo menu. Na carga inicial, o bruto é R$ 6.379,80, o desconto PIX é R$ 191,39 e o pagamento é R$ 6.188,41.
4. Execute `etl/carga_incremental.sql` outra vez. Na segunda auditoria, `inseridos = 1` e `clientes_versionados = 0`. Repita a consulta das contagens. Agora há 2.301 pedidos e 3.775 fatos em cada modelo.
5. Execute as consultas abaixo. A venda nova tem cidade RECIFE e UF PE nos dois modelos. As vendas anteriores à mudança continuam associadas a LAURO DE FREITAS/BA. Compare o ID mais recente com o ID do pedido devolvido pelo Java.

```sql
SELECT cidade, uf, validade_inicio, validade_fim, atual
FROM dw_estrela.dim_cliente WHERE cliente_id = 1 ORDER BY validade_inicio;

WITH vendas AS (
    SELECT 'Estrela' AS modelo, f.pedido_id, f.item_pedido_id, f.data_hora, f.quantidade,
           f.valor_liquido, c.cidade, c.uf
    FROM dw_estrela.fato_venda f JOIN dw_estrela.dim_cliente c USING (cliente_sk)
    WHERE c.cliente_id = 1
    UNION ALL
    SELECT 'Floco', f.pedido_id, f.item_pedido_id, f.data_hora, f.quantidade,
           f.valor_liquido, c.cidade, c.uf
    FROM dw_floco.fato_venda f JOIN dw_floco.dim_cliente c USING (cliente_sk)
    WHERE c.cliente_id = 1
), recentes AS (
    SELECT v.*, row_number() OVER (
        PARTITION BY modelo ORDER BY data_hora DESC, item_pedido_id DESC
    ) AS posicao FROM vendas v
)
SELECT modelo, pedido_id, data_hora, quantidade, valor_liquido, cidade, uf
FROM recentes WHERE posicao <= 3 ORDER BY modelo, posicao;
```

6. No **menu 5**, execute as 11 consultas JPQL e as três consultas Criteria.
7. Mostre o *roll-up* e o *pivot* em `olap/consultas_olap.sql` e compare as junções dos dois modelos. Para a mineração, apresente os grupos e as três conclusões de negócio com `resultados/resumo_grupos_kmeans_k3.csv`.

## Plano B para demonstrar o fluxo em SQL

Em uma cópia da carga inicial, execute o arquivo inteiro com o comando abaixo. Ele reproduz a atualização do endereço, a primeira carga incremental, o pedido pago por PIX e a segunda carga. A saída exibe as duas auditorias, as contagens, as vigências e exemplos da venda nova e de uma venda anterior nos dois modelos. [Abrir o SQL da demonstração](../resultados/demo_insercao_para_dw.txt)

```sh
psql -X -v ON_ERROR_STOP=1 -d ecommerce_bd2 -f resultados/demo_insercao_para_dw.txt
```

O arquivo termina com `ROLLBACK` para permitir novos ensaios. As linhas das tabelas voltam ao estado inicial e as sequências podem avançar. Use o ID registrado a cada execução. Na demonstração pela aplicação, os menus confirmam as transações e os dados permanecem na cópia.
