from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.dispatch import receiver
from django.forms import ValidationError
from django.db import transaction as db_transaction
from django.db.models.signals import post_save
from django.core.exceptions import ValidationError


# Create your models here.
class UserManager(BaseUserManager):

    use_in_migration = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is Required')
        user = self.model(email=self.normalize_email(email), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff = True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser = True')

        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):

    username = None
    name = models.CharField(max_length=100, unique=True)
    email = models.EmailField(max_length=100, unique=True)
    # to use phone number for auth
    # phone_number = models.CharField(max_length=15, unique=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    is_admin = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    def _str_(self):
        return self.name
    
    
    
# Time field i can use repeatedly
class TimeStampField(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # wont create this class in db except i call it
    class Meta:
        abstract = True
        

TransactionType = {
    'CREDIT':'credit',
    'DEBIT':'debit'
}   
        
        
class Wallet(TimeStampField):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    balance = models.DecimalField(max_digits= 10, decimal_places=2 , default=0)
    
    
    def credit(self, amount, source=None):
        with db_transaction.atomic():
            self.balance += amount
            self.save()
            Transaction.objects.create(
                receiver = self.user,
                amount = amount,
                type = 'credit',
                sender = source
            )
            
    def debit(self,amount, recepient=None):
        if self.balance < amount:
            raise ValidationError('Insufficient balance')
        with db_transaction.atomic():
            self.balance -= amount
            self.save()
            Transaction.objects.create(
                sender = self.user,
                amount=amount,
                type = 'debit',
                receiver=recepient
        )
    def __str__(self):
        return f'{self.user} balance is ${self.balance}'
    
    


# creates a wallet if it does not exist
@receiver(post_save, sender=CustomUser)
def create_user_wallet(sender, instance, created, **kwargs):
    if created:
        Wallet.objects.create(user=instance)
    
    
class Transaction(TimeStampField):
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sender')
    receiver = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='receiver')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    type = models.CharField(max_length=6, choices=TransactionType)
    
    def save(self, *args, **kwargs):
        if self.sender == self.receiver:
            raise ValidationError('sender cannot be the receiver')
        
        # Gets each wallets
        sender_wallet = Wallet.objects.get(user=self.sender)    
        receiver_wallet = Wallet.objects.get(user=self.receiver) 
        
        if sender_wallet.balance <  self.amount:
            raise ValidationError('insufficient balance')
        
        # Carries out the transactions or cancels it no pending
        with db_transaction.atomic():
            sender_wallet.balance -= self.amount
            sender_wallet.save()
            
            receiver_wallet.balance += self.amount
            receiver_wallet.save()
            
            super().save(*args, **kwargs)
           
    def __str__(self):
        return f'{self.sender} sent ${ self.amount} to {self.receiver} '
    
    
    
LocationChoices = {
    "IKEJA":"ikeja"
} 

FeedStatusCoices = {
    "REPORTED":"reported",
    "INVESTIGATING":"investigating",
    "FINISHED":"finished"
}   
    
class Feed(TimeStampField):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, blank=True)
    title = models.CharField(max_length=50)
    content = models.CharField(max_length=500)
    location = models.CharField(choices=LocationChoices, max_length=500)
    incident = models.CharField(max_length=200)
    status = models.CharField(choices=FeedStatusCoices, max_length=200)
    
    def __str__(self):
        return f'{self.title} by {self.user}' 
    
    
    
    
    

    
    