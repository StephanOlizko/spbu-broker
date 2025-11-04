# Приложение с RabbitMQ Broker

Приложение, демонстрирующее очереди сообщений с RabbitMQ. Producer отправляет запросы на вычисления, а Consumer обрабатывает их, логируя результаты или отправляя неудачные сообщения в Dead Letter Queue (DLQ).

## Компоненты

- **Publisher**: Периодически отправляет JSON-сообщения с операциями вычислений (сложение, вычитание, умножение, деление) используя ключи маршрутизации.
- **Consumer**: Обрабатывает сообщения, выполняет операции, логирует результаты. При неудаче отклоняет сообщения в DLQ.
- **RabbitMQ**: Брокер сообщений с прямым обменом для маршрутизации и DLQ для неудачных сообщений.

## Предварительные требования

- Docker и Docker Compose

## Запуск с Docker Compose

1. Соберите и запустите сервисы:
   ```bash
   docker compose up --build
   ```

2. Доступ к интерфейсу управления RabbitMQ по адресу http://localhost:15672 (guest/guest)

3. Остановите сервисы:
   ```bash
   docker compose down
   ```

## Тестирование

При запуске `docker compose up --build` в терминале вы увидите:

1. **Запуск RabbitMQ** - подробные логи инициализации сервера (занимает около 15 секунд)
2. **Временные ошибки подключения** Publisher и Consumer - они падают с "Connection refused", так как RabbitMQ ещё не готов
3. **Автоматический перезапуск** сервисов после готовности RabbitMQ
4. **Успешное подключение** Consumer к RabbitMQ
5. **Обработка сообщений** - логи вида `INFO:root:Processed {'operation': 'add', 'a': 5, 'b': 3} = 8`

Publisher отправляет сообщения каждые 5 секунд с случайными операциями и числами. Consumer обрабатывает их и логирует результаты.

### Проверка через RabbitMQ UI

Откройте http://localhost:15672 (логин: guest, пароль: guest):

- **Queues**: просмотрите очереди `add`, `subtract`, `multiply`, `divide` и `dlq`
- **Exchanges**: посмотрите `calculation_exchange` и `dlx`

### Тестирование DLQ

Чтобы протестировать Dead Letter Queue, отправьте сообщение с делением на ноль:

```bash
docker compose exec rabbitmq bash -c "rabbitmqadmin publish exchange=calculation_exchange routing_key=divide payload='{\"operation\": \"divide\", \"a\": 10, \"b\": 0}'"
```

В логах Consumer появится ошибка, а сообщение попадёт в очередь `dlq`.