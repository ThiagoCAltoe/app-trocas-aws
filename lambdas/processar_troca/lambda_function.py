"""
Lambda 2: Processar Troca da Fila
----------------------------------
Esta Lambda é acionada automaticamente quando uma nova mensagem
chega na FILA SQS. Ela processa o pedido de troca e toma a decisão
de aprovar ou rejeitar baseado em regras de negócio.

Fluxo:
1. Lambda é acionada pela FILA SQS automaticamente
2. Recebe os dados da troca
3. Avalia se a troca é válida (regras de negócio)
4. Aprova ou rejeita a troca
5. "Envia email" para o usuário
6. Remove mensagem da fila (automático ao finalizar com sucesso)
"""

import json
from datetime import datetime

# Lista de celulares aceitos para troca (simulação de regra de negócio)
CELULARES_ACEITOS = [
    'iPhone 11', 'iPhone 12', 'iPhone 13', 'iPhone 14', 'iPhone 15',
    'Samsung S20', 'Samsung S21', 'Samsung S22', 'Samsung S23',
    'Xiaomi Mi 11', 'Xiaomi Mi 12', 'Xiaomi 13',
    'Motorola Edge 30', 'Motorola Edge 40'
]


def lambda_handler(event, context): # Recebe o evento da FILA SQS
    """
    Função principal que processa mensagens da FILA SQS

    Esta Lambda é acionada automaticamente pela FILA quando há mensagens.
    O event contém os Records (mensagens) da fila.
    """

    print("Lambda de processamento iniciada")
    print(f"Número de mensagens na FILA para processar: {len(event['Records'])}")

    # **AQUI RECEBE MENSAGENS DA FILA SQS**
    # Processa cada mensagem da FILA
    # (Normalmente a fila envia em lotes, mas pode configurar para 1 por vez)
    for record in event['Records']: # Processa cada mensagem da FILA

        try:
            # O corpo da mensagem está em record['body']
            mensagem_fila = json.loads(record['body']) # Converte a mensagem para JSON

            print(f"\n{'='*60}")
            print(f"Processando troca: {mensagem_fila['troca_id']}")
            print(f"{'='*60}")

            # Extrai informações da mensagem
            troca_id = mensagem_fila['troca_id']
            celular_antigo = mensagem_fila['celular_antigo']
            celular_novo = mensagem_fila['celular_novo']
            nome_usuario = mensagem_fila['nome_usuario']
            email = mensagem_fila['email']

            # **REGRAS DE NEGÓCIO - AVALIAÇÃO DA TROCA**

            # Regra 1: Verifica se o celular antigo é aceito para troca
            if celular_antigo not in CELULARES_ACEITOS:
                status = 'REJEITADO'
                motivo = f'Celular {celular_antigo} não é aceito no programa de trocas'
                print(f"Troca REJEITADA: {motivo}")

            # Regra 2: Verifica se o celular novo está disponível
            elif celular_novo not in CELULARES_ACEITOS:
                status = 'REJEITADO'
                motivo = f'Celular {celular_novo} não está disponível'
                print(f"Troca REJEITADA: {motivo}")

            # Regra 3: Não pode trocar o mesmo modelo
            elif celular_antigo == celular_novo:
                status = 'REJEITADO'
                motivo = 'Não é possível trocar pelo mesmo modelo'
                print(f"Troca REJEITADA: {motivo}")

            # Se passou em todas as regras, APROVA!
            else:
                status = 'APROVADO'
                motivo = 'Troca aprovada! Aguarde instruções por email para acompanhar o processo de troca.'
                print(f"Troca APROVADA!")

            # Simula envio de email para o usuário
            enviar_email_simulado(email, nome_usuario, status, motivo, troca_id)

            # Simula salvamento no banco de dados
            salvar_no_banco_simulado(mensagem_fila, status, motivo)

            print(f"Processamento da mensagem concluído com sucesso")
            print(f"Mensagem será removida automaticamente da FILA SQS")

        except Exception as e:
            # Se houver erro, a mensagem volta para a fila
            print(f"Erro ao processar mensagem: {str(e)}")
            print(f"Mensagem permanecerá na FILA para reprocessamento")
            raise e  # Lança exceção para não remover da fila

    return {
        'statusCode': 200,
        'body': json.dumps({ # Converte o resultado para JSON
            'mensagem': f'{len(event["Records"])} trocas processadas com sucesso'
        })
    }


def enviar_email_simulado(email, nome, status, motivo, troca_id):
    """
    Simula o envio de email para o usuário
    Em produção, usaria SES (Simple Email Service) da AWS
    """
    print(f"\nEnviando email para: {email}")
    print(f"   Destinatário: {nome}")
    print(f"   Assunto: Atualização do seu pedido de troca - {troca_id}")
    print(f"   Status: {status}")
    print(f"   Mensagem: {motivo}")
    print(f"Email enviado com sucesso (simulado)")


def salvar_no_banco_simulado(mensagem, status, motivo):
    """
    Simula salvamento no banco de dados
    Em produção, usaria DynamoDB ou RDS da AWS
    """
    print(f"\nSalvando no banco de dados...")
    print(f"   Troca ID: {mensagem['troca_id']}")
    print(f"   Status: {status}")
    print(f"   Data Processamento: {datetime.now().isoformat()}")
    print(f"Registro salvo no banco (simulado)")
