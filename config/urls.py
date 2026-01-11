"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication
    path('login/', views.login_view, name="login"),
    path('logout/', views.logout_view, name="logout"),
    path('signup/', views.signup_view, name="signup"),

    # Main pages
    path('', views.products_page, name="home"),  # home page shows products
    path('products/', views.products_page, name="products_page"),
    path('magasins/', views.magasins_page, name="magasins_page"),
    path('suppliers/', views.suppliers_page, name="suppliers_page"),

    # Product → Magasin linking


    # Optional: separate add product page (if you create add_product view)
    # path('product/add/', views.add_product, name="add_product"),

    path('product/delete/<str:product_name>/', views.delete_product, name="delete_product"),
    path('magasin/delete/<str:magasin_name>/', views.delete_magasin, name="delete_magasin"),

]