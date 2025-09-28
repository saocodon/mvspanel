from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.template.loader import render_to_string
from .forms import DentalClinicForm, AddressForm
from .models import DentalClinic
from django.http import JsonResponse
from collections import defaultdict
import pycountry

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('clinic_list')
        else:
            return render(request, 'clinics/login.html', {'error': 'Invalid credentials'})
    return render(request, 'clinics/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def clinic_list(request):
    clinics = DentalClinic.objects.all()
    
    codes = DentalClinic.objects.values_list("address__country_code", flat=True).distinct()

    countries = []
    for code in codes:
        if code:  # tránh None
            country = pycountry.countries.get(alpha_2=code)
            if country:
                countries.append((code, country.name))
            else:
                countries.append((code, code))  # fallback nếu code không hợp lệ

    # Lấy filter từ query params
    country = request.GET.get('country')
    admin_area = request.GET.get('admin_area')
    city = request.GET.get('city')

    if city:
        clinics = clinics.filter(address__city=city)
    elif admin_area:
        clinics = clinics.filter(address__administrative_area=admin_area)
    elif country:
        clinics = clinics.filter(address__country_code=country)

    return render(request, "clinics/clinic_list.html", {
        "clinics": clinics,
        "countries": countries,
        "selected_country": country,
        "selected_admin_area": admin_area,
        "selected_city": city,
    })

# Create view
def clinic_create(request):
    if request.method == "POST":
        clinic_form = DentalClinicForm(request.POST)
        address_form = AddressForm(request.POST)
        if clinic_form.is_valid() and address_form.is_valid():
            address = address_form.save()
            clinic = clinic_form.save(commit=False)
            clinic.address = address
            clinic.save()
            return JsonResponse({'success': True})
        else:
            form_html = render_to_string('clinics/create_clinic_form.html', {
                'clinic_form': clinic_form,
                'address_form': address_form
            }, request=request)
            return JsonResponse({'success': False, 'form_html': form_html})
    else:
        clinic_form = DentalClinicForm()
        address_form = AddressForm()
        form_html = render_to_string('clinics/create_clinic_form.html', {
            'clinic_form': clinic_form,
            'address_form': address_form
        }, request=request)
        return JsonResponse({'form_html': form_html})

def get_area_and_cities(request):
    country_code = request.GET.get('country_code')
    areas = []
    cities_map = defaultdict(list)

    if country_code:
        qs = DentalClinic.objects.filter(address__country_code=country_code)
        for clinic in qs:
            area = clinic.address.administrative_area
            city = clinic.address.city
            if area not in cities_map[area]:
                cities_map[area].append(city)
        areas = list(cities_map.keys())

    return JsonResponse({
        "areas": areas,
        "cities": cities_map
    })

def search_clinics(request):
    country = request.GET.get('country')
    admin_area = request.GET.get('admin_area')
    city = request.GET.get('city')

    qs = DentalClinic.objects.all()
    if city:
        qs = qs.filter(address__city=city)
    elif admin_area:
        qs = qs.filter(address__administrative_area=admin_area)
    elif country:
        qs = qs.filter(address__country_code=country)

    results = []
    for clinic in qs:
        code = clinic.address.country_code
        country_name = None
        if code:
            country = pycountry.countries.get(alpha_2=code)
            country_name = country.name if country else code
        
        results.append({
            "id": clinic.id,
            "name": clinic.name,
            "phone": clinic.phone,
            "email": clinic.email,
            "owner": clinic.owner,
            "notes": clinic.notes,
            "address": {
                "address_line1": clinic.address.address_line1,
                "address_line2": clinic.address.address_line2,
                "locality": clinic.address.locality,
                "city": clinic.address.city,
                "administrative_area": clinic.address.administrative_area,
                "postal_code": clinic.address.postal_code,
                "country_code": clinic.address.country_code,
                "country_name": country_name
            }
        })

    return JsonResponse(results, safe=False)
    
def edit_clinic(request, clinic_id):
    clinic = get_object_or_404(DentalClinic, id=clinic_id)
    address = clinic.address

    if request.method == 'POST':
        clinic_form = DentalClinicForm(request.POST, instance=clinic)
        address_form = AddressForm(request.POST, instance=address)
        if clinic_form.is_valid() and address_form.is_valid():
            address_form.save()
            clinic_form.save()
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': True})
            else:
                return redirect('clinic_list')
        else:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                # trả về form HTML có lỗi để AJAX update lại modal
                return JsonResponse({
                    'success': False,
                    'form_html': render_to_string(
                        'clinics/edit_form.html',
                        {'clinic_form': clinic_form, 'address_form': address_form},
                        request=request
                    )
                })

    else:
        clinic_form = DentalClinicForm(instance=clinic)
        address_form = AddressForm(instance=address)
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'form_html': render_to_string(
                    'clinics/edit_form.html',
                    {'clinic_form': clinic_form, 'address_form': address_form},
                    request=request
                )
            })
        else:
            return render(request, 'clinics/create_clinic.html', {
                'clinic_form': clinic_form,
                'address_form': address_form
            })

@csrf_exempt
def delete_clinic(request, clinic_id):
    if request.method == 'POST':
        clinic = get_object_or_404(DentalClinic, id=clinic_id)
        clinic.delete()
        return JsonResponse({'success': True})
    return JsonResponse({'success': False}, status=400)
    
def get_clinic_form(request, clinic_id):
    clinic = get_object_or_404(DentalClinic, id=clinic_id)
    address = clinic.address
    clinic_form = DentalClinicForm(instance=clinic)
    address_form = AddressForm(instance=address)
    html = render_to_string('clinics/_clinic_form.html', {
        'clinic_form': clinic_form,
        'address_form': address_form,
        'clinic_id': clinic.id
    }, request=request)
    return JsonResponse({'form_html': html})