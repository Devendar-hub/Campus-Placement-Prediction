
from django.contrib import admin
from django.urls import path

from Placement_prediction import views as mainView
from admins import views as admins
from users import views as usr
from django.contrib.staticfiles.urls import static
from django.conf import settings
from users import views as uv

urlpatterns = [

    path('admin/', admin.site.urls),

    # Home Page
    path('', mainView.index, name='index'),
    path('index', mainView.index, name='index'),
    path('index/', usr.index, name='index'),

    # Admin URLs
    path('Adminlogin', mainView.AdminLogin, name='AdminLogin'),
    path('AdminLogincheck/', admins.AdminLoginCheck, name='AdminLoginCheck'),
    path('AdminHome/', admins.AdminHome, name='AdminHome'),

    # Student Management
    path('userDetails', admins.RegisterUsersView, name='RegisterUsersView'),
    path('ActivUsers/', admins.ActivaUsers, name='activate_users'),
    path('DeleteUsers/', admins.DeleteUsers, name='delete_users'),

    # User URLs
    path('UserLogin', mainView.UserLogin, name='UserLogin'),
    path('UserRegisterForm', uv.UserRegisterActions, name='UserRegisterForm'),
    path('UserLoginCheck/', usr.UserLoginCheck, name='UserLoginCheck'),
    path('UserHome/', usr.UserHome, name='UserHome'),
    path('ViewDataset/', usr.ViewDataset, name='ViewDataset'),
    path('prediction/', usr.prediction, name='prediction'),
    path('training', usr.training, name='training'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
