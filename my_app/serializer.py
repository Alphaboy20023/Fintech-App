from django.forms import ValidationError
from rest_framework import serializers
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import CustomUser, Transaction, Wallet, Feed

class CustomUserTokenObtainSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        return token
    
    def validate(self, attrs):
        data = super().validate(attrs)
        data['customuser_Id'] = self.user.id
        return data 
    
class UserSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = CustomUser
        fields = ['id','email','name','password']
        extra_kwargs = {'password':{'write_only':True}}
        
        
        
class RegisterUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'name', 'email', 'password', 'date_joined']
        extra_kwargs = {
            'password': {'write_only':True},
            
        }            

    def create(self, validated_data):
        user = CustomUser.objects.create(
        email = validated_data['email'], name = validated_data['name'])
        
        user.set_password(validated_data['password'])
        user.save()
        return user
    
    
    
class LoginSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['email','password']
        
        
        
class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['sender','receiver','amount','id']
        
    def validate(self, data):
        if data['sender'] == data['receiver']:
            raise serializers.ValidationError('sender cannot be the receiver')
        
        sender_wallet = Wallet.objects.get(user=data['sender'])
        
        if sender_wallet.balance < data['amount']:
            raise serializers.ValidationError('insufficient balance')
        
        return data
        
    def create(self, validated_data):
        validated_data['type'] = "CREDIT"
        transaction = Transaction.objects.create(**validated_data)
        transaction.save()
        
        return transaction  
    
    
class BalanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = ['balance']
        
        
class FeedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feed
        fields = '__all__'
        
    def create(self, validate_data):
        feed = Feed.objects.create(**validate_data)
        feed.save()
        
        return feed
      
