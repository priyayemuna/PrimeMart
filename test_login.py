import os
import django
import sys
import traceback

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'prime_mart.settings')
django.setup()

from django.test import Client
from core.models import User
from customer.models import Customer
from seller.models import Seller

# ensure users
try:
    user_c = User.objects.get(username='test_cust1')
    user_c.set_password('pass123')
    user_c.save()
    
    user_s = User.objects.get(username='test_sell1')
    user_s.set_password('pass123')
    user_s.save()
except Exception as e:
    print(f"Error setting up users: {e}")

client = Client()

print("--- Testing Customer Login ---")
try:
    resp = client.post('/customer/login/', {'username': 'test_cust1', 'password': 'pass123'}, follow=True)
    print(f"Customer login status: {resp.status_code}")
except Exception as e:
    print("CUSTOMER LOGIN CRASHED:")
    traceback.print_exc()

print("--- Testing Seller Login ---")
try:
    resp = client.post('/seller/login/', {'username': 'test_sell1', 'password': 'pass123'}, follow=True)
    print(f"Seller login status: {resp.status_code}")
except Exception as e:
    print("SELLER LOGIN CRASHED:")
    traceback.print_exc()

