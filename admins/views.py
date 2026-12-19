
from django.shortcuts import render, redirect
from django.contrib import messages
from users.models import UserRegistrationModel


# Admin Dashboard
def AdminHome(request):
    return render(request, 'admins/AdminHome.html')


# Admin Login
def AdminLoginCheck(request):
    if request.method == 'POST':

        usrid = request.POST.get('loginid', '').strip()
        pswd = request.POST.get('pswd', '')

        if usrid == 'admin' and pswd == 'admin':
            return redirect('AdminHome')

        else:
            messages.error(request, 'Please Check Your Login Details')

    return render(request, 'AdminLogin.html')


# View Registered Students
def RegisterUsersView(request):
    data = UserRegistrationModel.objects.all()

    return render(
        request,
        'admins/viewregisterusers.html',
        {'data': data}
    )


# Activate Student
def ActivaUsers(request):
    if request.method == 'GET':

        user_id = request.GET.get('uid')

        if user_id:
            UserRegistrationModel.objects.filter(id=user_id).update(
                status='activated'
            )

        return redirect('RegisterUsersView')

    return redirect('RegisterUsersView')


# Delete Student
def DeleteUsers(request):
    if request.method == 'GET':

        user_id = request.GET.get('uid')

        if user_id:
            UserRegistrationModel.objects.filter(id=user_id).delete()

        return redirect('RegisterUsersView')

    return redirect('RegisterUsersView')
