from django import forms

class PredictionForm(forms.Form):
    gender = forms.ChoiceField(choices=[('M', 'Male'), ('F', 'Female')])
    ssc_p = forms.FloatField()
    ssc_b = forms.ChoiceField(choices=[('Central', 'Central'), ('Others', 'Others')])
    hsc_p = forms.FloatField()
    hsc_b = forms.ChoiceField(choices=[('Central', 'Central'), ('Others', 'Others')])
    hsc_s = forms.ChoiceField(choices=[('Science', 'Science'), ('Commerce', 'Commerce'), ('Arts', 'Arts')])
    degree_p = forms.FloatField()
    degree_t = forms.ChoiceField(choices=[('Sci&Tech', 'Sci&Tech'), ('Comm&Mgmt', 'Comm&Mgmt'), ('Others', 'Others')])
    workex = forms.ChoiceField(choices=[('Yes', 'Yes'), ('No', 'No')])
    etest_p = forms.FloatField()
    specialisation = forms.ChoiceField(choices=[('Mkt&Fin', 'Mkt&Fin'), ('Mkt&HR', 'Mkt&HR')])
    mba_p = forms.FloatField()
