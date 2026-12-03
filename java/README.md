# Banco de Dados II — Loja de Eletrônicos (E-commerce)

**Escopo desta pasta:** a **Etapa 1 — Sistema OLTP com JPA/Hibernate** (seção 4.2 do trabalho). O Data Warehouse, ETL, OLAP e mineração estão nas outras pastas do projeto integrado (veja o `README.md` da raiz).

## Tecnologias

- **JDK 25 LTS**
- **Jakarta Persistence 3.2** (API JPA, pacote `jakarta.persistence`)
- **Hibernate ORM 7.4.16.Final** (implementação JPA, versão estável de 15/11/2026)
- **PostgreSQL 18** (o mesmo banco poderá ser empregado na etapa 2)
- **Apache Maven 3.9.16** na verificação com JDK 25.0.5.1 LTS
- **Driver PostgreSQL 42.7.14**: dependência `runtime` utilizada **internamente** pelo Hibernate. Não existe código usando `java.sql.Connection`, `PreparedStatement`, `ResultSet`, `DriverManager` nem SQL nativo nas rotinas CRUD.

**Observação técnica:** um provedor JPA relacional precisa de um mecanismo de conexão com o PostgreSQL. O driver de banco **não transforma o código em JDBC puro**: todas as entidades, transações, consultas e operações CRUD da aplicação são executadas por JPA. O endereço de conexão usa o protocolo `jdbc:postgresql:` exigido pelo driver.

## Requisitos do enunciado — cobertura

| Requisito da seção 4.2 | Implementação |
|---|---|
| Projeto Maven + `persistence.xml` | `pom.xml` e `src/main/resources/META-INF/persistence.xml` |
| Pelo menos 8 entidades | 10: Pessoa, Cliente, Funcionario, PerfilCliente, Loja, Categoria, Produto, Pedido, ItemPedido, Pagamento |
| `@OneToOne` | Cliente ↔ PerfilCliente; Pedido → Pagamento |
| `@OneToMany`/`@ManyToOne` bidirecional | Pedido ↔ ItemPedido, Categoria ↔ Produto, Cliente ↔ Pedido |
| Muitos-para-muitos ou entidade de associação | Pedido ↔ Produto, por meio de ItemPedido |
| Herança `@Inheritance` | Pessoa → Cliente / Funcionario (`JOINED`) |
| `@Embeddable` | Endereco |
| `@Enumerated` | StatusPedido, FormaPagamento, CanalVenda |
| `java.time` | `LocalDateTime` em pedido e pagamento |
| DAO genérico, CRUD, transações | `GenericDAO<T, ID>`, `JpaGenericRepository<T>`, `TransacaoJpa` |
| 10 consultas JPQL; 2 NamedQuery | **11** em `RelatorioRepository`, duas declaradas nas entidades |
| 3 consultas Criteria API | `ConsultaCriteriaRepository` (filtros dinâmicos em clientes) |
| Carga realista e multianual | 220 clientes, 100 produtos, 5 lojas e 2.300 pedidos entre 2024–2026 |
| Interface simples demonstrando dois CRUDs | Menus de console: clientes e produtos, além de pedidos |

## Estrutura dos pacotes

```text
br.edu.bd2.ecommerce
├── Main.java                    # Ponto de entrada
├── config/
│   ├── JpaUtil.java             # Fabrica do EntityManager
│   └── TransacaoJpa.java        # Execucao transacional, rollback
├── model/
│   ├── Pessoa, Cliente, Funcionario, PerfilCliente
│   ├── Categoria, Produto, Loja, Pedido, ItemPedido, Pagamento
│   ├── Endereco                   # @Embeddable
│   └── enums/                    # StatusPedido, FormaPagamento, CanalVenda
├── dto/                          # Records de entrada, listagem e agregacao
├── repository/
│   ├── GenericDAO.java
│   ├── JpaGenericRepository.java
│   ├── ClienteRepository, ProdutoRepository, CategoriaRepository
│   ├── LojaRepository, PedidoRepository
│   ├── RelatorioRepository.java  # 11 consultas JPQL
│   └── ConsultaCriteriaRepository.java # 3 consultas Criteria
├── service/
│   ├── ClienteService, ProdutoService, PedidoService, RelatorioService
├── seed/
│   ├── GeradorDados.java         # Gera a massa (Java puro, deterministica, sem JPA)
│   ├── CargaDadosService.java    # Persiste a massa via JPA (menu 1)
│   └── ExportadorSql.java        # Exporta a mesma massa como INSERTs (sem Maven nem banco)
└── ui/
    ├── ConsoleApp, EntradaConsole
    └── ClienteMenu, ProdutoMenu, PedidoMenu
```

## Configuração do PostgreSQL

1. Instale **JDK 25**, Maven e PostgreSQL 18.
2. Crie um banco vazio denominado `ecommerce_bd2` (por exemplo, com pgAdmin). Não é necessário digitar SQL no código Java.
3. Configure `DB_PASSWORD` (obrigatória) e, se necessário, `DB_URL` e `DB_USER` no terminal **antes** de executar. Padrões: `jdbc:postgresql://localhost:5432/ecommerce_bd2` e `postgres`. **Use o mesmo banco do ETL**: os esquemas `dw_estrela`/`dw_floco` são criados ao lado das tabelas do OLTP.

**Windows PowerShell:**

```powershell
$env:DB_URL = "jdbc:postgresql://localhost:5432/ecommerce_bd2"
$env:DB_USER = "postgres"
$env:DB_PASSWORD = "SUA_SENHA_REAL"
mvn clean compile
mvn exec:java
```

**Linux / macOS:**

```bash
export DB_URL="jdbc:postgresql://localhost:5432/ecommerce_bd2"
export DB_USER="postgres"
export DB_PASSWORD="SUA_SENHA_REAL"
mvn clean compile
mvn exec:java
```

**IntelliJ IDEA:** importe a pasta como projeto Maven. Em **Run > Edit Configurations > Environment variables**, informe `DB_URL`, `DB_USER` e `DB_PASSWORD` e execute `br.edu.bd2.ecommerce.Main`.

A propriedade `hibernate.hbm2ddl.auto=update` cria/atualiza as tabelas **apenas para a demonstração acadêmica**. Não use `update` como política de migração em produção.

## Ordem recomendada da demonstração

1. Menu **1**: execute a carga inicial **uma única vez**, em banco vazio.
2. Menu **2**: cadastre, consulte, altere e exclua um cliente criado manualmente (não use um cliente que já tenha pedidos).
3. Menu **3**: cadastre, consulte, altere e exclua um produto criado manualmente (sem histórico de pedidos).
4. Menu **4**: registre um novo pedido para um cliente e produto existentes. O pagamento é criado junto com a venda.
5. Menu **5**: execute as 11 consultas JPQL e as 3 consultas Criteria API.

**Nota:** exclusão de cliente/produto com histórico de venda é bloqueada para preservar a integridade referencial; produtos com histórico podem ser desativados.

## Decisões JPA

- `LAZY` em associações para evitar consultas automáticas desnecessárias. Consulta de pedido com itens usa `JOIN FETCH`.
- `cascade = ALL` + `orphanRemoval = true` apenas nas relações de agregação: Cliente→PerfilCliente, Pedido→ItemPedido e Pedido→Pagamento. Sem `REMOVE` cascata para Categoria→Produto, Cliente→Pedido, Loja→Pedido.
- `EntityManager` é criado/fechado em `TransacaoJpa`; transações de escrita usam `begin`, `commit` e `rollback`.
- Serviços contêm regras de negócio; repositórios contêm persistência; entidades mantêm invariantes; console faz somente I/O.
- `@Version` em Pessoa e Produto para controle de concorrência otimista.
- Os preços dos itens são registrados no momento da compra, preservando o histórico mesmo se o preço do produto mudar depois.

## Notas e limites de validação

O projeto compilou com `mvn clean compile` e os menus foram executados com Hibernate no PostgreSQL 18.3. Os resultados estão no [registro de verificação da entrega](../CORRECOES_REALIZADAS.md).

O PDF original especifica **JPA 2.1 / Hibernate 5.2.10**, mas foi seguido seu pedido posterior de substituí-los pelas versões estáveis modernas. Confirme se o professor aceitará a atualização de versões.

Fontes oficiais sobre as versões: https://hibernate.org/orm/releases/ e https://jakarta.ee/specifications/persistence/3.2/.
