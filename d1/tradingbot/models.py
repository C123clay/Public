from django.db import models


class Trade(models.Model):
    symbol = models.CharField(max_length=10)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField()
    trade_time = models.DateTimeField(auto_now_add=True)
