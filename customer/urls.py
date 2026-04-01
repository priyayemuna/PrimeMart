from django.urls import path
from . import views
urlpatterns=[
    path('signup/',views.user_registration,name='user_registration'),
    path('login/',views.user_login,name="user_login"),
    path('',views.home,name='index'),
    path('logout/',views.customer_logout,name='user_logout'),
    path('product/<str:name>/', views.product_details, name='product_detail'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart_view'),
    path('add-to-wishlist/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/', views.wishlist_view, name='wishlist_view'),
    path('update-cart/<int:product_id>/<str:action>/', views.update_cart, name='update_cart'),
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('remove-from-wishlist/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('dashboard/', views.dashboard_view, name='dashboard_view'),
    path('products/', views.all_products_view, name='all_products_view'),
    path('search-suggestions/', views.search_suggestions, name='search_suggestions'),
    path('profile/', views.profile_view, name='profile_view'),
    path('checkout/', views.checkout, name='checkout'),
    path('submit-review/<int:product_id>/', views.submit_review, name='submit_review'),
]