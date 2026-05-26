<<<<<<< HEAD
# ✂️ Dashboard KPI para Barbearia

Dashboard analítico desenvolvido com Streamlit, PostgreSQL e Plotly para monitoramento de KPIs de uma barbearia.

## 🚀 Tecnologias utilizadas

- Python
- Streamlit
- PostgreSQL
- Pandas
- Plotly
- SQL Analítico

## 📊 Funcionalidades

- KPIs financeiros
- Faturamento mensal
- Ticket médio
- Ranking de serviços
- Desempenho por barbeiro
- Distribuição de status
- Filtros dinâmicos
- Dashboard responsivo
- Interface moderna em tema escuro

## 📷 Preview
![Dashboard](screenshots/dashboard1.png)
![Dashboard](screenshots/dashboard2.png)
![Dashboard](screenshots/dashboard3.png)
![Dashboard](screenshots/dashboard4.png)
![Dashboard](screenshots/dashboard5.png)

## 🛠️ Como executar

### 1. Clone o repositório

```bash
git clone https://github.com/ThiagoBorges250/DashboardBarbeariaKPI
```

### 2. Entre na pasta

```bash
cd dashboard-barbearia-kpi
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Execute o projeto

```bash
streamlit run app.py
```

---

## 🗄️ Banco de dados

O projeto utiliza PostgreSQL.

Configure as credenciais no arquivo:

```python
def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="Trabalho_KPI",
        user="postgres",
        password="SUA_SENHA",
        port="5432",
    )
```

---

## 📈 KPIs monitorados

- Faturamento total
- Quantidade de agendamentos
- Taxa de conclusão
- Ticket médio
- Serviços mais realizados
- Faturamento por barbeiro

---

## 👨‍💻 Autores

Thiago Borges,
Kessedy Rodrigues
=======
# DashboardBarbeariaKPI
>>>>>>> b0c24442f85f511b9c11db9cdbc189139377d9b2
