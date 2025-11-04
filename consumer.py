# Sample RabbitMQ receiver.

import os
import pika
from pika.exchange_type import ExchangeType
import json
import logging

logging.basicConfig(level=logging.INFO)

def perform_operation(data):
    op = data['operation']
    a = data['a']
    b = data['b']
    if op == 'add':
        return a + b
    elif op == 'subtract':
        return a - b
    elif op == 'multiply':
        return a * b
    elif op == 'divide':
        if b == 0:
            raise ValueError("Division by zero")
        return a / b
    else:
        raise ValueError(f"Unknown operation: {op}")

def on_message(chan, method_frame, header_frame, body):
    """Called when a message is received. Process message and ack or nack it."""
    try:
        data = json.loads(body)
        result = perform_operation(data)
        logging.info(f"Processed {data} = {result}")
        chan.basic_ack(delivery_tag=method_frame.delivery_tag)
    except Exception as e:
        logging.error(f"Failed to process {body}: {e}")
        chan.basic_nack(delivery_tag=method_frame.delivery_tag, requeue=False)

def main():
    """Main method."""
    amqp_url = os.environ['AMQP_URL']
    print('URL: %s' % (amqp_url,))
    parameters = pika.URLParameters(amqp_url)
    connection = pika.BlockingConnection(parameters)

    channel = connection.channel()
    
    # Declare DLX and DLQ
    channel.exchange_declare(exchange="dlx", exchange_type=ExchangeType.direct, durable=True)
    channel.queue_declare(queue='dlq', durable=True)
    channel.queue_bind(queue='dlq', exchange='dlx', routing_key='dlq_key')
    
    # Declare main exchange
    channel.exchange_declare(exchange="calculation_exchange",
                         exchange_type=ExchangeType.direct,
                         durable=True)
    
    # Declare queues for each operation with DLQ
    operations = ['add', 'subtract', 'multiply', 'divide']
    for op in operations:
        channel.queue_declare(queue=op, durable=True, arguments={
            'x-dead-letter-exchange': 'dlx',
            'x-dead-letter-routing-key': 'dlq_key'
        })
        channel.queue_bind(queue=op, exchange='calculation_exchange', routing_key=op)
        channel.basic_consume(op, on_message)
    
    channel.basic_qos(prefetch_count=1)

    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        channel.stop_consuming()

    connection.close()


if __name__ == '__main__':
    main()
    