"""
Lambda 1: Receber Pedido de Troca
----------------------------------
Esta Lambda é responsável por receber as requisições de troca de celular
dos usuários e enviar para a FILA (SQS) para processamento posterior.

Fluxo:
1. Usuário envia dados da troca (celular antigo, celular desejado, etc)
2. Lambda valida os dados básicos
3. Lambda envia mensagem para a FILA SQS
4. Retorna confirmação para o usuário
"""

import json
import boto3
from datetime import datetime

# Cliente SQS da AWS (este é o serviço de FILA)
sqs = boto3.client('sqs') # Cria um cliente para usar o SQS (a FILA)

# URL da FILA SQS onde vamos enviar as trocas
QUEUE_URL = 'https://sqs.us-east-1.amazonaws.com/123456789/TrocaCelularQueue'


def lambda_handler(event, context): # Recebe o evento provavelmente da API Gateway
    """
    Função principal da Lambda que recebe o pedido de troca

    Parâmetros esperados no event:
    - celular_antigo: modelo do celular que o usuário quer trocar
    - celular_novo: modelo do celular que o usuário quer receber
    - nome_usuario: nome do usuário
    - email: email do usuário
    """

    try:
        # Pega os dados do body da requisição
        body = json.loads(event.get('body', '{}'))

        # Extrai as informações da troca
        celular_antigo = body.get('celular_antigo')
        celular_novo = body.get('celular_novo')
        nome_usuario = body.get('nome_usuario')
        email = body.get('email')

        # Valida se todos os campos obrigatórios foram enviados
        if not all([celular_antigo, celular_novo, nome_usuario, email]):
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'mensagem': 'Erro: Todos os campos são obrigatórios',
                    'campos_necessarios': ['celular_antigo', 'celular_novo', 'nome_usuario', 'email']
                })
            }

        # Cria o ID único para esta troca
        troca_id = f"TROCA-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        # Monta a mensagem que será enviada para a FILA
        mensagem_fila = {
            'troca_id': troca_id,
            'celular_antigo': celular_antigo,
            'celular_novo': celular_novo,
            'nome_usuario': nome_usuario,
            'email': email,
            'status': 'PENDENTE',
            'data_solicitacao': datetime.now().isoformat()
        }

        # **AQUI ENVIA PARA A FILA SQS**
        response_sqs = sqs.send_message(
            QueueUrl=QUEUE_URL,
            MessageBody=json.dumps(mensagem_fila), # Converte a mensagem para JSON e envia para a FILA por que ela so aceita texto (json)
            MessageAttributes={
                'TipoMensagem': {
                    'StringValue': 'NOVA_TROCA',
                    'DataType': 'String'
                }
            }
        )

        print(f"Mensagem enviada para FILA SQS - MessageId: {response_sqs['MessageId']}")
        print(f"Troca: {celular_antigo} → {celular_novo}")

        # Retorna sucesso para o usuário
        return {
            'statusCode': 200,
            'body': json.dumps({
                'mensagem': 'Pedido de troca recebido com sucesso!',
                'troca_id': troca_id,
                'status': 'Sua troca foi enviada para processamento',
                'fila_sqs_message_id': response_sqs['MessageId']
            })
        }

    except Exception as e:
        # Em caso de erro, loga e retorna erro
        print(f"Erro ao processar troca: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'mensagem': 'Erro ao processar pedido de troca',
                'erro': str(e)
            })
        }
