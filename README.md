# GeoUniv - API de Gestão de Espaços Universitários

<img  src="https://img.shields.io/badge/UFC-QXD0011-000000?style=for-the-badge&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAsAAAAOCAYAAAD5YeaVAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAANgAAADYBsVpjYQAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAAENSURBVCiRbdFBS9QBEAXw36y7Wq6IgUSGsixhJBpiRBB08XN7ETyIFyPYui2KBXsQTUphsbbx4Cz8E+cyw8ybN/NmQsMy8xO+YRkdXGA9Ig6g3QC+r/Ad/lS8hp9TTKtBvFB+Dt2qZXNyuxEnNnCORUQ1Xj8G/lX7trAfEVeZOYu3j63xDG8wg35mdiPiFpf/gTNzocZ+xQgv8KGYp3WRmTtYxQBPiv0Wh5W/wjaG7WI8K1HThlPsYowevmO+hZe4wfOImJTIV5jgafl/WInM3MBmMY5xXP41ltx/cgaDKAF999/q1L0/Yq9ygc8RMWxBRJzgN7bwF8PS0MNpRAwf3nlUAo/qdAf4gh9TwB2yEFM5Ddb+rgAAAABJRU5ErkJggg==" />

Trabalho final da disciplina _QXD0011 - Fundamentos de Banco de Dados - 2026.2_ da Universidade Federal do Ceará, Campus Quixadá.

API REST para gerenciar campi, blocos, espaços, departamentos, usuários, reservas, ocorrências, eventos, equipamentos e manutenções de uma universidade, desenvolvida com FastAPI e PostgreSQL.

> **Projeto acadêmico.** As consultas foram escritas em SQL puro, sem uso de ORM, pois o objetivo da disciplina é praticar modelagem relacional, restrições de integridade e comandos SQL diretamente.

## Integrantes

- João Pinheiro
- Regivan Medeiros
- Lucas Pietro Bezerra
- Guilherme Rodrigues

## Tecnologias

- Python 3.9+
- FastAPI
- Uvicorn
- PostgreSQL
- psycopg2

## Estrutura

```
.
├── main.py            # inicializa a API e registra as rotas
├── db.py              # conexão com o PostgreSQL
├── models.py          # modelos de dados (Pydantic)
├── routers/           # um arquivo de CRUD por entidade
├── sql/geouniv.sql    # criação das tabelas e povoamento
└── requirements.txt
```

## Como rodar

### 1. Criar o banco

Com o PostgreSQL instalado e rodando:

```bash
createdb geouniv
psql -d geouniv -f sql/geouniv.sql
```

O script cria todas as tabelas e insere 130 registros em cada uma.

### 2. Configurar a conexão

Abra o `db.py` e altere `user` e `password` para o usuário e a senha do seu PostgreSQL:

```python
return psycopg2.connect(
    dbname="geouniv",
    user="postgres",
    password="sua_senha",
    host="localhost"
)
```

### 3. Instalar as dependências

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Iniciar a API

```bash
uvicorn main:app --reload
```

A API fica disponível em http://localhost:8000 e a documentação interativa (Swagger) em http://localhost:8000/docs, onde é possível testar todas as rotas.

## Endpoints

CRUD completo (`GET`, `POST`, `PUT`, `DELETE` e, em algumas entidades, `PATCH`) para as 10 entidades do sistema. A lista completa de rotas pode ser consultada e testada em `/docs`.
