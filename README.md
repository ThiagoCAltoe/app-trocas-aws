# 📱 App de Trocas de Celular

Sistema para gerenciar trocas de celular usando AWS Lambda e Fila SQS.

---

## 💡 A Ideia

Criar um app onde pessoas podem trocar celulares antigos por novos.

**Por que usar FILA?**
Se chegarem 100 pedidos ao mesmo tempo, a fila guarda todos e processa um por um sem perder nada.

---

## 🏗️ Como Funciona

```
Usuário → Lambda 1 → FILA SQS → Lambda 2 → DynamoDB
           (recebe)   (guarda)   (processa)   (salva)
```

**Fluxo:**
1. Usuário envia dados da troca
2. Lambda 1 recebe e joga na FILA
3. FILA guarda a mensagem
4. Lambda 2 é acionada automaticamente e processa
5. Lambda 2 salva resultado no DynamoDB e envia email

---

## 📂 Estrutura do Projeto

```
AV2-Marlon/
├── lambdas/
│   ├── receber_troca/
│   │   └── lambda_function.py      # Lambda 1: Recebe e envia pra fila
│   └── processar_troca/
│       └── lambda_function.py      # Lambda 2: Pega da fila e processa
├── docs/
│   └── INSTRUCOES_DRAWIO.md        # Como desenhar arquitetura
└── README.md
```

---

## 🧩 Componentes

### 1. Lambda 1 - Receber Troca
📂 `lambdas/receber_troca/lambda_function.py`

**O que faz:**
- Recebe dados do pedido (celular antigo, novo, nome, email)
- Valida se todos os campos foram enviados
- **ENVIA para a FILA SQS** (linhas 54-60)

### 2. FILA SQS ⭐ (COMPONENTE PRINCIPAL)
Nome: `TrocaCelularQueue`

**O que faz:**
- Armazena todas as mensagens com pedidos de troca
- Garante que nenhum pedido seja perdido
- Aciona a Lambda 2 automaticamente quando há mensagens

**Onde está:**
- Lambda 1 **envia** para fila: linha 54-60 de `receber_troca/lambda_function.py`
- Lambda 2 **recebe** da fila: linha 36-41 de `processar_troca/lambda_function.py`

### 3. Lambda 2 - Processar Troca
📂 `lambdas/processar_troca/lambda_function.py`

**O que faz:**
- Pega mensagens da FILA automaticamente
- Aplica regras de negócio para avaliar a troca
- Aprova ou rejeita baseado nas regras
- Salva resultado no DynamoDB
- Envia email com o resultado

**Regras:**
- Celular antigo deve estar na lista de aceitos
- Celular novo deve estar disponível
- Não pode trocar pelo mesmo modelo

---

## 📮 Onde Está a FILA?

### No código da Lambda 1 (Envio)
```python
# lambdas/receber_troca/lambda_function.py - Linhas 54-60

response_sqs = sqs.send_message(
    QueueUrl=QUEUE_URL,              # ← URL da FILA
    MessageBody=json.dumps(mensagem_fila)
)
```

### No código da Lambda 2 (Recebimento)
```python
# lambdas/processar_troca/lambda_function.py - Linhas 36-41

for record in event['Records']:     # ← Records vêm da FILA
    mensagem = json.loads(record['body'])
```

---

## ⚙️ Como as 2 Lambdas Funcionam

### Lambda 1 → FILA
1. Usuário envia: `{"celular_antigo": "iPhone 12", "celular_novo": "iPhone 15", ...}`
2. Lambda valida os dados
3. Lambda envia mensagem para a FILA SQS
4. Retorna sucesso para o usuário

### FILA → Lambda 2
1. Mensagem fica na fila esperando
2. Lambda 2 é acionada automaticamente
3. Lambda 2 lê a mensagem
4. Processa e aplica regras
5. Se der certo: mensagem é removida da fila
6. Se der erro: mensagem volta pra fila

---

Desenvolvido para AV2
