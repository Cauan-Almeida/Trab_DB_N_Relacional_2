# Atividade 2 - P2 - Redis + Python

Este repositório contém a implementação da Atividade 2 envolvendo o uso de Redis junto com serviços em Python (FastAPI e um Worker em background).

## 🚀 Fases Implementadas

1. **Fase 01 — Ambiente:** Orquestração utilizando `docker-compose.yml` contendo os seguintes serviços em uma rede docker compartilhada:
   - **Redis**: Banco de dados em memória.
   - **API (FastAPI)**: Servidor web lidando com as requisições.
   - **Worker**: Script em Python rodando em background.

2. **Fase 02 — Cache:**
   - Endpoint `GET /data` utilizando o Redis como cache layer.
   - Os dados computados possuem um TTL de 30 segundos (`SETEX`).
   - Retorno do header `X-Cache: HIT` (quando encontrado no cache) e `X-Cache: MISS` (quando a computação é feita).

3. **Fase 03 — Fila (Producer/Consumer):**
   - Endpoint `POST /job` da API empurra novas tarefas para a fila (`job_queue`) utilizando o comando `LPUSH` (Producer).
   - O serviço Worker consome a fila com o comando bloqueante `BRPOP` para processamento seguro em background (Consumer).

4. **Fase 04 — Rate Limiting:**
   - Um middleware global na API conta e limita as requisições baseando-se no endereço IP do cliente.
   - Utiliza os comandos `INCR` e `EXPIRE` do Redis. Limite configurado para enviar HTTP `429 Too Many Requests` se o limite de acessos por tempo for excedido (Ex: >5 acessos em 1 minuto).

## 🛠️ Como executar localmente

Certifique-se de ter o [Docker](https://www.docker.com/) e o [Docker Compose](https://docs.docker.com/compose/) instalados.

1. Clone o repositório:
   ```bash
   git clone https://github.com/Cauan-Almeida/Trab_DB_N_Relacional_2.git
   cd Trab_DB_N_Relacional_2
   ```

2. Suba a infraestrutura:
   ```bash
   docker-compose up --build
   ```

## 🧪 Como testar

- **Cache**: Acesse `http://localhost:8000/data`. O primeiro carregamento demorará 2s (MISS). Se atualizar a página logo em seguida, o carregamento será instantâneo (HIT).
- **Fila**: Envie uma requisição POST para a API usando cURL (em outro terminal) ou Postman:
  ```bash
  curl -X POST "http://localhost:8000/job?task_name=GerarRelatorio"
  ```
  Nas logs do `docker-compose`, você verá o Worker recebendo e processando a tarefa.
- **Rate Limit**: Tente dar Refresh (ou executar o cURL apontando para `/`) mais de 5 vezes rapidamente. A partir da 6ª tentativa, você obterá a resposta de erro `429 Too Many Requests`.
