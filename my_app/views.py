from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .serializer import RegisterUserSerializer, TransactionSerializer, UserSerializer, BalanceSerializer, FeedSerializer
from .models import Transaction, Wallet, Feed


# from django.http import HttpResponse 


# # Create your views here.
# def index  (request):
#     return HttpResponse('hello')

class RegisterView(APIView):
    
    def post(self, request):
        serializer = RegisterUserSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(serializer.data)
    
    

class TransactionView(APIView):
    permission_classes = [IsAuthenticated]
    
    
    def post(self, request):
        serializer = TransactionSerializer (data = request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
        
        return Response(serializer.data)
    
    def get(self, request):
        transaction = Transaction.objects.filter(
            sender=request.user) | Transaction.objects.filter(receiver=request.user)
        serializer = TransactionSerializer(transaction, many= True)
        
        return Response(serializer.data)
    
    
class BalanceView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
       wallet = Wallet.objects.get(user=request.user)
       serializer = BalanceSerializer(wallet)
       return Response(serializer.data)


class FeedView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = FeedSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(serializer.data)
    
    def get(self, request):
        feed = Feed.objects.filter()
        serializer = FeedSerializer(feed, many= True)
        
        return Response(serializer.data)