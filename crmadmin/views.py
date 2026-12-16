from django.shortcuts import render,redirect
from django.http import HttpResponse,JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
import requests
import json
import datetime
from django.views.decorators.csrf import csrf_exempt

# Create your views here.

def hello(request):
    return HttpResponse("Hello DLP Admin...")


def Login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['pass1']
        print(username, password)

        user = authenticate(request, username=username, password=password)
        print(user)

        if user is None:
            messages.error(request, "Invalid username or password")
            return redirect(Login)

        else:
            login(request,user)
            # messages.success(request, "You have successfully signed in")
            return redirect(index)
        
    return render(request, 'login.html')

def index(request):
    return render(request, 'index.html', context={})
def base(request):
    return render(request, 'base.html', context={})

def Logout(request):
    logout(request)
    messages.success(request, "You have successfully signed out")
    return redirect(Login)


def allRegistered(request):

    url = "https://dailylinkpad.app/master/DailyLinkPadMaster/api/get_all_appmasters/"

    res = requests.get(url)

    if res.json().get('message_code') == 1000:

        all_data = res.json().get('message_data')

        city_response = requests.post(
            "https://dailylinkpad.app/master/DailyLinkPadMaster/api/get_cities_by_state_id/",
            json={"state_id": 22}
        )

        cities = city_response.json().get("message_data", []).get('cities', [])

        return render(request, 'main/demo.html', {
            'all_data': all_data,
            'cities': cities
        })


# DailyLinkPadAdmin/crmadmin/views.py मधील get_appmaster_details:

def get_appmaster_details(request, id):
    try:
        master_base = "https://dailylinkpad.app/master/DailyLinkPadMaster/api"

        # १. ॲपची मूळ माहिती आणणे
        api_url = f"{master_base}/get_appmaster_by_id/"
        response = requests.post(api_url, json={'app_id': id}, timeout=15)
        
        appdata = {}
        if response.status_code == 200 and response.text.strip():
            app_api_data = response.json()
            if app_api_data.get('message_code') == 1000:
                appdata = app_api_data.get('message_data', {})

        # २. सबस्क्रिप्शन तपासणे (✅ 404 आल्यास क्रॅश न होता सुरक्षित हाताळणे)
        sub_url = f"{master_base}/validate_subscription/"
        sub_res = requests.post(sub_url, json={'app_id': id}, timeout=15)
        
        subdata = {}
        if sub_res.status_code == 200 and sub_res.text.strip():
            sub_api_data = sub_res.json()
            subdata = sub_api_data.get('message_data') or {}
            subdata['validity'] = sub_api_data.get('message_text', 'Active')
        else:
            # जर सबस्क्रिप्शन नसेल तर एरर न फेकता नो सबस्क्रिप्शन दाखवणे:
            subdata = {
                'validity': 'No Subscription Found',
                'status': 1,
                'subscription_start_on': '-',
                'subscription_end_on': '-',
                'remaining_days': 0
            }

        return render(request, 'main/appDetails.html', {
            'appdata': appdata,
            'subdata': subdata
        })

    except Exception as e:
        return HttpResponse(f"Error fetching app details: {str(e)}", status=500)

@csrf_exempt
def reset_password(request):
    response_data = {
        'message_code': 999,
        'message_text': 'Error occurred.'
    }
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_id = data.get('user_id')
            new_password = data.get('new_password')
            print(user_id,new_password)
            
            #Call the external API to reset the password
            api_response = requests.post('https://dailylinkpad.app/master/DailyLinkPadMaster/api/change_password/', json={
                'user_id': user_id,
                'new_password': new_password
            })

            print(api_response.text)
            #Parse the API response
            api_data = api_response.json()
            
            if api_data['message_code'] == 1000:
                response_data['message_code'] = 1000
                response_data['message_text'] = 'Password reset successfully.'
            else:
                response_data['message_text'] = api_data.get('message_text', 'Unknown error.')
        
        except Exception as e:
            response_data['message_text'] = str(e)
    
    return JsonResponse(response_data)

@csrf_exempt
def toggle_subscription_status(request):
    response_data = {
        'message_code': 999,
        'message_text': 'Error occurred.'
    }
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            print(data)
            subscription_id = data.get('appMasterSubscriptionId')
            new_status = data.get('newStatus')
            print(subscription_id,new_status)

            # Ensure the subscription_id and status are provided
            if not subscription_id or not new_status:
                response_data['message_text'] = 'Subscription ID and Status are required.'
                return JsonResponse(response_data)
            
            if(new_status=='block'):
                sub_status=1
            else:
                sub_status=0
            #Call the external API to toggle the subscription status
            api_response = requests.post('https://dailylinkpad.app/master/DailyLinkPadMaster/api/update_subscription_status/', json={
                'appmaster_subscription_id': subscription_id,
                'subscription_status': sub_status
            })

            # # Parse the API response
            api_data = api_response.json()
            print(api_data)
            if api_data['message_code'] == 1000:
                response_data['message_code'] = 1000
                response_data['message_text'] = f'App {new_status} successfully!'
                response_data['new_status'] = sub_status
            else:
                response_data['message_text'] = api_data.get('message_text', 'Unknown error.')
        
        except Exception as e:
            response_data['message_text'] = str(e)
    
    return JsonResponse(response_data)

def filter_doctors(request):
    if request.method == 'GET':
        city = request.GET.get('city')
        start_date = request.GET.get('startDate')
        end_date = request.GET.get('endDate')
        print(city)
        print(start_date,'start_date')
        print(end_date,'end_date')
        data=[]
        res=requests.post("https://dailylinkpad.app/master/drishti_doctor/api/fillter_doctors/",json={"city_id": city,"start_date":start_date,"end_date":end_date})
        data=res.json().get('message_data',[])
        print(data)
        return JsonResponse({'doctors': data})

    return JsonResponse({'error': 'Invalid request'}, status=400)
    


# DailyLinkPadAdmin/crmadmin/views.py च्या शेवटी:

def sales_report(request):
    """Admin Panel मध्ये Sales Persons आणि Referrals रिपोर्ट दाखवणे व नवीन ॲड करणे"""
    master_api = "https://dailylinkpad.app/master/DailyLinkPadMaster/api/get_sales_referral_report/"

    # नवीन सेल्समन व प्रोमो कोड ॲड करणे
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        mobile = request.POST.get("mobile", "").strip()
        promo_code = request.POST.get("promo_code", "").strip().upper()
        discount = request.POST.get("discount", "0").strip()

        try:
            resp = requests.post(master_api, json={
                "name": name,
                "mobile": mobile,
                "promo_code": promo_code,
                "discount": discount
            }, timeout=15)
            data = resp.json()
            if data.get("message_code") == 1000:
                messages.success(request, data.get("message_text"))
            else:
                messages.error(request, data.get("message_text"))
        except Exception as e:
            messages.error(request, f"Error: {e}")
        return redirect("sales_report")

    # GET: रिपोर्ट आणणे
    report_data = []
    total_sales_team = 0
    total_promo_codes = 0
    total_referred_users = 0

    try:
        resp = requests.get(master_api, timeout=35)
        if resp.status_code == 200:
            res_json = resp.json()
            if res_json.get("message_code") == 1000:
                report_data = res_json.get("message_data", [])
                total_sales_team = len(report_data)
                for ex in report_data:
                    total_promo_codes += len(ex.get("promo_codes", []))
                    total_referred_users += ex.get("total_referrals", 0)
    except Exception as e:
        messages.error(request, f"Failed to fetch sales report: {e}")

    return render(request, "main/sales_report.html", {
        "report_data": report_data,
        "total_sales_team": total_sales_team,
        "total_promo_codes": total_promo_codes,
        "total_referred_users": total_referred_users,
    })