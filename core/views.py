from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from core.services import *

# ---------------------------
# AUTH
# ---------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            get_or_create_supplier_for_user(username)
            return redirect("products_page")

        return render(request, "login.html", {"error": "Invalid credentials"})

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("/login/")


def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            return render(request, "signup.html", {"error": "Username already exists"})

        user = User.objects.create_user(username=username, password=password)
        get_or_create_supplier_for_user(username)
        return redirect("/login/")

    return render(request, "signup.html")


# ---------------------------
# PRODUCTS PAGE
# ---------------------------
@login_required
def products_page(request):
    user = request.user

    if request.method == "POST":
        form_type = request.POST.get("form_type")

        if form_type == "add_product":
            name = request.POST.get("name")
            price = request.POST.get("price")
            quantity = request.POST.get("quantity")
            magasin_name = request.POST.get("magasin")

            if name and price and quantity and magasin_name:
                create_product_for_supplier(
                    user.username,
                    name,
                    float(price),
                    int(quantity)
                )
                link_product_to_magasin(name, magasin_name)

        elif form_type == "edit_product":
            update_product_for_supplier(
                user.username,
                request.POST.get("old_name"),
                request.POST.get("new_name"),
                float(request.POST.get("new_price")),
                int(request.POST.get("new_quantity")),
            )

        return redirect("products_page")

    products = [dict(p) for p in get_products_for_supplier(user.username)]
    magasins = [dict(m) for m in get_magasins_for_supplier(user.username)]
    product_links = get_product_magasin_links(user.username)

    return render(request, "products.html", {
        "products": products,
        "magasins": magasins,
        "product_links": product_links,
    })


# ---------------------------
# MAGASINS PAGE
# ---------------------------
@login_required
def magasins_page(request):
    user = request.user

    if request.method == "POST":
        if request.POST.get("form_type") == "add_magasin":
            create_magasin_for_supplier(
                user.username,
                request.POST.get("name"),
                request.POST.get("location")
            )

        elif request.POST.get("form_type") == "edit_magasin":
            update_magasin_for_supplier(
                user.username,
                request.POST.get("old_name"),
                request.POST.get("new_name"),
                request.POST.get("new_location")
            )

        return redirect("magasins_page")

    magasins = [dict(m) for m in get_magasins_for_supplier(user.username)]
    return render(request, "magasins.html", {"magasins": magasins})


# ---------------------------
# SUPPLIER PAGE
# ---------------------------
@login_required
def suppliers_page(request):
    user = request.user
    supplier_node = get_or_create_supplier_for_user(user.username)
    products = [dict(p) for p in get_products_for_supplier(user.username)]

    return render(request, "suppliers.html", {
        "supplier": supplier_node,
        "products": products,
    })


# ---------------------------
# DELETE
# ---------------------------
@login_required
def delete_product(request, product_name):
    delete_product_for_supplier(request.user.username, product_name)
    return redirect("products_page")

@login_required
def delete_magasin(request, magasin_name):
    delete_magasin_for_supplier(request.user.username, magasin_name)
    return redirect("magasins_page")
