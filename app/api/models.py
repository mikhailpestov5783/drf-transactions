from django.db import models
from django.core.validators import MinValueValidator
import uuid

# Create your models here.

class Wallet(models.Model):
    account = models.CharField(max_length=255, unique=True)
    balance = models.DecimalField(max_digits=20, decimal_places=2, default=0, validators=[MinValueValidator(0)])

    def __str__(self):
        return f"Wallet({self.account})"


class Transaction(models.Model):
    amount = models.DecimalField(max_digits=20, decimal_places=2, validators=[MinValueValidator(0)])
    from_wallet = models.ForeignKey(Wallet, related_name='sent_transactions', on_delete=models.CASCADE)
    to_wallet = models.ForeignKey(Wallet, related_name='received_transactions', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    request_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    def __str__(self):
        return f"Transaction({self.amount} from {self.from_wallet} to {self.to_wallet})"