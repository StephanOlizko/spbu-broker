# Simple RabbitMQ publisher.

import os
import pika
from pika import DeliveryMode
from pika.exchange_type import ExchangeType
import json
import time
import random

amqp_url = os.environ['AMQP_URL']
print('URL: %s' % (amqp_url,))

parameters = pika.URLParameters(amqp_url)

connection = pika.BlockingConnection(parameters)

channel = connection.channel()

channel.exchange_declare(exchange="calculation_exchange",
                         exchange_type=ExchangeType.direct,
                         durable=True)

operations = ['add', 'subtract', 'multiply', 'divide']

while True:
    operation = random.choice(operations)
    a = random.randint(1, 10)
    b = random.randint(1, 10)
    if operation == 'divide' and b == 0:
        b = 1  # avoid division by zero for simplicity, but consumer will handle errors
    message = json.dumps({"operation": operation, "a": a, "b": b})
    
    print(f"Sending message: {message} with routing key: {operation}")
    channel.basic_publish(
        'calculation_exchange', operation, message,
        pika.BasicProperties(content_type='application/json',
                             delivery_mode=DeliveryMode.Persistent))
    
    time.sleep(5)  # send every 5 seconds

connection.close()
