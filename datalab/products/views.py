import os
from django.db.models import Count, Sum, Avg, ExpressionWrapper, F, DecimalField
from django.shortcuts import render
from django.conf import settings
from django.http import FileResponse
from . import utils
from .forms import UploadForm
from .models import Product


def dashboard(request):
    kpi = Product.objects.aggregate(
        products=Count('id'),
        total_qty=Sum('quantity'),
        avg_price=Avg('price')
    )


    revenue_expr = ExpressionWrapper(
        F("price") * F("quantity"),
        output_field=DecimalField(max_digits=14, decimal_places=2)
    )

    top_cats = (
        Product.objects.values("category")
        .annotate(revenue=Sum(revenue_expr), items=Count("id"))
        .order_by("-revenue")[:5]
    )

    return render(request, "products/dashboard.html", {"kpi": kpi, "top_cats": top_cats})


def product_upload(request):
    ctx = {"form": UploadForm()}

    if request.method == "POST":
        form = UploadForm(request.POST, request.FILES)  # ✅ Düzəliş burada
        if form.is_valid():
            updir = os.path.join(settings.MEDIA_ROOT, "uploads")
            os.makedirs(updir, exist_ok=True)
            total_rows = 0

            sheet = form.cleaned_data.get("sheet_name") or None


            uploaded_files = request.FILES.getlist("files")
            for up in uploaded_files:
                fpath = os.path.join(updir, up.name)
                with open(fpath, "wb+") as dest:
                    for ch in up.chunks():
                        dest.write(ch)


                df = utils.read_any(fpath, sheet)
                df = utils.normalize_for_product(df)
                rows = df.to_dict("records")


                for r in rows:
                    Product.objects.update_or_create(
                        sku=r["sku"],
                        defaults=dict(
                            name=r["name"],
                            price=r["price"],
                            quantity=int(r["quantity"]),
                            category=r.get("category") or "",
                            tx_date=r["tx_date"],
                        ),
                    )
                total_rows += len(rows)

            ctx["msg"] = f"✅ Uğurla yükləndi: {len(uploaded_files)} fayldan {total_rows} sətir!"

    return render(request, "products/upload.html", ctx)


def download_template(request):
    fpath = utils.generate_product_template()
    with open(fpath, "rb") as f:
        response = FileResponse(f, as_attachment=True, filename="product_template.xlsx")
    return response
