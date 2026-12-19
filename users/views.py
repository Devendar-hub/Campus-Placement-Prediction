
import os
import joblib
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from django.conf import settings
from django.contrib import messages
from django.shortcuts import render, redirect

from sklearn.model_selection import train_test_split, learning_curve
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
    roc_curve,
    auc,
)

from users.models import UserRegistrationModel
from users.forms import PredictionForm


# --------------------------------------------------
# DIRECTORIES
# --------------------------------------------------

MODEL_DIR = os.path.join(settings.BASE_DIR, "models")
GRAPH_DIR = os.path.join(settings.BASE_DIR, "static", "graphs")

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(GRAPH_DIR, exist_ok=True)


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

def index(request):
    return render(request, "index.html")


# --------------------------------------------------
# USER REGISTRATION
# --------------------------------------------------

def UserRegisterActions(request):

    if request.method == "POST":

        name = request.POST.get("name", "").strip()
        loginid = request.POST.get("loginid", "").strip()
        password = request.POST.get("password", "")
        mobile = request.POST.get("mobile", "").strip()
        email = request.POST.get("email", "").strip()
        locality = request.POST.get("locality", "").strip()
        address = request.POST.get("address", "").strip()
        city = request.POST.get("city", "").strip()
        state = request.POST.get("state", "").strip()

        if not all([
            name, loginid, password, mobile,
            email, locality, address, city, state
        ]):
            messages.error(request, "Please fill all the fields.")
            return render(request, "UserRegistrations.html")

        if not mobile.isdigit() or len(mobile) != 10:
            messages.error(request, "Enter a valid 10-digit mobile number.")
            return render(request, "UserRegistrations.html")

        if UserRegistrationModel.objects.filter(loginid=loginid).exists():
            messages.error(request, "Username already exists.")
            return render(request, "UserRegistrations.html")

        if UserRegistrationModel.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return render(request, "UserRegistrations.html")

        if UserRegistrationModel.objects.filter(mobile=mobile).exists():
            messages.error(request, "Mobile number already registered.")
            return render(request, "UserRegistrations.html")

        try:
            UserRegistrationModel.objects.create(
                name=name,
                loginid=loginid,
                password=password,
                mobile=mobile,
                email=email,
                locality=locality,
                address=address,
                city=city,
                state=state,
                status="waiting"
            )

            messages.success(
                request,
                "Registration successful! Please wait for admin activation."
            )

            return redirect("UserLogin")

        except Exception:
            messages.error(
                request,
                "Registration failed. Please check your details."
            )

    return render(request, "UserRegistrations.html")


# --------------------------------------------------
# USER LOGIN
# --------------------------------------------------

def UserLoginCheck(request):

    if request.method == "POST":

        loginid = request.POST.get("loginid", "").strip()
        password = request.POST.get("pswd", "")

        try:
            user = UserRegistrationModel.objects.get(
                loginid=loginid,
                password=password
            )

            if user.status.strip().lower() == "activated":

                request.session["id"] = user.id
                request.session["loggeduser"] = user.name
                request.session["loginid"] = user.loginid
                request.session["email"] = user.email

                messages.success(request, "Login successful!")

                return redirect("UserHome")

            messages.warning(
                request,
                "Your account is not activated. Please contact admin."
            )

        except UserRegistrationModel.DoesNotExist:

            messages.error(
                request,
                "Invalid login ID or password."
            )

    return render(request, "UserLogin.html")


# --------------------------------------------------
# USER HOME
# --------------------------------------------------

def UserHome(request):

    if "id" not in request.session:
        messages.error(request, "Please login first.")
        return redirect("UserLogin")

    return render(request, "users/UserHomePage.html")


# --------------------------------------------------
# VIEW DATASET
# --------------------------------------------------

def ViewDataset(request):

    dataset_path = os.path.join(
        settings.MEDIA_ROOT,
        "Placement_Data_Full_Class.csv"
    )

    if not os.path.exists(dataset_path):
        messages.error(request, "Placement dataset CSV file not found.")
        return render(request, "users/viewData.html", {"data": None})

    df = pd.read_csv(dataset_path, nrows=100)

    return render(
        request,
        "users/viewData.html",
        {"data": df.to_html(index=False)}
    )


# --------------------------------------------------
# TRAIN MACHINE LEARNING MODELS
# --------------------------------------------------

def training(request):

    dataset_path = os.path.join(
        settings.MEDIA_ROOT,
        "Placement_Data_Full_Class.csv"
    )

    if not os.path.exists(dataset_path):
        messages.error(request, "Dataset file not found in media folder.")
        return redirect("UserHome")

    df = pd.read_csv(dataset_path)

    required_columns = ["sl_no", "salary", "status"]

    for column in required_columns:
        if column not in df.columns:
            messages.error(request, f"Missing dataset column: {column}")
            return redirect("UserHome")

    df.drop(["sl_no", "salary"], axis=1, inplace=True)

    X = df.drop("status", axis=1)
    y = df["status"]

    label_encoders = {}

    for col in X.select_dtypes(include=["object"]).columns:

        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        label_encoders[col] = le

    target_encoder = LabelEncoder()
    y = target_encoder.fit_transform(y.astype(str))

    if len(target_encoder.classes_) != 2:
        messages.error(
            request,
            "This training code currently expects two placement classes."
        )
        return redirect("UserHome")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000),
        "Decision Tree": DecisionTreeClassifier(random_state=42),
        "Random Forest": RandomForestClassifier(random_state=42)
    }

    results = []
    roc_data = {}

    best_model = None
    best_accuracy = -1

    for name, model in models.items():

        model.fit(X_train, y_train)

        y_pred = model.predict(X_test)

        acc = accuracy_score(y_test, y_pred)

        report = classification_report(
            y_test,
            y_pred,
            target_names=target_encoder.classes_,
            output_dict=True,
            zero_division=0
        )

        results.append({
            "name": name,
            "accuracy": round(acc * 100, 2),
            "report": report
        })

        if acc > best_accuracy:
            best_accuracy = acc
            best_model = model

        # Confusion matrix
        cm = confusion_matrix(
            y_test,
            y_pred,
            labels=np.arange(len(target_encoder.classes_))
        )

        disp = ConfusionMatrixDisplay(
            confusion_matrix=cm,
            display_labels=target_encoder.classes_
        )

        disp.plot(cmap="Purples")

        plt.title(f"{name} Confusion Matrix")

        filename = name.lower().replace(" ", "_")

        plt.savefig(
            os.path.join(
                GRAPH_DIR,
                f"{filename}_confusion.png"
            ),
            bbox_inches="tight"
        )

        plt.close()

        # ROC curve
        y_scores = model.predict_proba(X_test)[:, 1]

        fpr, tpr, _ = roc_curve(y_test, y_scores)

        roc_auc = auc(fpr, tpr)

        roc_data[name] = (fpr, tpr, roc_auc)

    # Combined ROC graph
    for name, (fpr, tpr, roc_auc) in roc_data.items():

        plt.plot(
            fpr,
            tpr,
            label=f"{name} (AUC = {roc_auc:.2f})"
        )

    plt.plot([0, 1], [0, 1], linestyle="--", color="gray")

    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("ROC Curve")
    plt.legend()
    plt.grid()

    plt.savefig(
        os.path.join(GRAPH_DIR, "roc_curve.png"),
        bbox_inches="tight"
    )

    plt.close()

    # Learning curve
    train_sizes, train_scores, test_scores = learning_curve(
        best_model,
        X,
        y,
        cv=5,
        scoring="accuracy",
        train_sizes=np.linspace(0.1, 1.0, 5)
    )

    plt.plot(
        train_sizes,
        train_scores.mean(axis=1),
        label="Training"
    )

    plt.plot(
        train_sizes,
        test_scores.mean(axis=1),
        label="Validation"
    )

    plt.title("Best Model Learning Curve")
    plt.xlabel("Training Samples")
    plt.ylabel("Accuracy")
    plt.legend()
    plt.grid()

    plt.savefig(
        os.path.join(GRAPH_DIR, "learning_curve.png"),
        bbox_inches="tight"
    )

    plt.close()

    # Save the best model and preprocessing information
    joblib.dump(
        best_model,
        os.path.join(MODEL_DIR, "rf_model.pkl")
    )

    joblib.dump(
        label_encoders,
        os.path.join(MODEL_DIR, "label_encoders.pkl")
    )

    joblib.dump(
        target_encoder,
        os.path.join(MODEL_DIR, "target_encoder.pkl")
    )

    joblib.dump(
        list(X.columns),
        os.path.join(MODEL_DIR, "feature_columns.pkl")
    )

    return render(
        request,
        "users/accuracy.html",
        {"results": results}
    )


# --------------------------------------------------
# PLACEMENT PREDICTION
# --------------------------------------------------

def prediction(request):

    form = PredictionForm(request.POST or None)
    predicted_result = None

    if request.method == "POST" and form.is_valid():

        model_path = os.path.join(MODEL_DIR, "rf_model.pkl")

        encoder_path = os.path.join(
            MODEL_DIR,
            "label_encoders.pkl"
        )

        target_path = os.path.join(
            MODEL_DIR,
            "target_encoder.pkl"
        )

        features_path = os.path.join(
            MODEL_DIR,
            "feature_columns.pkl"
        )

        required_files = [
            model_path,
            encoder_path,
            target_path,
            features_path
        ]

        if not all(os.path.exists(path) for path in required_files):

            messages.error(
                request,
                "Please train the ML model before making predictions."
            )

        else:

            try:
                model = joblib.load(model_path)
                label_encoders = joblib.load(encoder_path)
                target_encoder = joblib.load(target_path)
                feature_columns = joblib.load(features_path)

                user_data = pd.DataFrame([form.cleaned_data])

                # Match training features
                user_data = user_data.reindex(
                    columns=feature_columns
                )

                # Encode categorical features
                for col, encoder in label_encoders.items():

                    if col not in user_data.columns:
                        raise ValueError(
                            f"Missing input field: {col}"
                        )

                    value = str(user_data.at[0, col])

                    if value not in encoder.classes_:
                        raise ValueError(
                            f"Invalid value for {col}: {value}. "
                            "Please choose a valid option."
                        )

                    user_data[col] = encoder.transform(
                        user_data[col].astype(str)
                    )

                # Convert numeric features
                user_data = user_data.astype(float)

                pred = model.predict(user_data)[0]

                predicted_result = target_encoder.inverse_transform(
                    [pred]
                )[0]

            except Exception as e:

                messages.error(
                    request,
                    f"Prediction error: {str(e)}"
                )

    return render(
        request,
        "users/prediction.html",
        {
            "form": form,
            "prediction": predicted_result
        }
    )
