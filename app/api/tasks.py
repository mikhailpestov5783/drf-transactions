from celery import shared_task
import time
import random

@shared_task(bind=True, max_retries=3)
def process_successful_transaction(self):
    print("Успешная транзакция")
    time.sleep(5)
    try:
        if random.random() < 0.25:
            raise RuntimeError
    except RuntimeError:
        time.sleep(3)
        raise self.retry(exc=Exception("Фоновая задача не удалась"), countdown=3)
    print("Успешная фоновая задача")
